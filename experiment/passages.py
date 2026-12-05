"""Keep an exact mapping from the shared PDF text to extraction and retrieval passages."""
from bisect import bisect_right
from dataclasses import asdict, dataclass
from pathlib import Path
import re

import pymupdf


@dataclass(frozen=True)
class Passage:
    start: int
    end: int


class Document:
    def __init__(self, pages):
        self.pages = pages
        self.text = "\n".join(pages)
        self.page_starts = [0]
        for page in pages:
            self.page_starts.append(self.page_starts[-1] + len(page) + 1)
        self.words = list(re.finditer(r"\S+", self.text))

    @classmethod
    def read(cls, path):
        with pymupdf.open(path) as pdf:
            pages = [page.get_text() for page in pdf]
        if not any(page.strip() for page in pages):
            raise ValueError("PDF has no extractable text. Supply an OCR text layer.")
        return cls(pages)

    def page_range(self, passage):
        first = bisect_right(self.page_starts, passage.start)
        last = bisect_right(self.page_starts, passage.end - 1)
        return range(first, last + 1)

    def render(self, passage):
        pieces = []
        for page in self.page_range(passage):
            base = self.page_starts[page - 1]
            lo = max(0, passage.start - base)
            hi = min(len(self.pages[page - 1]), passage.end - base)
            pieces.append(f"[PDF page {page}]\n{self.pages[page - 1][lo:hi]}")
        return "\n".join(pieces)

    def chunks(self, words, overlap=0, tokenizer=None):
        if not 0 <= overlap < words:
            raise ValueError("Require 0 <= overlap < words.")
        passages = []
        start = 0
        while start < len(self.words):
            stop = min(start + words, len(self.words))
            left = self.words[start].start()
            if tokenizer is not None:
                right = self.words[stop - 1].end()
                encoding = tokenizer(self.text[left:right], add_special_tokens=False,
                                     return_offsets_mapping=True, verbose=False)
                if len(encoding["input_ids"]) > 510:
                    # Leave two BERT positions for special tokens; never truncate the indexed passage.
                    boundary = left + encoding["offset_mapping"][510][0]
                    while stop > start and self.words[stop - 1].end() > boundary:
                        stop -= 1
                    if stop == start:
                        raise ValueError("One PDF word exceeds the retriever's token capacity.")
            passages.append(Passage(left, self.words[stop - 1].end()))
            if stop == len(self.words):
                break
            start = max(start + 1, stop - overlap)
        return passages

    def describe(self, passages):
        return [dict(id=i, pages=list(self.page_range(p)), **asdict(p))
                for i, p in enumerate(passages)]


ENCODER = Path(__file__).resolve().parents[1] / "sources" / "contriever"
REVISION = "2bd46a25019aeea091fd42d1f0fd4801675cf699"


class DenseEncoder:
    def __init__(self):
        import torch
        from transformers import AutoModel, AutoTokenizer

        torch.set_num_threads(3)
        self.tokenizer = AutoTokenizer.from_pretrained(ENCODER, local_files_only=True)
        self.model, loading = AutoModel.from_pretrained(ENCODER, local_files_only=True,
                                                       output_loading_info=True)
        if any("pooler." not in k for k in loading["missing_keys"]) or loading["mismatched_keys"]:
            raise ValueError("Contriever weights did not load completely.")
        self.model.eval()

    def encode(self, texts):
        import torch
        batches = []
        with torch.inference_mode():
            for start in range(0, len(texts), 8):
                batch = self.tokenizer(texts[start:start + 8], padding=True, return_tensors="pt")
                if batch["input_ids"].size(1) > self.model.config.max_position_embeddings:
                    raise ValueError("Query or passage exceeds encoder capacity.")
                mask = batch["attention_mask"].unsqueeze(-1)
                hidden = self.model(**batch).last_hidden_state
                means = (hidden * mask).sum(1) / mask.sum(1)
                batches.append(torch.nn.functional.normalize(means, dim=1))
        return torch.cat(batches).numpy()


class SearchIndex:
    """Page coordinates and dense vectors are independent of the question."""
    def __init__(self, doc, encoder, chunks, vectors):
        self.doc, self.encoder, self.chunks, self.vectors = doc, encoder, chunks, vectors

    @classmethod
    def build(cls, doc, encoder, words=300, cache=None):
        import hashlib
        import tempfile
        import numpy as np
        if cache is not None:
            cache.mkdir(parents=True, exist_ok=True)
            key = hashlib.sha256((REVISION + f"/v1/{words}/" + doc.text).encode()).hexdigest()
            path = cache / (key + ".npz")
            if path.is_file():
                with np.load(path, allow_pickle=False) as data:
                    chunks = [Passage(int(a), int(b)) for a, b in data["spans"]]
                    return cls(doc, encoder, chunks, data["vectors"])
        chunks = doc.chunks(words, tokenizer=encoder.tokenizer)
        vectors = encoder.encode([doc.text[p.start:p.end] for p in chunks])
        if cache is not None:
            with tempfile.NamedTemporaryFile(dir=cache, delete=False) as f:
                np.savez(f, spans=[(p.start, p.end) for p in chunks], vectors=vectors)
            Path(f.name).replace(path)
        return cls(doc, encoder, chunks, vectors)

    def rank(self, query):
        scores = self.vectors @ self.encoder.encode([query])[0]
        order = sorted(range(len(self.chunks)), key=lambda i: (-float(scores[i]), i))
        return [{"id": i, "cosine": float(scores[i])} for i in order]


def retrieve(doc, question, top_k, chunk_words):
    index = SearchIndex.build(doc, DenseEncoder(), chunk_words)
    ranks = index.rank(question)
    return index.chunks, ranks, [r["id"] for r in ranks[:top_k]]


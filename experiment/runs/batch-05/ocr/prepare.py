"""From the experiment directory, run .venv/bin/python runs/batch-05/ocr/prepare.py."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

import pymupdf


HERE = Path(__file__).resolve().parent
BATCH = HERE.parent
DPI = 300


def selected_resumes():
    cases = json.loads((BATCH / "design.json").read_text())["cases"]
    paths = set()
    for entry in cases:
        if entry["domain"] == "resume":
            manifest_path = BATCH / "cases" / (entry["case"] + ".json")
            manifest = json.loads(manifest_path.read_text())
            path = (manifest_path.parent / manifest["pdf"]).resolve(strict=True)
            if path.name != entry["pdf"]:
                raise ValueError(f"PDF differs from frozen design for {entry['case']}")
            paths.add(path)
    return sorted(paths)


def main():
    system_version = subprocess.check_output(["sw_vers", "-productVersion"], text=True).strip()
    system_build = subprocess.check_output(["sw_vers", "-buildVersion"], text=True).strip()
    with tempfile.TemporaryDirectory(prefix="batch05-ocr-") as scratch_dir:
        scratch = Path(scratch_dir)
        binary = scratch / "recognize"
        subprocess.run(["swiftc", "-module-cache-path", str(scratch / "swift-cache"),
                        str(HERE / "recognize.swift"), "-o", str(binary)], check=True)
        for pdf in selected_resumes():
            with pymupdf.open(pdf) as doc:
                if any(page.get_text().strip() for page in doc):
                    continue
                images = []
                for page in doc:
                    image = scratch / f"page-{page.number + 1}.png"
                    page.get_pixmap(dpi=DPI, alpha=False).save(image)
                    images.append(str(image))
                result = subprocess.check_output([str(binary), *images])
                pages = json.loads(result)
                if len(pages) != len(doc) or not all(isinstance(s, str) and s.strip() for s in pages):
                    raise ValueError(f"Missing recognized pages for {pdf.name}")
            record = {
                "source_sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(),
                "original_filename": pdf.name,
                "engine": "Apple Vision RecognizeDocumentsRequest",
                "version": f"revision1 on macOS {system_version} ({system_build})",
                "render": f"PyMuPDF {pymupdf.VersionBind}, RGB {DPI} dpi",
                "language": "en-US",
                "limits": [
                    "Plain text in the order returned by Vision. Geometric layout and styling are discarded.",
                    "OCR can misread punctuation, dates and names or reorder text from columns.",
                ],
                "pages": pages,
            }
            out = HERE / (pdf.stem + ".json")
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=HERE, delete=False) as stream:
                json.dump(record, stream, indent=2, ensure_ascii=False)
                stream.write("\n")
            Path(stream.name).replace(out)
            print(f"{pdf.name}: {len(pages)} page(s), {sum(map(len, pages))} characters", flush=True)


if __name__ == "__main__":
    main()

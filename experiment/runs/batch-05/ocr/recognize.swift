import Foundation
import Vision

@available(macOS 26.0, *)
func recognize(_ paths: [String]) async throws -> [String] {
    var request = RecognizeDocumentsRequest(.revision1)
    request.textRecognitionOptions.recognitionLanguages = [Locale.Language(identifier: "en-US")]
    request.barcodeDetectionOptions.enabled = false
    var pages = [String]()
    for path in paths {
        let observations = try await request.perform(on: URL(fileURLWithPath: path))
        let text = observations.map { $0.document.text.transcript }
            .joined(separator: "\n\n")
            .trimmingCharacters(in: .whitespacesAndNewlines)
        if text.isEmpty {
            throw NSError(domain: "OCR", code: 1, userInfo: [NSLocalizedDescriptionKey: "Page produced no text"])
        }
        pages.append(text)
    }
    return pages
}

guard #available(macOS 26.0, *) else {
    fatalError("Apple Vision document recognition requires macOS 26 or later.")
}
let pages = try await recognize(Array(CommandLine.arguments.dropFirst()))
FileHandle.standardOutput.write(try JSONEncoder().encode(pages))

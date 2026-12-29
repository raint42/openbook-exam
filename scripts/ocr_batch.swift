import Foundation
import Vision
import ImageIO
import CoreGraphics

// 用法: swift ocr_batch.swift <image1> <image2> ...
// 对每张图输出 "===== 文件名 =====" 后接识别文本（中英混合，按阅读顺序）。

func loadCGImage(from url: URL) -> CGImage? {
    guard let src = CGImageSourceCreateWithURL(url as CFURL, nil) else { return nil }
    return CGImageSourceCreateImageAtIndex(src, 0, nil)
}

func recognizeText(from imageURL: URL) -> Int {
    guard let cgImage = loadCGImage(from: imageURL) else {
        fputs("ERROR: 无法加载图片 \(imageURL.lastPathComponent)\n", stderr)
        return 1
    }
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    request.recognitionLanguages = ["zh-Hans", "en-US"]
    request.usesLanguageCorrection = true

    let handler = VNImageRequestHandler(cgImage: cgImage, options: [:])
    do {
        try handler.perform([request])
    } catch {
        fputs("ERROR: OCR 失败 \(imageURL.lastPathComponent): \(error)\n", stderr)
        return 1
    }

    // Vision 在本平台实测默认即按阅读顺序（上→下）返回，无需再按坐标排序；
    // 强行按 boundingBox 排序反而可能打乱顺序（坐标系的 Y 方向因版本而异）。
    for obs in (request.results ?? []) {
        if let top = obs.topCandidates(1).first {
            print(top.string)
        }
    }
    return 0
}

let paths = Array(CommandLine.arguments.dropFirst())
if paths.isEmpty {
    fputs("用法: swift ocr_batch.swift <image1> <image2> ...\n", stderr)
    exit(1)
}

var failures = 0
for path in paths {
    let url = URL(fileURLWithPath: path)
    print("===== \(url.lastPathComponent) =====")
    failures += recognizeText(from: url)
}
if failures > 0 {
    fputs("\(failures)/\(paths.count) 张图片处理失败\n", stderr)
    exit(1)
}

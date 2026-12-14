// SPDX-License-Identifier: MIT
// Writes the WikiRung badge (the OpenRung ladder on a green circle) as a transparent GIF.
// Usage: swift scripts/wikirung_gif.swift <out.gif> <size in pixels>
import CoreGraphics
import Foundation
import ImageIO
import UniformTypeIdentifiers

let arguments = CommandLine.arguments
guard arguments.count == 3, let size = Int(arguments[2]) else {
    FileHandle.standardError.write(Data("usage: wikirung_gif.swift <out.gif> <size>\n".utf8))
    exit(2)
}
let s = CGFloat(size)
let context = CGContext(data: nil, width: size, height: size, bitsPerComponent: 8, bytesPerRow: 0,
                        space: CGColorSpace(name: CGColorSpace.sRGB)!,
                        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
context.translateBy(x: 0, y: s)
context.scaleBy(x: 1, y: -1)

context.setFillColor(CGColor(srgbRed: 0x1D / 255, green: 0x8A / 255, blue: 0x4F / 255, alpha: 1))
context.fillEllipse(in: CGRect(x: s * 0.04, y: s * 0.04, width: s * 0.92, height: s * 0.92))

let h = s * 0.46, w = h * 0.36
context.translateBy(x: s / 2, y: s / 2)
context.rotate(by: 18 * .pi / 180)
let x0 = -w / 2, x1 = w / 2, y0 = -h / 2, y1 = h / 2
context.setStrokeColor(CGColor(srgbRed: 1, green: 1, blue: 1, alpha: 1))
context.setLineWidth(s * 0.055)
context.setLineCap(.round)
context.move(to: CGPoint(x: x0, y: y0)); context.addLine(to: CGPoint(x: x0, y: y1))
context.move(to: CGPoint(x: x1, y: y0)); context.addLine(to: CGPoint(x: x1, y: y1))
for f in [0.2, 0.5, 0.8] {
    context.move(to: CGPoint(x: x0, y: y0 + h * f)); context.addLine(to: CGPoint(x: x1, y: y0 + h * f))
}
context.strokePath()

let url = URL(fileURLWithPath: arguments[1])
let destination = CGImageDestinationCreateWithURL(url as CFURL, UTType.gif.identifier as CFString, 1, nil)!
CGImageDestinationAddImage(destination, context.makeImage()!, nil)
guard CGImageDestinationFinalize(destination) else { exit(1) }

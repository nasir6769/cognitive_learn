import Foundation
import PDFKit
import AppKit
let args=CommandLine.arguments
guard let doc=PDFDocument(url:URL(fileURLWithPath:args[1])) else{fatalError("Cannot open PDF")}
precondition(doc.pageCount==27)
let dir=URL(fileURLWithPath:args[2])
try FileManager.default.createDirectory(at:dir,withIntermediateDirectories:true)
for i in 0..<doc.pageCount{
 let p=doc.page(at:i)!
 let box=p.bounds(for:.mediaBox)
 let img=p.thumbnail(of:CGSize(width:1500,height:843),for:.mediaBox)
 guard let tiff=img.tiffRepresentation,let rep=NSBitmapImageRep(data:tiff),let data=rep.representation(using:.png,properties:[:]) else{fatalError("Render failed \(i)")}
 let path=dir.appendingPathComponent(String(format:"slide-%02d.png",i+1))
 try data.write(to:path)
 let words=(p.string ?? "").split(separator:" ").count
 print("Slide \(i+1): \(Int(box.width)) x \(Int(box.height)) points; \(words) text tokens")
}

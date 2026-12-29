// 在 Mac 上执行 swift demo/cards.swift。生成 12 张内容和序号各异的测试图。
import AppKit
func rgb(_ s:String) -> NSColor {
    let x = Int(s, radix:16)!
    return NSColor(srgbRed: CGFloat(x >> 16)/255, green: CGFloat((x>>8)&255)/255,
                   blue: CGFloat(x&255)/255, alpha:1)
}
let palettes = [
    ["142B56","FF856A","FFF2C4","C25A51","752F46","241D37"],
    ["216BA3","82D4D5","FDE8AF","468F9C","155368","0A2A3C"],
    ["D84225","FFB440","FFF6CE","E37128","AB3629","481B2E"],
    ["362272","EB80AB","FCEACC","A64C91","533473","151838"],
    ["194836","BAC67A","FFEB92","82A655","3A795B","113D35"],
    ["134C82","80B6DB","FFFFFF","5484C6","244390","0C2047"]]
let names = ["破晓","浅湾","金砂","暮色","林海","晴空","日落","潮汐","余温","夜航","山风","远岛"]
let dest = URL(fileURLWithPath: CommandLine.arguments.dropFirst().first ?? "cards")
// 创建单独目录，失败时绝不向已有目录写入。
do {
    try FileManager.default.createDirectory(at: dest, withIntermediateDirectories: false)
} catch {
    FileHandle.standardError.write(Data("不能创建测试目录。请提供尚不存在的目录，例如 swift demo/cards.swift cards-2。\n".utf8))
    exit(1)
}
for i in 0..<12 {
    autoreleasepool {
        let image = NSBitmapImageRep(bitmapDataPlanes:nil, pixelsWide:1200, pixelsHigh:1600,
             bitsPerSample:8, samplesPerPixel:4, hasAlpha:true, isPlanar:false, colorSpaceName:.deviceRGB, bytesPerRow:0, bitsPerPixel:0)!
        let c = NSGraphicsContext(bitmapImageRep:image)!
        NSGraphicsContext.saveGraphicsState()
        NSGraphicsContext.current = c
        let p = palettes[(i + (i >= 6 ? 2 : 0)) % 6].map(rgb)
        let box = NSRect(x:0,y:0,width:1200,height:1600)
        NSGradient(colors:[p[1],p[0]])!.draw(in:box,angle:90)
        p[2].setFill()
        let x = 580.0 + sin(Double(i)*1.8)*240
        NSBezierPath(ovalIn:NSRect(x:x-270,y:536,width:540,height:540)).fill()
        for j in 0...2 {
            let path = NSBezierPath()
            path.move(to:.zero)
            for n in 0...1200 {
                let t = Double(n)/165 + Double(i)*1.7 + Double(j)*2.4
                let y = 715.0 - Double(j)*174 + sin(t)*97 + cos(t*2.7)*23 + sin(t*6.4)*5
                path.line(to:NSPoint(x:Double(n),y:y))
            }
            path.line(to:NSPoint(x:1200,y:0))
            path.close()
            p[3+j].setFill()
            path.fill()
        }
        func label(_ text:String,_ x:CGFloat,_ y:CGFloat,_ size:CGFloat,_ weight:NSFont.Weight){
            (text as NSString).draw(at:NSPoint(x:x,y:y),withAttributes:[
                .font:NSFont.systemFont(ofSize:size,weight:weight),.foregroundColor:NSColor.white])
        }
        let id = String(format:"%02d",i+1)
        label("山 海 之 间",74,1450,43,.medium)
        label(id,64,1160,234,.bold)
        label(names[i],71,90,126,.semibold)
        label("\(id)   /   12",906,108,45,.medium)
        NSGraphicsContext.restoreGraphicsState()
        try! image.representation(using:.png,properties:[:])!.write(to:dest.appendingPathComponent(id+".png"), options: .withoutOverwriting)
    }
}

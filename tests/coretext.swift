import Foundation
import CoreText
import CoreGraphics
for filename in CommandLine.arguments.dropFirst() {
 let url = URL(fileURLWithPath:filename)
 let data=try Data(contentsOf: url)
 guard let provider=CGDataProvider(data:data as CFData),let cgfont=CGFont(provider) else {fatalError("CGFont unavailable")}
 let font=CTFontCreateWithGraphicsFont(cgfont, 23,nil,nil)
 let text="شیوه‌نامهٔ تدوین گزارش‌های سالانه، دانشگاه تهران. پ چ ژ گ ک ی می‌روم ۰۱۲۳۴۵۶۷۸۹ ﷼ ABC 123"
 let att = NSAttributedString(string:text,attributes:[NSAttributedString.Key(kCTFontAttributeName as String):font])
 let line=CTLineCreateWithAttributedString(att)
 let runs = CTLineGetGlyphRuns(line) as! [CTRun]
 var fonts=Set<String>()
 for run in runs {
  let attributes=CTRunGetAttributes(run) as NSDictionary
  let f=attributes[kCTFontAttributeName] as! CTFont
  fonts.insert(CTFontCopyPostScriptName(f) as String)
  let n=CTRunGetGlyphCount(run)
  var glyphs=[CGGlyph](repeating:0,count:n)
  CTRunGetGlyphs(run,CFRangeMake(0,0),&glyphs)
  assert(!glyphs.contains(0))
 }
 print(url.lastPathComponent,CTFontCopyFamilyName(font),CTFontCopyFullName(font),fonts,CTLineGetGlyphCount(line))
 assert(fonts.allSatisfy{$0.contains("Mehrno")})
}

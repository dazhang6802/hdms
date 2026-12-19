# -*- coding: utf-8 -*-
"""书稿 -> PDF 两遍法：第一遍取真实页码，第二遍写入静态页码，再用 PyMuPDF 叠页脚"""
import re, subprocess, os, glob, urllib.parse, json

import os
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(BASE, "build"), exist_ok=True)
os.makedirs(os.path.join(BASE, "dist"), exist_ok=True)
SRC = BASE + "/书稿"
IMG = "file://" + BASE + "/图"
FRONT = 10  # 封面 1 + 版权 1 + 目录 8，第一遍后自动校正

def md2html(f):
    r = subprocess.run(["pandoc", "-f", "markdown-implicit_figures", "-t", "html5",
                        "--wrap=none", os.path.join(SRC, f)], capture_output=True, text=True)
    if r.returncode != 0:
        print("pandoc fail", f, r.stderr[:200])
    return r.stdout

FILES = ["00-序.md", "00-前言.md"] + sorted([os.path.basename(p) for p in glob.glob(SRC + "/[0-9][0-9]-第*.md")]) \
        + ["附录A-数据与指标索引.md", "附录B-缩略语索引.md", "附录C-主题索引.md", "附录D-核心术语中英对照.md", "99-作者简介.md"]

outline = []   # (lvl, text, id) 文档顺序，含 h1/h2/h3/图题
toc = []       # 目录项 (lvl, text, id)  不含"本章图表"
figlist = []   # (num, title, id)
body = []
ch = 0

for fn in FILES:
    html = md2html(fn)

    def fiximg(m):
        src = urllib.parse.unquote(m.group(1))
        rel = src.split("../图/", 1)[-1] if "../图/" in src else os.path.basename(src)
        return 'src="' + urllib.parse.quote(IMG + "/" + rel, safe=":/") + '"'
    html = re.sub(r'src="([^"]+)"', fiximg, html)
    html = re.sub(r'<p>\s*(<img[^>]*class="eqimg"[^>]*/?>)\s*</p>', r'<p class="eqline">\1</p>', html)
    html = re.sub(r'<p>\s*(<img[^>]*>)\s*</p>', r'<p class="fig">\1</p>', html)

    def caprep(m):
        txt = m.group(1)
        mm = re.search(r'图\s*(\d+-\d+)', txt)
        fid = "fig" + mm.group(1).replace("-", "_") if mm else "figx%d" % len(figlist)
        num = mm.group(1) if mm else "?"
        figlist.append((num, re.sub(r'^图\s*\d+-\d+\s*', '', txt).strip(), fid))
        outline.append((3, "图 " + num, fid))
        return '<p class="fig-cap" id="%s">%s</p>' % (fid, txt)

    def h1rep(m):
        global ch
        ch += 1
        t = re.sub(r'<[^>]+>', '', m.group(1)).strip()
        outline.append((1, t, "ch%d" % ch))
        toc.append((1, t, "ch%d" % ch))
        return '<h1 id="ch%d">%s</h1>' % (ch, m.group(1))
    html = re.sub(r'<h1[^>]*>(.*?)</h1>', h1rep, html, flags=re.S)

    cc, si = ch, [0]
    def h2rep(m):
        si[0] += 1
        t = re.sub(r'<[^>]+>', '', m.group(1)).strip()
        sid = "s%d_%d" % (cc, si[0])
        outline.append((2, t, sid))
        if "本章图表" not in t:
            toc.append((2, t, sid))
        return '<h2 id="%s">%s</h2>' % (sid, m.group(1))
    html = re.sub(r'<h2[^>]*>(.*?)</h2>', h2rep, html, flags=re.S)

    ti = [0]
    def h3rep(m):
        ti[0] += 1
        t = re.sub(r'<[^>]+>', '', m.group(1)).strip()
        hid = "h%d_%d" % (cc, ti[0])
        outline.append((3, t, hid))
        return '<h3 id="%s">%s</h3>' % (hid, m.group(1))
    html = re.sub(r'<h3[^>]*>(.*?)</h3>', h3rep, html, flags=re.S)

    html = re.sub(r'<p><em>(图\s*\d+-\d+.*?)</em></p>', caprep, html)
    html = re.sub(r'<p><strong>(图\s*\d+-\d+.*?)</strong></p>', caprep, html)

    if "附录D" in fn:
        html = '<div class="termtab">' + html + "</div>"
    cls = "chapter" if fn[:2].isdigit() else "backmatter"
    body.append('<section class="%s">%s</section>' % (cls, html))

# 图表目录的 h1 也进入 outline（位置：作者简介之前）
_idx = next((i for i, o in enumerate(outline) if o[1].strip() == "作者简介"), len(outline))
outline.insert(_idx, (1, "图表目录", "figtoc"))

COVER = """
<section class="cover">
  <img class="cv-img" src="assets/cover.png" alt="封面">
</section>
"""

COPYRIGHT = """
<section class="copy">
  <div class="cp-title">道路的长期记忆：道路数据管理系统的原理、指标与方法</div>
  <div class="cp-line">张福生　编著</div>
  <div class="cp-gap"></div>
  <div class="cp-line">免费电子书版，2026 年 12 月</div>
  <div class="cp-line">本书以电子书形式免费开源发布，不通过出版社出版。</div>
  <div class="cp-line">作者联系方式与反馈邮箱：8339075@qq.com</div>
  <div class="cp-gap"></div>
  <div class="cp-note">授权：除另有说明外，本书正文、插图及附录采用「知识共享 署名—非商业性使用—相同方式共享 4.0 国际许可协议」（CC BY-NC-SA 4.0）授权。读者可免费阅读、下载、复制、传阅和改编本书，但须注明作者与出处，不得用于商业目的，改编作品须以相同协议共享。</div>
  <div class="cp-gap"></div>
  <div class="cp-note">说明：本书案例中的数值，除注明公开来源者外，均为用于说明方法的合成数据，不对应任何具体路段或真实项目。书中的标准条款引用以标准正文为准，读者实施时须核对现行有效版本。</div>
  <div class="cp-gap"></div>
  <div class="cp-note">正文 32 章，插图 %d 幅，附录四项索引：数据与指标 190 项、缩略语 44 条、主题 79 个词、术语 73 条。</div>
</section>
""" % len(figlist)

CSS_COMMON = """
@page { size: A4; margin: 24mm 20mm 22mm 20mm; }
@page cover { margin: 0; @bottom-center { content: none } @top-center { content: none } }
@page front { @bottom-center { content: none } @top-center { content: none } }
@page main {
  @bottom-center { content: none }
  @top-center { content: string(chap); font-size: 8pt; color:#888; font-family:"Noto Serif CJK SC";
                border-bottom: 0.4pt solid #CCC; width: 100%; margin-bottom: 3mm }
}
@page backmatter {
  @bottom-center { content: none }
  @top-center { content: string(chap); font-size: 8pt; color:#888; font-family:"Noto Serif CJK SC";
                border-bottom: 0.4pt solid #CCC; width: 100%; margin-bottom: 3mm }
}
html { font-family: "Noto Serif CJK SC", serif; font-size: 10.5pt; line-height: 1.75; color: #1a1a1a; }
body { margin: 0; text-align: justify; }

.cover { page: cover; width: 210mm; height: 297mm; margin: 0; padding: 0; box-sizing: border-box; text-align: left; line-height: 0; overflow: hidden; }
.cv-img { width: 210mm; height: 297mm; display: block; }
.cv-top { font-family:"Noto Sans CJK SC"; font-size: 9pt; color:#7F7F7F; letter-spacing: 1.5pt; }
.cv-title { font-family:"Noto Sans CJK SC"; font-size: 40pt; font-weight: 700; letter-spacing: 3pt; margin-top: 40mm; line-height:1.2; color:#111; text-indent:0 }
.cv-sub { font-family:"Noto Sans CJK SC"; font-size: 14.5pt; color:#3D3D3D; margin-top: 7mm; letter-spacing: 0.8pt; text-indent:0 }
.cv-en { font-family:"Noto Serif CJK SC"; font-size: 12.5pt; color:#4A4A4A; margin-top: 3.5mm; letter-spacing: 1.2pt; text-indent:0 }
.cv-rule { width: 58mm; border-top: 1.6pt solid #2E5C8A; margin: 13mm 0 9mm 0; }
.cv-quote { font-size: 10.5pt; color:#555; text-indent:0 }
.cv-author { position: absolute; top: 188mm; left: 26mm; font-family:"Noto Sans CJK SC"; font-size: 12pt; text-indent:0 }
.cv-foot { position: absolute; top: 246mm; left: 26mm; font-size: 9pt; color:#888; text-indent:0 }

.copy { page: front; padding-top: 55mm; page-break-after: always; }
.cp-title { font-family:"Noto Sans CJK SC"; font-size: 14.5pt; font-weight:700; margin-bottom: 5mm; text-indent:0 }
.cp-line { font-size: 10pt; margin: 1.5mm 0; text-indent:0 }
.cp-gap { height: 13mm }
.cp-note { font-size: 8.8pt; color:#444; line-height:1.9; text-indent:0 }

.front { page: front; }
.toctitle { font-family:"Noto Sans CJK SC"; font-size: 21pt; font-weight:700; text-align:center;
            margin: 2mm 0 8mm 0; letter-spacing: 4pt; }
ol.toc { list-style: none; margin: 0; padding: 0; }
ol.toc li { margin: 0; }
ol.toc li.t1 { font-family:"Noto Sans CJK SC"; font-weight: 600; font-size: 10.2pt; margin-top: 3.2mm; }
ol.toc li.t2 { font-size: 9pt; padding-left: 7mm; line-height: 1.5; color:#333; }
ol.toc a { text-decoration: none; color: inherit; }

.chapter { page: main; }
h1 { font-family:"Noto Sans CJK SC"; font-size: 21pt; font-weight: 700; line-height:1.35;
     margin: 0 0 7mm 0; padding-top: 20mm; border-bottom: 0.8pt solid #2E5C8A;
     padding-bottom: 3.5mm; string-set: chap content(); page-break-before: always; text-indent:0;
     bookmark-level: 1; }
h2 { font-family:"Noto Sans CJK SC"; font-size: 13.5pt; font-weight: 600; margin: 8mm 0 3.2mm 0;
     line-height:1.5; page-break-after: avoid; text-indent:0; bookmark-level: 2; }
h3 { font-family:"Noto Sans CJK SC"; font-size: 11.3pt; font-weight: 600; margin: 5.5mm 0 2.2mm 0;
     page-break-after: avoid; text-indent:0; bookmark-level: 3; }
p { margin: 0.35em 0; text-indent: 2em; orphans: 2; widows: 2; }

blockquote { margin: 3.5mm 0 3.5mm 2mm; padding: 2.6mm 4mm; background: #F4F6F9;
             border-left: 2.4pt solid #2E5C8A; page-break-inside: avoid; }
blockquote p { text-indent: 0; margin: 0; font-size: 10pt; }
blockquote strong { color: #2E5C8A; }

ul, ol { margin: 2mm 0; padding-left: 7mm; }
li { margin: 0.8mm 0; }
li p { text-indent: 0 }

p.eqline { text-align: center; text-indent: 0; margin: 5.5mm 0; page-break-inside: avoid; }
p.eqline img { max-width: 100%; height: auto; }
p.eqt { text-align: center; text-indent: 0; margin: 5.5mm 0; page-break-inside: avoid; font-size: 10.5pt; line-height: 1.8; }
p.fig { text-align: center; text-indent: 0; margin: 4.5mm 0 1.2mm 0; page-break-inside: avoid; }
p.fig img { max-width: 100%; height: auto; max-height: 165mm; }
p.fig-cap { text-align: center; text-indent: 0; font-size: 9pt; color: #444;
            font-family:"Noto Sans CJK SC"; margin: 0 0 5.5mm 0; line-height: 1.5;
            bookmark-level: 3; bookmark-label: content() }

.termtab table { table-layout: fixed; width: 96%; }
.termtab table th:nth-child(1), .termtab table td:nth-child(1) { width: 20%; }
.termtab table th:nth-child(2), .termtab table td:nth-child(2) { width: 44%; }
.termtab table th:nth-child(3), .termtab table td:nth-child(3) { width: 14%; text-align: center; }
.termtab table th:nth-child(4), .termtab table td:nth-child(4) { width: 18%; text-align: center; }
table { border-collapse: collapse; width: 100%; font-size: 8.2pt; line-height: 1.45;
        margin: 2.5mm 0 4.5mm 0; }
thead { display: table-header-group; }
th { background: #EDF1F6; font-family:"Noto Sans CJK SC"; font-weight: 600; text-align: left;
     border: 0.4pt solid #B9C4D2; padding: 1.2mm 1.6mm; }
td { border: 0.4pt solid #C9D2DE; padding: 1mm 1.6mm; vertical-align: top; }
tr { page-break-inside: avoid; }

ol.figlist { list-style: none; padding: 0; margin: 3mm 0; }
ol.figlist li { font-size: 9pt; line-height: 1.85; padding-left: 17mm; position: relative; }
ol.figlist a { text-decoration: none; color: inherit; }
.fl-num { position: absolute; left: 0; width: 15mm; font-family:"Noto Sans CJK SC"; color:#2E5C8A; }
p.note { font-size: 8.8pt; color:#555; text-indent: 0; margin-bottom: 3mm }

.backmatter { page: backmatter; }
.backmatter h1 { page-break-before: always }
.backmatter p { font-size: 9.5pt; text-indent: 0; margin: 1.5mm 0; line-height: 1.7 }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 9pt; background:#F2F2F2; padding: 0 1mm }
"""

PG_AUTO = """
ol.toc a::after, ol.figlist a::after { content: leader('.') target-counter(attr(href), page); color:#555 }
"""
PG_STATIC = """
ol.toc a::after, ol.figlist a::after { content: leader('.') attr(data-pg); color:#555 }
"""

def make_html(pages, auto):
    items = []
    for lv, t, i in toc:
        cls = "t1" if lv == 1 else "t2"
        d = "" if auto else ' data-pg="%s"' % pages.get(i, "?")
        items.append('<li class="%s"><a href="#%s"%s>%s</a></li>' % (cls, i, d, t))
    tocpage = ('<section class="front"><div class="toctitle">目　　录</div>'
               '<ol class="toc">%s</ol></section>' % "".join(items))

    figs = []
    figlist.sort(key=lambda x: tuple(int(v) for v in x[0].split("-")))
    for num, title, fid in figlist:
        d = "" if auto else ' data-pg="%s"' % pages.get(fid, "?")
        figs.append('<li><a href="#%s"%s><span class="fl-num">图 %s</span>%s</a></li>' % (fid, d, num, title))
    figtoc = ('<section class="backmatter"><h1 id="figtoc">图表目录</h1>'
              '<p class="note">全书插图共 %d 幅。表格随文排入，不作全书统一编号。</p>'
              '<ol class="figlist">%s</ol></section>' % (len(figlist), "".join(figs)))

    bd = list(body)
    bd.insert(len(bd) - 1, figtoc)

    css = CSS_COMMON + (PG_AUTO if auto else PG_STATIC)
    return """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<title>道路的长期记忆：道路数据管理系统的原理、指标与方法</title><style>%s</style></head><body>
%s
%s
</body></html>""" % (css, COVER + COPYRIGHT + tocpage, "\n".join(bd))

from weasyprint import HTML as WH
import pymupdf

# ---------- 第一遍 ----------
h1f = BASE + "/build/pass1.html"
open(h1f, "w", encoding="utf-8").write(make_html({}, True))
WH(filename=h1f, base_url=BASE + "/").write_pdf(BASE + "/build/pass1.pdf")
d = pymupdf.open(BASE + "/build/pass1.pdf")
print("第一遍页数", d.page_count, "outline", len(outline), "书签", len(d.get_toc()))

# 用内部链接的 nameddest 直接映射 id -> 页码（不依赖顺序对齐）
raw = {}
for pi in range(d.page_count):
    for l in d[pi].get_links():
        nd = l.get("nameddest")
        if nd and nd not in raw:
            raw[nd] = l["page"] + 1
print("命名目标", len(raw), "outline", len(outline))
offset = raw["ch1"] - 1
print("offset", offset)
pages = {k: v - offset for k, v in raw.items()}
miss = [o[2] for o in outline if o[2] not in pages]
print("未命中", len(miss), miss[:6])
d.close()

# ---------- 第二遍 ----------
h2f = BASE + "/build/final.html"
open(h2f, "w", encoding="utf-8").write(make_html(pages, False))
WH(filename=h2f, base_url=BASE + "/").write_pdf(BASE + "/build/final_raw.pdf")
print("第二遍完成")

# ---------- 叠页脚页码 ----------
FRONTPAGES = offset  # 前置页数量
doc = pymupdf.open(BASE + "/build/final_raw.pdf")
print("最终页数", doc.page_count, "前置页", FRONTPAGES)
roman = ["i","ii","iii","iv","v","vi","vii","viii","ix","x","xi","xii"]
for i, page in enumerate(doc):
    pno = i + 1
    label = ""
    if pno <= 2:
        continue
    elif pno <= FRONTPAGES:
        label = roman[pno - 3]
    else:
        label = str(pno - FRONTPAGES)
    w = pymupdf.get_text_length(label, fontname="helv", fontsize=9)
    x = (page.rect.width - w) / 2
    page.insert_text((x, page.rect.height - 13), label, fontname="helv",
                     fontsize=9, color=(0.25, 0.25, 0.25))
doc.save(BASE + "/dist/道路的长期记忆.pdf", deflate=True, garbage=3)
print("已保存 dist/道路的长期记忆.pdf")

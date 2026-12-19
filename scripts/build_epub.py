# -*- coding: utf-8 -*-
"""从书稿 Markdown 构建 EPUB3（免费开源电子书）"""
import os, re, subprocess, zipfile, tempfile, shutil
from PIL import Image
import cairosvg

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHU = os.path.join(BASE, "书稿")
BUILD = os.path.join(BASE, "build", "epub")
IMGS = os.path.join(BUILD, "images")
DIST = os.path.join(BASE, "dist")
os.makedirs(IMGS, exist_ok=True)
os.makedirs(DIST, exist_ok=True)
OUT = os.path.join(DIST, "道路的长期记忆.epub")

copyright_md = """# 版权信息

道路的长期记忆：道路数据管理系统的原理、指标与方法

张福生　编著

免费电子书版，2026 年 12 月

本书以电子书形式免费开源发布，不通过出版社出版。

作者联系方式与反馈邮箱：8339075@qq.com

授权：除另有说明外，本书正文、插图及附录采用「知识共享 署名—非商业性使用—相同方式共享 4.0 国际许可协议」（CC BY-NC-SA 4.0）授权。读者可免费阅读、下载、复制、传阅和改编本书，但须注明作者与出处，不得用于商业目的，改编作品须以相同协议共享。

说明：本书案例中的数值，除注明公开来源者外，均为用于说明方法的合成数据，不对应任何具体路段或真实项目。书中的标准条款引用以标准正文为准，读者实施时须核对现行有效版本。

正文 32 章，插图 40 幅，附录四项索引：数据与指标 190 项、缩略语 44 条、主题 79 个词、术语 73 条。
"""

chapters = sorted(f for f in os.listdir(SHU) if re.match(r"\d\d-第.*\.md$", f))
FILES = ["00-序.md", "00-前言.md"] + chapters + [
    "附录A-数据与指标索引.md", "附录B-缩略语索引.md", "附录C-主题索引.md",
    "附录D-核心术语中英对照.md", "99-作者简介.md",
]

img_seq = [0]

def fix_img(m):
    alt, src = m.group(1), m.group(2)
    srcpath = os.path.join(BASE, src.lstrip("./"))
    if not os.path.exists(srcpath):
        srcpath = os.path.join(SHU, src)
    img_seq[0] += 1
    ext = os.path.splitext(srcpath)[1].lower()
    if ext == ".svg":
        newname = "img%02d.png" % img_seq[0]
        cairosvg.svg2png(url=srcpath, write_to=os.path.join(IMGS, newname), scale=3.0)
    else:
        newname = "img%02d.jpg" % img_seq[0]
        im = Image.open(srcpath)
        if im.mode in ("RGBA", "P", "LA"):
            bg = Image.new("RGB", im.size, "white")
            im2 = im.convert("RGBA")
            bg.paste(im2, mask=im2.split()[-1])
            im = bg
        else:
            im = im.convert("RGB")
        if im.width > 1200:
            im = im.resize((1200, round(im.height * 1200 / im.width)), Image.LANCZOS)
        im.save(os.path.join(IMGS, newname), "JPEG", quality=82, optimize=True)
    return "![%s](images/%s)" % (alt, newname)

parts = [copyright_md]
for f in FILES:
    s = open(os.path.join(SHU, f), encoding="utf-8").read().strip()
    s = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", fix_img, s)
    parts.append(s)
open(os.path.join(BUILD, "book.md"), "w", encoding="utf-8").write("\n\n".join(parts) + "\n")

cover = Image.open(os.path.join(BASE, "assets", "cover.png")).convert("RGB")
cover = cover.resize((1200, round(cover.height * 1200 / cover.width)), Image.LANCZOS)
cover.save(os.path.join(BUILD, "cover.jpg"), "JPEG", quality=88, optimize=True)

css = """
@charset "utf-8";
html, body { margin: 0; padding: 0; }
body { font-family: "Noto Serif CJK SC", "Source Han Serif SC", "Songti SC", serif;
  font-size: 1em; line-height: 1.78; color: #1a1a1a; text-align: left;
  padding: 0 0.35em; widows: 2; orphans: 2; }
p { margin: 0.55em 0; text-indent: 0; }
h1, h2, h3, h4 { font-family: "Noto Sans CJK SC", "Source Han Sans SC", "PingFang SC", sans-serif;
  line-height: 1.35; color: #111; text-align: left; font-weight: 700;
  page-break-after: avoid; break-after: avoid; }
h1 { font-size: 1.55em; margin: 1.2em 0 0.7em 0; }
h2 { font-size: 1.22em; margin: 1.3em 0 0.45em 0; }
h3 { font-size: 1.06em; margin: 1.0em 0 0.35em 0; }
figure { margin: 1.0em 0; padding: 0; page-break-inside: avoid; break-inside: avoid; }
img { max-width: 100%; height: auto; display: block; margin: 0 auto; }
figcaption { font-family: "Noto Sans CJK SC", sans-serif; font-size: 0.82em; color: #555;
  text-align: center; margin-top: 0.4em; line-height: 1.5; }
table { width: 100% !important; max-width: 100%; border-collapse: collapse; margin: 0.8em 0;
  font-size: 0.78em; line-height: 1.55; table-layout: auto; word-break: break-word; }
th, td { border: 0.5px solid #9aa7b1; padding: 0.35em 0.4em; vertical-align: top; text-align: left; }
th { background: #eef3f7; font-weight: 700; }
tr { page-break-inside: avoid; break-inside: avoid; }
blockquote { margin: 0.8em 0; padding: 0.3em 0.8em; border-left: 3px solid #2E5C8A;
  color: #333; background: #f5f7f9; }
"""
open(os.path.join(BUILD, "mobile.css"), "w", encoding="utf-8").write(css)

cmd = [
    "pandoc", os.path.join(BUILD, "book.md"), "-o", OUT,
    "--from", "markdown+implicit_figures+pipe_tables", "--to", "epub3",
    "--epub-cover-image", os.path.join(BUILD, "cover.jpg"),
    "--css", os.path.join(BUILD, "mobile.css"),
    "--toc", "--toc-depth=2",
    "--metadata", "title=道路的长期记忆",
    "--metadata", "subtitle=道路数据管理系统的原理、指标与方法",
    "--metadata", "author=张福生",
    "--metadata", "lang=zh-CN",
    "--metadata", "rights=CC BY-NC-SA 4.0（知识共享 署名—非商业性使用—相同方式共享 4.0 国际许可协议）",
    "--metadata", "description=免费开源的电子书：道路数据管理系统的原理、指标与方法。",
    "--resource-path", BUILD,
]
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode != 0:
    print(r.stderr)
    raise SystemExit(r.returncode)

# 导航英文标签改为中文
tmpd = tempfile.mkdtemp()
with zipfile.ZipFile(OUT) as z:
    names = z.namelist()
    z.extractall(tmpd)
p = os.path.join(tmpd, "EPUB", "nav.xhtml")
t = open(p, encoding="utf-8").read()
t = (t.replace(">Title Page<", ">扉页<").replace(">Cover<", ">封面<")
     .replace(">Table of Contents<", ">目录<")
     .replace('aria-label="Title Page"', 'aria-label="扉页"')
     .replace('aria-label="Cover"', 'aria-label="封面"')
     .replace('aria-label="Table of Contents"', 'aria-label="目录"'))
open(p, "w", encoding="utf-8").write(t)
NEW = OUT + ".tmp"
with zipfile.ZipFile(NEW, "w") as z:
    z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
    for n in names:
        if n != "mimetype":
            z.write(os.path.join(tmpd, n), n, compress_type=zipfile.ZIP_DEFLATED)
os.replace(NEW, OUT)
shutil.rmtree(tmpd, ignore_errors=True)
print("EPUB saved:", OUT, round(os.path.getsize(OUT) / 1e6, 2), "MB")

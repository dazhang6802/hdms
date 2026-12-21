# -*- coding: utf-8 -*-
"""从书稿 Markdown 生成在线阅读静态站点（docs/），适合手机与桌面。"""
import os, re, shutil, subprocess, html

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHU = os.path.join(BASE, "书稿")
DOCS = os.path.join(BASE, "docs")
ASSETS = os.path.join(DOCS, "assets")
CHDIR = os.path.join(DOCS, "chapters")
os.makedirs(CHDIR, exist_ok=True)
os.makedirs(os.path.join(DOCS, "downloads"), exist_ok=True)

# 复制图片资源
if os.path.isdir(os.path.join(ASSETS, "图")):
    shutil.rmtree(os.path.join(ASSETS, "图"))
shutil.copytree(os.path.join(BASE, "图"), os.path.join(ASSETS, "图"))
shutil.copy2(os.path.join(BASE, "assets", "cover.png"), os.path.join(ASSETS, "cover.png"))

# 下载文件
for src, dst in [("道路的长期记忆.pdf", "road-memory.pdf"), ("道路的长期记忆.epub", "road-memory.epub")]:
    p = os.path.join(BASE, "dist", src)
    if os.path.exists(p):
        shutil.copy2(p, os.path.join(DOCS, "downloads", dst))
# 指标速查卡作为本书附件
p_cards = os.path.join(BASE, "附件", "道路的长期记忆-附件-指标速查卡.pdf")
if os.path.exists(p_cards):
    shutil.copy2(p_cards, os.path.join(DOCS, "downloads", "road-memory-cards.pdf"))

chapters = sorted(f for f in os.listdir(SHU) if re.match(r"\d\d-第.*\.md$", f))
FILES = ["00-序.md", "00-前言.md"] + chapters + [
    "附录A-数据与指标索引.md", "附录B-缩略语索引.md", "附录C-主题索引.md",
    "附录D-核心术语中英对照.md", "99-作者简介.md",
]

style = """
:root { --blue:#2E5C8A; --ink:#1c2530; --muted:#6b7a88; --bg:#fbfaf6; --line:#e4e0d6; }
* { box-sizing: border-box; }
body { margin: 0; font-family: "Noto Serif CJK SC", "Source Han Serif SC", "Songti SC", Georgia, serif;
  color: var(--ink); background: var(--bg); line-height: 1.85; }
a { color: var(--blue); text-decoration: none; }
a:hover { text-decoration: underline; }
.topbar { position: sticky; top: 0; z-index: 10; background: rgba(251,250,246,.96);
  border-bottom: 1px solid var(--line); padding: .65rem 1rem; display: flex; gap: 1rem;
  align-items: center; justify-content: space-between; font-family: "Noto Sans CJK SC", sans-serif; }
.topbar .brand { font-weight: 700; color: var(--ink); }
.topbar nav a { margin-left: 1rem; font-size: .92rem; }
main { max-width: 780px; margin: 0 auto; padding: 1.4rem 1.1rem 4rem; }
h1 { font-family: "Noto Sans CJK SC", sans-serif; font-size: 1.75rem; line-height: 1.35;
  margin: 1.1rem 0 .5rem; }
h2 { font-family: "Noto Sans CJK SC", sans-serif; font-size: 1.28rem; margin: 2rem 0 .5rem; }
h3 { font-family: "Noto Sans CJK SC", sans-serif; font-size: 1.08rem; margin: 1.4rem 0 .35rem; }
p { margin: .7rem 0; }
figure { margin: 1.2rem 0; }
img { max-width: 100%; height: auto; display: block; margin: 0 auto; }
figcaption { font-family: "Noto Sans CJK SC", sans-serif; font-size: .84rem; color: var(--muted);
  text-align: center; margin-top: .4rem; }
table { width: 100%; border-collapse: collapse; margin: 1rem 0; font-size: .82rem; line-height: 1.55;
  display: block; overflow-x: auto; white-space: normal; }
th, td { border: 1px solid #b9c4cd; padding: .35rem .45rem; vertical-align: top; text-align: left; }
th { background: #eef3f7; }
blockquote { margin: 1rem 0; padding: .3rem .9rem; border-left: 3px solid var(--blue);
  background: #f3f6f8; color: #2c3a46; }
.pager { display: flex; justify-content: space-between; gap: 1rem; margin-top: 2.5rem;
  padding-top: 1rem; border-top: 1px solid var(--line); font-family: "Noto Sans CJK SC", sans-serif; }
.meta { color: var(--muted); font-size: .88rem; }
.hero { display: grid; grid-template-columns: 220px 1fr; gap: 2rem; align-items: center;
  margin: 1.2rem 0 2rem; }
.hero img { width: 220px; border-radius: 2px; box-shadow: 0 6px 22px rgba(0,0,0,.18); }
.hero h1 { font-size: 2.05rem; margin: .1rem 0 .4rem; }
.hero .sub { font-size: 1.05rem; color: #3b4a57; }
.buttons { display: flex; flex-wrap: wrap; gap: .7rem; margin-top: 1.2rem; }
.btn { display: inline-block; padding: .55rem 1rem; border-radius: 4px; background: var(--blue);
  color: #fff !important; font-family: "Noto Sans CJK SC", sans-serif; font-size: .92rem; }
.btn.ghost { background: transparent; color: var(--blue) !important; border: 1px solid var(--blue); }
.toc { list-style: none; padding: 0; margin: .8rem 0 0; }
.toc li { padding: .55rem 0; border-bottom: 1px dashed var(--line); }
.toc .sec { font-family: "Noto Sans CJK SC", sans-serif; font-weight: 700; color: var(--muted);
  padding-top: 1.6rem; border: none; font-size: .88rem; letter-spacing: .08em; }
.footer { margin-top: 3rem; padding-top: 1.2rem; border-top: 1px solid var(--line);
  color: var(--muted); font-size: .85rem; }
@media (max-width: 640px) {
  .hero { grid-template-columns: 1fr; text-align: center; }
  .hero img { width: 170px; margin: 0 auto; }
  .hero h1 { font-size: 1.65rem; }
  .buttons { justify-content: center; }
  main { padding: 1rem .9rem 3rem; }
  table { font-size: .78rem; }
}
"""
open(os.path.join(ASSETS, "style.css"), "w", encoding="utf-8").write(style)

def render_md(md_path, out_path, title, prev_link, next_link):
    s = open(md_path, encoding="utf-8").read()
    s = s.replace("](../图/", "](../assets/图/")
    tmp = out_path + ".md"
    open(tmp, "w", encoding="utf-8").write(s)
    r = subprocess.run(
        ["pandoc", "-f", "markdown+implicit_figures+pipe_tables", "-t", "html5",
         "--wrap=none", tmp], capture_output=True, text=True)
    os.remove(tmp)
    if r.returncode != 0:
        print(r.stderr); raise SystemExit(1)
    body = r.stdout
    body = re.sub(r"<h1[^>]*>.*?</h1>", "", body, count=1, flags=re.S)
    body = body.replace('src="../图/', 'src="../assets/图/')
    pager = '<div class="pager">'
    pager += ('<a href="%s">← %s</a>' % (prev_link[0], html.escape(prev_link[1])) if prev_link else '<span></span>')
    pager += ('<a href="%s">%s →</a>' % (next_link[0], html.escape(next_link[1])) if next_link else '<span></span>')
    pager += '</div>'
    page = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · 道路的长期记忆</title>
<link rel="stylesheet" href="../assets/style.css">
</head>
<body>
<header class="topbar">
  <a class="brand" href="../index.html">道路的长期记忆</a>
  <nav><a href="../index.html">目录</a><a href="../index.html#download">下载</a></nav>
</header>
<main>
<h1>{html.escape(title)}</h1>
{body}
{pager}
<div class="footer">《道路的长期记忆：道路数据管理系统的原理、指标与方法》 · 张福生 编著 ·
<a href="https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh" target="_blank" rel="noopener">CC BY-NC-SA 4.0</a></div>
</main>
</body>
</html>"""
    open(out_path, "w", encoding="utf-8").write(page)

items = []
for i, f in enumerate(FILES):
    s = open(os.path.join(SHU, f), encoding="utf-8").read()
    m = re.search(r"^#\s+(.*)$", s, re.M)
    title = m.group(1).strip() if m else f
    page = "chapters/%02d.html" % (i + 1)
    items.append((f, title, page))

for i, (f, title, page) in enumerate(items):
    prev_link = (items[i - 1][2].replace("chapters/", ""), items[i - 1][1]) if i > 0 else None
    next_link = (items[i + 1][2].replace("chapters/", ""), items[i + 1][1]) if i + 1 < len(items) else None
    render_md(os.path.join(SHU, f), os.path.join(DOCS, page), title, prev_link, next_link)

toc_lis = []
for f, title, page in items:
    if f == "00-序.md":
        toc_lis.append('<li class="sec">前置</li>')
    if f == "01-第1章-道路的失忆.md":
        toc_lis.append('<li class="sec">正文</li>')
    if f == "附录A-数据与指标索引.md":
        toc_lis.append('<li class="sec">附录</li>')
    if f == "99-作者简介.md":
        toc_lis.append('<li class="sec">作者</li>')
    toc_lis.append('<li><a href="%s">%s</a></li>' % (page, html.escape(title)))

index = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>道路的长期记忆 · 免费开源电子书</title>
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
<header class="topbar">
  <span class="brand">道路的长期记忆</span>
  <nav><a href="#toc">目录</a><a href="#download">下载</a></nav>
</header>
<main>
<div class="hero">
  <img src="assets/cover.png" alt="《道路的长期记忆》封面">
  <div>
    <div class="meta">大张老师的交通课系列</div>
    <h1>道路的长期记忆</h1>
    <div class="sub">道路数据管理系统的原理、指标与方法</div>
    <div class="meta" style="margin-top:.7rem">张福生　编著 · 2026 年 12 月 · 免费开源电子书</div>
    <div class="buttons" id="download">
      <a class="btn" href="downloads/road-memory.pdf">下载 PDF</a>
      <a class="btn ghost" href="downloads/road-memory.epub">下载 EPUB</a>
      <a class="btn ghost" href="downloads/road-memory-cards.pdf">下载指标速查卡</a>
      <a class="btn ghost" href="#toc">在线阅读</a>
    </div>
  </div>
</div>
<p>本书用长期、连续、可比较、可复算的数据，为道路建立一套持续更新的记忆：记录的不只是某一年修了什么、装了什么，而是这条路的运行状态如何逐年变化，哪些变化是正常波动，哪些是功能退化的先兆，以及当初的判断在今天是否依然成立。</p>
<p>全书 32 章，分七篇，配图 40 幅，附录含数据与指标索引（190 项）、缩略语索引（44 条）、主题索引（79 个主题词）与核心术语中英对照（73 条）。</p>
<div class="footer">除另有说明外，本书采用 <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh" target="_blank" rel="noopener">知识共享 署名—非商业性使用—相同方式共享 4.0 国际许可协议（CC BY-NC-SA 4.0）</a> 授权。作者联系与反馈：8339075@qq.com</div>
<h2 id="toc">目录</h2>
<ul class="toc">
{''.join(toc_lis)}
</ul>
</main>
</body>
</html>"""
open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8").write(index)
open(os.path.join(DOCS, ".nojekyll"), "w").write("")
print("site saved:", os.path.join(DOCS, "index.html"), "pages:", len(items))

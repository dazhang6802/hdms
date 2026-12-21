# 道路的长期记忆：道路数据管理系统的原理、指标与方法

> 张福生　编著 · 免费开源电子书 · 2026 年 12 月

本书用长期、连续、可比较、可复算的数据，为道路建立一套持续更新的记忆：记录的不只是某一年修了什么、装了什么，而是这条路的运行状态如何逐年变化，哪些变化是正常波动，哪些是功能退化的先兆，以及当初的判断在今天是否依然成立。

全书 32 章，分七篇，配图 40 幅；附录含数据与指标索引（190 项）、缩略语索引（44 条）、主题索引（79 个主题词）与核心术语中英对照（73 条）。

## 在线阅读

- 在线阅读页：部署 GitHub Pages 后的地址为 `https://dazhang6802.github.io/hdms/`（仓库内对应 `docs/index.html`，可直接用浏览器打开本地文件预览）。
- 下载 PDF：`dist/道路的长期记忆.pdf`（在线阅读页内为 `docs/downloads/road-memory.pdf`）。
- 下载 EPUB：`dist/道路的长期记忆.epub`（在线阅读页内为 `docs/downloads/road-memory.epub`）。
- 下载指标速查卡：`附件/道路的长期记忆-附件-指标速查卡.pdf`（在线阅读页内为 `docs/downloads/road-memory-cards.pdf`）。速查卡共 190 张，按 A4 每页 6 张排版，可作为阅读本书时的随手查阅附件。

> 本仓库按“**Markdown 源 + 自动构建的 PDF/EPUB + 在线阅读页**”组织：改一份 Markdown，推送后由 GitHub Actions 自动重建三种产物并部署在线阅读页。

## 仓库结构

```text
.
├── 书稿/                  # 全书 Markdown 源文件（序、前言、32 章、附录 A–D、作者简介等，共 42 个 .md）
├── 图/                    # 插图源文件（PNG 300 dpi + PDF 矢量）与公式 SVG
├── 附件/
│   └── 道路的长期记忆-附件-指标速查卡.pdf   # 190 项指标速查卡（33 页）
├── assets/cover.png       # 封面图
├── scripts/
│   ├── build_pdf.py       # 生成 A4 版 PDF（WeasyPrint + PyMuPDF）
│   ├── build_epub.py      # 生成手机/阅读器版 EPUB3（pandoc）
│   ├── build_site.py      # 生成在线阅读静态站点（docs/）
│   └── requirements.txt   # Python 依赖
├── .github/workflows/
│   └── build.yml          # 推送 main 后自动构建 PDF/EPUB 并部署 GitHub Pages
├── docs/                  # 在线阅读页（index.html + chapters/ + assets/ + downloads/）
├── dist/                  # 构建产物：道路的长期记忆.pdf、道路的长期记忆.epub
├── Makefile               # make pdf / make epub / make site / make all
├── CITATION.cff           # 引用信息
└── LICENSE                # CC BY-NC-SA 4.0
```

## 本地构建

依赖：Python 3.12、pandoc，以及 Noto Sans/Serif CJK 字体。

```bash
# Ubuntu / Debian
sudo apt-get install -y pandoc libpango-1.0-0 libpangoft2-1.0-0 \
  libharfbuzz0b libcairo2 libgdk-pixbuf-2.0-0 fonts-noto-cjk

pip install -r scripts/requirements.txt

python3 scripts/build_pdf.py     # -> dist/道路的长期记忆.pdf
python3 scripts/build_epub.py    # -> dist/道路的长期记忆.epub
python3 scripts/build_site.py    # -> docs/ 并在 docs/downloads/ 放入 PDF/EPUB
# 或：make all
```

`build_site.py` 读取 `书稿/` 下各章 Markdown 与 `图/`，生成按章分页的静态站点；站点无外部依赖，可直接托管在 GitHub Pages、Gitee Pages 或任意静态服务器。

## 自动构建与在线阅读

1. 把本仓库推送到 GitHub（`main` 分支）。
2. 在仓库 **Settings → Pages → Build and deployment** 中把 Source 设为 **GitHub Actions**。
3. 推送后，`Build book (PDF / EPUB / Pages)` 工作流会：
   - 安装 pandoc、字体与 Python 依赖；
   - 依次执行 `build_pdf.py`、`build_epub.py`、`build_site.py`；
   - 把 PDF/EPUB 作为 Actions artifact 上传（仓库 **Releases** 可自行归档）；
   - 把 `docs/` 部署到 GitHub Pages，在线阅读页随书稿更新。

修改书稿时只需编辑 `书稿/` 下相应 `.md`（图片放 `图/`），提交推送即可。

### 仓库地址

- 源码仓库：https://github.com/dazhang6802/hdms
- 在线阅读：https://dazhang6802.github.io/hdms/
- 反馈与问题：https://github.com/dazhang6802/hdms/issues

## 书稿说明

- `书稿/00-书稿目录.md` 记录各文件字数与全书统计；`图表目录.md` 为图目录。
- 正文 32 章、七篇；23 章分上、下两个文件。
- 插图 40 幅均在正文首次引用处随文排入；公式为 SVG 矢量图。
- 各章参考文献列于章末（章内编号），全书共 18 篇、21 条章末条目。

## 许可与反馈

除另有说明外，本书采用 **知识共享 署名—非商业性使用—相同方式共享 4.0 国际许可协议（CC BY-NC-SA 4.0）** 授权：可免费阅读、下载、复制、传阅和改编，但须注明作者与出处，不得用于商业目的，改编作品须以相同协议共享。详见 [LICENSE](LICENSE)。

- 作者联系与反馈邮箱：8339075@qq.com
- 发现错误或有修改建议，欢迎提交 Issue 或邮件反馈。

# 一键构建：PDF、EPUB 与在线阅读页
.PHONY: all pdf epub site clean

all: pdf epub site

pdf:
	python3 scripts/build_pdf.py

epub:
	python3 scripts/build_epub.py

site:
	python3 scripts/build_site.py

clean:
	rm -rf build docs/chapters docs/assets docs/downloads dist

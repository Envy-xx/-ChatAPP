import json
from pathlib import Path

from docx import Document
from docx.enum.text import WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.shared import Pt


ROOT = Path(__file__).resolve().parents[1]
DESKTOP = Path.home() / "Desktop"


def set_font(run):
    run.font.name = "宋体"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    run._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    run.font.size = Pt(12)


def main():
    docx = next(DESKTOP.glob("移动应用开发综合实践-设计报告-即时聊天APP-运行截图整改版.docx"))
    data = json.loads((ROOT / "docs" / "report-assets" / "real_screenshot_page_map.json").read_text(encoding="utf-8-sig"))
    page_map = {i["title"]: int(i["page"]) for i in data["items"]}
    doc = Document(docx)
    toc_idx = next(i for i, p in enumerate(doc.paragraphs) if p.text.strip() == "目录")
    body_idx = next(i for i, p in enumerate(doc.paragraphs) if p.text.strip() == "第一章 绪论")
    for p in doc.paragraphs[toc_idx + 1:body_idx]:
        raw = p.text.strip()
        if not raw:
            continue
        title = raw.split("\t")[0].strip()
        page = page_map.get(title)
        if not page:
            continue
        p.clear()
        run = p.add_run(f"{title}\t{page}")
        set_font(run)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        p.paragraph_format.first_line_indent = Pt(0)
    doc.save(docx)
    print(docx)
    print("pageCount", data["pageCount"])


if __name__ == "__main__":
    main()

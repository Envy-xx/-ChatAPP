import json
from pathlib import Path

from docx import Document


DESKTOP = Path.home() / "Desktop"
ROOT = Path(__file__).resolve().parents[1]


def main():
    docx = next(p for p in DESKTOP.glob("移动应用开发综合实践-设计报告-即时聊天APP-最终整改版.docx") if not p.name.startswith("~$"))
    page_data = json.loads((ROOT / "docs" / "report-assets" / "page_map.json").read_text(encoding="utf-8-sig"))
    page_map = {item["title"]: int(item["page"]) for item in page_data["items"]}
    doc = Document(docx)
    toc_idx = next(i for i, p in enumerate(doc.paragraphs) if p.text.strip() == "目录")
    body_idx = next(i for i, p in enumerate(doc.paragraphs) if p.text.strip() == "第一章 绪论")
    for p in doc.paragraphs[toc_idx + 1:body_idx]:
        title = p.text.split("\t")[0].strip()
        if not title:
            continue
        page = page_map.get(title)
        if page:
            p.text = f"{title}\t{page}"
    doc.save(docx)
    print(docx)
    print("pageCount", page_data["pageCount"])


if __name__ == "__main__":
    main()

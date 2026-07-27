from __future__ import annotations

import json
import shutil
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.shared import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
DESKTOP = Path.home() / "Desktop"
UI_DIR = ROOT / "docs" / "ui"


def set_run_font(run, name="宋体", size=12, bold=None):
    run.font.name = name
    if run._element.rPr is None:
        run._element.get_or_add_rPr()
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def body_format(p, first_line=True):
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.first_line_indent = Pt(24 if first_line else 0)
    for r in p.runs:
        set_run_font(r, "宋体", 12)


def caption_format(p):
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    for r in p.runs:
        set_run_font(r, "黑体", 10.5, True)


def delete_paragraph(p):
    el = p._element
    el.getparent().remove(el)
    p._p = p._element = None


def para_index(doc, text, start=0):
    for i, p in enumerate(doc.paragraphs[start:], start=start):
        if p.text.strip() == text:
            return i
    raise RuntimeError(f"未找到段落: {text}")


def rebuild_real_screenshots(doc: Document):
    start = para_index(doc, "5.2.1 页面运行截图")
    end = para_index(doc, "5.3 非功能测试", start)
    anchor = doc.paragraphs[end]
    # Remove old generated/prototype screenshot content under 5.2.1, keep heading itself.
    for p in list(doc.paragraphs[start + 1:end]):
        delete_paragraph(p)

    intro = anchor.insert_paragraph_before(
        "以下截图为系统实际运行界面，截图来源于项目 docs/ui 目录，覆盖密码登录、验证码登录、注册、消息列表、好友、群聊、对话和个人资料等主要页面，用于证明系统页面已经完成并能够正常运行。"
    )
    body_format(intro)

    screenshots = [
        ("密码登录运行截图.png", "密码登录运行截图"),
        ("验证码登录运行截图.png", "验证码登录运行截图"),
        ("注册运行截图.png", "注册运行截图"),
        ("消息运行截图.png", "消息列表运行截图"),
        ("好友运行截图.png", "好友列表运行截图"),
        ("群聊运行截图.png", "群聊运行截图"),
        ("对话运行截图.png", "聊天对话运行截图"),
        ("个人资料运行截图.png", "个人资料运行截图"),
    ]
    for idx, (filename, title) in enumerate(screenshots, start=1):
        path = UI_DIR / filename
        if not path.exists():
            continue
        p = anchor.insert_paragraph_before()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Pt(0)
        p.add_run().add_picture(str(path), width=Inches(2.75))
        cap = anchor.insert_paragraph_before(f"图5-{idx} {title}")
        caption_format(cap)


def rebuild_toc(doc: Document):
    toc_idx = para_index(doc, "目录")
    body_idx = para_index(doc, "第一章 绪论", toc_idx)
    body_anchor = doc.paragraphs[body_idx]
    for p in list(doc.paragraphs[toc_idx + 1:body_idx]):
        delete_paragraph(p)

    headings = []
    body_seen = False
    for p in doc.paragraphs:
        if p.text.strip() == "第一章 绪论":
            body_seen = True
        if not body_seen:
            continue
        if p.style.name in ("Heading 1", "Heading 2", "Heading 3") and p.text.strip():
            headings.append({"level": int(p.style.name.split()[-1]), "title": p.text.strip()})

    for h in headings:
        p = body_anchor.insert_paragraph_before()
        style_name = f"toc {min(h['level'], 3)}"
        if style_name in doc.styles:
            p.style = style_name
        label = ("  " * (h["level"] - 1)) + h["title"]
        run = p.add_run(f"{label}\t0")
        set_run_font(run, "宋体", 12)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        p.paragraph_format.first_line_indent = Pt(0)
    return headings


def main():
    source_candidates = [
        DESKTOP / "移动应用开发综合实践-设计报告-即时聊天APP-最终整改版.docx",
        DESKTOP / "移动应用开发综合实践-设计报告-即时聊天APP-格式修正版.docx",
    ]
    source = next(p for p in source_candidates if p.exists())
    output = DESKTOP / "移动应用开发综合实践-设计报告-即时聊天APP-运行截图整改版.docx"
    shutil.copyfile(source, output)
    doc = Document(output)
    rebuild_real_screenshots(doc)
    headings = rebuild_toc(doc)
    doc.save(output)
    (ROOT / "docs" / "report-assets" / "real_screenshot_toc_headings.json").write_text(
        json.dumps(headings, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(output)


if __name__ == "__main__":
    main()

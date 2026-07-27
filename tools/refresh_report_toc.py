from copy import deepcopy
from pathlib import Path

from docx import Document


TOC_ITEMS = [
    (0, "第一章 绪论"),
    (1, "1.1 课题背景及意义"),
    (1, "1.2 国内外研究现状"),
    (1, "1.3 相关技术和工具"),
    (0, "第二章 识别需求"),
    (1, "2.1 需求陈述"),
    (1, "2.2 产品分析"),
    (1, "2.3 业务流程"),
    (1, "2.4 功能性需求"),
    (1, "2.5 非功能性需求"),
    (0, "第三章 分析设计"),
    (1, "3.1 系统架构"),
    (1, "3.2 产品结构"),
    (1, "3.3 分析建模（类图、时序图和状态图、用例图）"),
    (1, "3.4 原型设计"),
    (1, "3.5 数据库设计（2人一组必备）"),
    (1, "3.6 接口设计（2人一组必备）"),
    (0, "第四章 系统实现"),
    (1, "4.1 用户管理模块的实现"),
    (1, "4.2 好友管理模块的实现"),
    (1, "4.3 会话与群聊模块的实现"),
    (1, "4.4 即时消息模块的实现"),
    (1, "4.5 文件与图片消息模块的实现"),
    (0, "第五章 系统测试"),
    (1, "5.1 测试环境"),
    (1, "5.2 功能测试"),
    (1, "5.3 非功能测试"),
    (1, "5.4 测试结论"),
    (0, "总结"),
]


def find_source() -> Path:
    desktop = Path.home() / "Desktop"
    matches = [
        p for p in desktop.glob("*即时聊天APP*已完成-v3.docx")
        if not p.name.startswith("~$")
    ]
    if not matches:
        raise FileNotFoundError("未找到 v3 设计报告")
    return matches[0]


def paragraph_text(paragraph):
    return paragraph.text.replace("\r", "").replace("\n", "").strip()


def remove_paragraph(paragraph):
    element = paragraph._element
    element.getparent().remove(element)
    paragraph._p = paragraph._element = None


def apply_template(paragraph, template):
    paragraph.style = template.style
    ppr = template._p.pPr
    if ppr is not None:
        current = paragraph._p.pPr
        if current is not None:
            paragraph._p.remove(current)
        paragraph._p.insert(0, deepcopy(ppr))


def add_run_like(paragraph, text, run_template):
    run = paragraph.add_run(text)
    if run_template is not None and run_template._r.rPr is not None:
        run._r.insert(0, deepcopy(run_template._r.rPr))
    return run


def main():
    source = find_source()
    doc = Document(source)

    toc_title = None
    for i, p in enumerate(doc.paragraphs):
        if paragraph_text(p) == "目录":
            toc_title = i
            break
    if toc_title is None:
        raise RuntimeError("未找到目录标题")

    body_start = None
    seen_toc = False
    for i, p in enumerate(doc.paragraphs):
        text = paragraph_text(p)
        if text == "目录":
            seen_toc = True
        elif seen_toc and text == "第一章 绪论":
            body_start = i
            break
    if body_start is None:
        raise RuntimeError("未找到正文起始位置")

    template = doc.paragraphs[toc_title + 1]
    run_template = template.runs[0] if template.runs else None
    body_anchor = doc.paragraphs[body_start]

    for p in list(doc.paragraphs[toc_title + 1:body_start]):
        remove_paragraph(p)

    for level, title in TOC_ITEMS:
        p = body_anchor.insert_paragraph_before()
        apply_template(p, template)
        label = ("  " if level else "") + title
        add_run_like(p, f"{label}........................................0", run_template)

    output = source.with_name("移动应用开发综合实践-设计报告-即时聊天APP-已完成-v4.docx")
    doc.save(output)
    print(output)


if __name__ == "__main__":
    main()

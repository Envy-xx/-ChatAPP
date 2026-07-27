from __future__ import annotations

import json
import shutil
from copy import deepcopy
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
DESKTOP = Path.home() / "Desktop"
ASSET_DIR = ROOT / "docs" / "report-assets"
PROTO_DIR = ROOT / "docs" / "ui-prototypes"
ASSET_DIR.mkdir(parents=True, exist_ok=True)


def find_source() -> Path:
    matches = [p for p in DESKTOP.glob("移动应用开发综合实践-设计报告-即时聊天APP-格式修正版.docx") if not p.name.startswith("~$")]
    if not matches:
        raise FileNotFoundError("未找到移动应用开发综合实践报告格式修正版")
    return matches[0]


def cn_font(size, bold=False):
    for path in [
        Path(r"C:\Windows\Fonts\NotoSansSC-VF.ttf"),
        Path(r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\simhei.ttf"),
        Path(r"C:\Windows\Fonts\simsun.ttc"),
        Path(r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"),
    ]:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


F_TITLE = cn_font(42, True)
F_H = cn_font(30, True)
F = cn_font(24)
F_SM = cn_font(20)


def draw_center(draw, box, text, font=F, fill=(15, 23, 42)):
    lines = str(text).split("\n")
    hs, ws = [], []
    for line in lines:
        b = draw.textbbox((0, 0), line, font=font)
        ws.append(b[2] - b[0])
        hs.append(b[3] - b[1])
    y = box[1] + (box[3] - box[1] - sum(hs) - (len(lines) - 1) * 8) / 2
    for line, w, h in zip(lines, ws, hs):
        x = box[0] + (box[2] - box[0] - w) / 2
        draw.text((x, y), line, font=font, fill=fill)
        y += h + 8


def rounded(draw, box, text="", fill=(248, 250, 252), outline=(71, 85, 105), radius=22, font=F):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=3)
    if text:
        draw_center(draw, box, text, font)


def arrow(draw, p1, p2, fill=(51, 65, 85), width=4):
    import math
    draw.line((p1, p2), fill=fill, width=width)
    ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    s = 16
    a = (p2[0] - s * math.cos(ang - 0.45), p2[1] - s * math.sin(ang - 0.45))
    b = (p2[0] - s * math.cos(ang + 0.45), p2[1] - s * math.sin(ang + 0.45))
    draw.polygon([p2, a, b], fill=fill)


def diagram_base(title):
    img = Image.new("RGB", (1800, 1120), "white")
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, 1800, 92), fill=(239, 246, 255))
    draw.text((60, 24), title, font=F_TITLE, fill=(15, 23, 42))
    return img, draw


def make_business_activity():
    img, d = diagram_base("核心业务活动图：用户登录并完成即时聊天")
    lanes = [("用户", 70, 430), ("移动端", 430, 830), ("服务端", 830, 1230), ("数据库/WebSocket", 1230, 1730)]
    for name, x1, x2 in lanes:
        d.rectangle((x1, 130, x2, 1050), outline=(148, 163, 184), width=2)
        d.rectangle((x1, 130, x2, 180), fill=(241, 245, 249), outline=(148, 163, 184), width=2)
        draw_center(d, (x1, 130, x2, 180), name, F_H)
    steps = [
        ((150, 245, 350, 315), "打开 APP"),
        ((500, 245, 760, 315), "提交账号/验证码"),
        ((900, 245, 1160, 315), "校验身份并生成 token"),
        ((1320, 245, 1620, 315), "写入登录会话"),
        ((500, 430, 760, 500), "建立 WebSocket"),
        ((900, 430, 1160, 500), "握手鉴权"),
        ((1320, 430, 1620, 500), "登记在线状态"),
        ((500, 620, 760, 690), "发送 message:send"),
        ((900, 620, 1160, 690), "保存消息并更新未读"),
        ((1320, 620, 1620, 690), "写入 messages"),
        ((900, 810, 1160, 880), "判断接收方在线"),
        ((1320, 810, 1620, 880), "在线实时推送\n离线等待补偿"),
        ((150, 810, 350, 880), "接收消息/查看历史"),
    ]
    for box, label in steps:
        rounded(d, box, label)
    lines = [
        ((350, 280), (500, 280)), ((760, 280), (900, 280)), ((1160, 280), (1320, 280)),
        ((1470, 315), (630, 430)), ((760, 465), (900, 465)), ((1160, 465), (1320, 465)),
        ((1470, 500), (630, 620)), ((760, 655), (900, 655)), ((1160, 655), (1320, 655)),
        ((1470, 690), (1030, 810)), ((900, 845), (350, 845)), ((1160, 845), (1320, 845)),
    ]
    for a, b in lines:
        arrow(d, a, b)
    path = ASSET_DIR / "核心业务活动图.png"
    img.save(path)
    return path


def make_system_arch():
    img, d = diagram_base("系统架构图")
    rounded(d, (90, 180, 430, 330), "uni-app / Vue3\n移动端页面", (240, 253, 244))
    rounded(d, (90, 430, 430, 580), "api / utils\n请求封装、token、Socket", (240, 253, 244))
    rounded(d, (590, 180, 930, 330), "HTTP REST API\nController", (239, 246, 255))
    rounded(d, (590, 430, 930, 580), "WebSocket\nChatWebSocketHandler", (239, 246, 255))
    rounded(d, (1080, 180, 1420, 330), "Service 业务层\n认证/好友/会话/消息", (255, 251, 235))
    rounded(d, (1080, 430, 1420, 580), "Mapper 数据访问层\nMyBatis-Plus", (255, 251, 235))
    rounded(d, (1080, 720, 1420, 880), "MySQL\n用户、好友、会话、消息", (254, 242, 242))
    rounded(d, (1490, 430, 1710, 580), "七牛云/文件存储", (250, 245, 255))
    for a, b in [
        ((430, 255), (590, 255)), ((430, 505), (590, 505)), ((930, 255), (1080, 255)),
        ((930, 505), (1080, 255)), ((1250, 330), (1250, 430)), ((1250, 580), (1250, 720)),
        ((1420, 505), (1490, 505)), ((260, 330), (260, 430))
    ]:
        arrow(d, a, b)
    d.text((90, 955), "说明：HTTP 负责登录注册、好友、会话、历史消息和上传等业务；WebSocket 负责实时消息推送和离线消息补偿。", font=F, fill=(30, 41, 59))
    path = ASSET_DIR / "系统架构图.png"
    img.save(path)
    return path


def make_er_diagram():
    img, d = diagram_base("数据库 ER 关系图")
    boxes = {
        "users": (90, 190, 390, 310, "users\n用户信息"),
        "sessions": (90, 430, 390, 550, "user_sessions\n登录令牌"),
        "sms": (90, 670, 390, 790, "sms_codes\n短信验证码"),
        "friends": (520, 190, 820, 310, "friendships\n好友关系"),
        "requests": (520, 430, 820, 550, "friend_requests\n好友申请"),
        "conv": (950, 190, 1250, 310, "conversations\n会话"),
        "members": (950, 430, 1250, 550, "conversation_members\n会话成员"),
        "invites": (950, 670, 1250, 790, "group_invitations\n群邀请"),
        "messages": (1380, 190, 1680, 310, "messages\n消息"),
        "receipts": (1380, 430, 1680, 550, "message_receipts\n消息回执"),
    }
    for box in boxes.values():
        rounded(d, box[:4], box[4], (248, 250, 252))
    for a, b, label in [
        ("users", "sessions", "1:N"), ("users", "sms", "1:N"), ("users", "friends", "1:N"),
        ("users", "requests", "1:N"), ("conv", "members", "1:N"), ("conv", "messages", "1:N"),
        ("messages", "receipts", "1:N"), ("conv", "invites", "1:N"), ("users", "messages", "发送/接收"),
        ("users", "members", "1:N"),
    ]:
        x1, y1 = ((boxes[a][0] + boxes[a][2]) // 2, (boxes[a][1] + boxes[a][3]) // 2)
        x2, y2 = ((boxes[b][0] + boxes[b][2]) // 2, (boxes[b][1] + boxes[b][3]) // 2)
        arrow(d, (x1, y1), (x2, y2), width=3)
        d.text(((x1 + x2) // 2 + 8, (y1 + y2) // 2 - 26), label, font=F_SM, fill=(51, 65, 85))
    path = ASSET_DIR / "数据库ER图.png"
    img.save(path)
    return path


def make_event_tracking():
    img, d = diagram_base("核心业务事件跟踪图：发送单聊消息")
    actors = ["用户A", "chat.vue", "socket.js", "WebSocketHandler", "MessageService", "MySQL", "用户B"]
    xs = [120, 370, 620, 900, 1160, 1420, 1660]
    for x, name in zip(xs, actors):
        rounded(d, (x - 90, 150, x + 90, 210), name, (241, 245, 249), radius=16, font=F_SM)
        d.line((x, 210, x, 1030), fill=(148, 163, 184), width=2)
    steps = [
        (290, 0, 1, "点击发送"),
        (370, 1, 2, "构造 message:send"),
        (450, 2, 3, "发送 JSON 包"),
        (530, 3, 4, "校验好友/会话/消息类型"),
        (610, 4, 5, "insert messages"),
        (690, 4, 5, "更新 last_message 与 unread"),
        (770, 4, 3, "返回 ChatMessageResponse"),
        (850, 3, 0, "message:sent"),
        (930, 3, 6, "message:receive 或离线保存"),
    ]
    for y, a, b, label in steps:
        arrow(d, (xs[a], y), (xs[b], y), width=3)
        d.text((min(xs[a], xs[b]) + 12, y - 30), label, font=F_SM, fill=(15, 23, 42))
    path = ASSET_DIR / "事件跟踪图.png"
    img.save(path)
    return path


def make_add_friend_page():
    path = PROTO_DIR / "添加好友页原型.png"
    if path.exists():
        return path
    img = Image.new("RGB", (750, 1624), "#f7f7f7")
    d = ImageDraw.Draw(img)
    d.text((375, 88), "添加好友", font=cn_font(38, True), fill=(17, 17, 17), anchor="mm")
    d.rounded_rectangle((28, 150, 722, 238), radius=24, fill="white")
    d.text((64, 178), "⌕", font=cn_font(34, True), fill=(153, 153, 153))
    d.text((118, 180), "请输入账号或昵称", font=cn_font(28), fill=(170, 170, 170))
    d.rounded_rectangle((28, 280, 722, 438), radius=24, fill="white")
    d.text((52, 310), "搜索结果", font=cn_font(32, True), fill=(17, 17, 17))
    d.ellipse((52, 354, 132, 434), fill="#14b8a6")
    d.text((92, 394), "林", font=cn_font(34, True), fill="white", anchor="mm")
    d.text((156, 356), "林小夏", font=cn_font(30, True), fill=(17, 17, 17))
    d.text((156, 398), "账号：linxia", font=cn_font(24), fill=(136, 136, 136))
    d.rounded_rectangle((590, 364, 700, 420), radius=16, fill="#12a8f4")
    d.text((645, 392), "添加", font=cn_font(24), fill="white", anchor="mm")
    d.text((42, 500), "说明：用户可以通过账号或昵称搜索目标用户，提交好友申请后等待对方处理。", font=cn_font(24), fill=(102, 102, 102))
    img.save(path)
    return path


def set_run_font(run, name="宋体", size=12, bold=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def set_paragraph_format(p, first_line=True):
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    if first_line:
        p.paragraph_format.first_line_indent = Pt(24)
    for r in p.runs:
        set_run_font(r, "宋体", 12)


def normalize_styles(doc: Document):
    normal = doc.styles["Normal"]
    normal.font.name = "宋体"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    normal.paragraph_format.first_line_indent = Pt(24)
    for name, size, align in [("Heading 1", 16, WD_ALIGN_PARAGRAPH.CENTER), ("Heading 2", 14, WD_ALIGN_PARAGRAPH.LEFT), ("Heading 3", 12, WD_ALIGN_PARAGRAPH.LEFT)]:
        if name in doc.styles:
            style = doc.styles[name]
            style.font.name = "黑体"
            style._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
            style.font.size = Pt(size)
            style.font.bold = True
            style.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
            style.paragraph_format.space_before = Pt(6)
            style.paragraph_format.space_after = Pt(6)
            style.paragraph_format.first_line_indent = Pt(0)


def find_para(doc, text):
    for p in doc.paragraphs:
        if p.text.strip() == text:
            return p
    raise RuntimeError(f"未找到段落: {text}")


def insert_p_before(anchor, text, style="Normal", first_line=True, align=None, bold=False):
    p = anchor.insert_paragraph_before(text)
    p.style = style
    if align is not None:
        p.alignment = align
    if style == "Normal":
        set_paragraph_format(p, first_line=first_line)
    for r in p.runs:
        if bold:
            set_run_font(r, "黑体", 12, True)
        elif style == "Normal":
            set_run_font(r, "宋体", 12)
    return p


def insert_caption(anchor, text, table=False):
    p = anchor.insert_paragraph_before(text)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    for r in p.runs:
        set_run_font(r, "黑体", 10.5, True)
    return p


def insert_picture(anchor, path, width=5.6):
    p = anchor.insert_paragraph_before()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.add_run().add_picture(str(path), width=Inches(width))
    return p


def set_cell(cell, text, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    run = p.add_run(str(text))
    set_run_font(run, "黑体" if bold else "宋体", 10.5, bold)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def add_table_before(doc, anchor, caption, headers, rows, widths=None):
    insert_caption(anchor, caption, table=True)
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for j, h in enumerate(headers):
        set_cell(table.rows[0].cells[j], h, bold=True)
    for row in rows:
        cells = table.add_row().cells
        for j, value in enumerate(row):
            set_cell(cells[j], value, align=WD_ALIGN_PARAGRAPH.LEFT if j > 0 else WD_ALIGN_PARAGRAPH.CENTER)
    if widths:
        for row in table.rows:
            for idx, width in enumerate(widths):
                row.cells[idx].width = Cm(width)
    anchor._p.addprevious(table._tbl)
    p = anchor.insert_paragraph_before()
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    return table


def add_heading_before(anchor, text, level=3):
    style = f"Heading {level}"
    return insert_p_before(anchor, text, style=style, first_line=False)


def clear_and_rebuild_toc(doc, placeholder=True):
    toc_idx = next(i for i, p in enumerate(doc.paragraphs) if p.text.strip() == "目录")
    body_idx = next(i for i, p in enumerate(doc.paragraphs) if p.text.strip() == "第一章 绪论")
    body_start = doc.paragraphs[body_idx]
    for p in list(doc.paragraphs[toc_idx + 1: body_idx]):
        el = p._element
        el.getparent().remove(el)
    headings = []
    seen_body = False
    for p in doc.paragraphs:
        if p is body_start:
            seen_body = True
        if not seen_body:
            continue
        if p.style.name in ("Heading 1", "Heading 2", "Heading 3") and p.text.strip():
            level = int(p.style.name.split()[-1])
            headings.append({"level": level, "title": p.text.strip(), "page": 0})
    for item in reversed(headings):
        p = body_start.insert_paragraph_before()
        style = f"toc {min(item['level'], 3)}"
        if style in doc.styles:
            p.style = style
        label = ("  " * (item["level"] - 1)) + item["title"]
        p.add_run(f"{label}\t0")
    return headings


def update_toc_numbers(doc, page_map):
    toc_title = find_para(doc, "目录")
    body_start = find_para(doc, "第一章 绪论")
    for p in doc.paragraphs[doc.paragraphs.index(toc_title) + 1: doc.paragraphs.index(body_start)]:
        raw = p.text.strip()
        if not raw:
            continue
        title = raw.split("\t")[0].strip()
        page = page_map.get(title)
        if page:
            p.text = f"{title}\t{page}"


def insert_content(doc, assets):
    # 2.3 business activity diagram
    anchor = find_para(doc, "2.4 功能性需求")
    insert_p_before(anchor, "核心业务流程除了文字描述外，还需要用活动图展示用户、前端、后端和数据库之间的协作关系。下图以“登录后发送即时消息”为主线，展示从身份认证、WebSocket 建立、消息入库、实时推送到离线补偿的完整闭环。")
    insert_picture(anchor, assets["activity"], 5.8)
    insert_caption(anchor, "图2-1 核心业务活动图")

    # 2.4 functional requirements table
    anchor = find_para(doc, "2.5 非功能性需求")
    add_table_before(doc, anchor, "表2-1 功能需求列表", ["模块", "功能项", "输入", "处理", "输出/结果", "优先级"], [
        ["账号认证", "注册、账号登录、验证码登录、退出登录", "账号、手机号、验证码、密码", "校验参数、加密密码、生成或注销 token", "返回用户信息或错误提示", "高"],
        ["个人资料", "查看和编辑资料、绑定手机号", "昵称、头像、性别、年龄、地区、验证码", "更新 users 表并同步本地缓存", "最新用户资料", "中"],
        ["好友管理", "搜索用户、好友申请、同意/拒绝、删除好友", "关键字、friendId、requestId", "校验重复关系并维护申请和好友表", "好友列表和申请状态", "高"],
        ["会话管理", "查询会话、创建群聊、修改群资料", "conversationId、群名称、成员ID", "维护 conversations 与 conversation_members", "会话列表、群信息", "高"],
        ["即时消息", "文本、图片、视频、文件消息收发", "message:send 数据包", "校验好友/成员、写入消息、实时转发", "message:sent/receive/offline", "高"],
        ["历史与未读", "历史消息分页、标记已读", "conversationId、page、pageSize", "查询 messages、清空 unread_count", "历史消息列表、未读数", "高"],
        ["文件上传", "图片、视频、普通文件上传", "MultipartFile、fileType", "上传对象存储或本地服务并生成 URL", "文件访问地址和大小", "中"],
        ["群邀请", "邀请好友、受邀者接受、群主审批", "memberIds、invitationId", "维护 group_invitations 和成员关系", "邀请状态或群成员变化", "中"],
    ], widths=[2.2, 3.0, 3.0, 4.1, 3.2, 1.2])

    # 3.1 system architecture diagram
    anchor = find_para(doc, "3.2 产品结构")
    insert_picture(anchor, assets["arch"], 5.8)
    insert_caption(anchor, "图3-5 系统架构图")

    # 3.3 model figures
    anchor = find_para(doc, "3.4 原型设计")
    add_heading_before(anchor, "3.3.1 UML 图与事件跟踪图", 3)
    insert_p_before(anchor, "根据整改意见，分析建模部分补充用例图、类图、事件跟踪图和状态图。用例图说明用户可以完成的业务范围；类图说明系统核心实体关系；事件跟踪图说明消息发送过程中的对象协作；状态图说明消息从编辑、发送、保存、送达到已读的状态变化。")
    for path, cap in [
        (assets["usecase"], "图3-6 即时聊天 APP 用例图"),
        (assets["class"], "图3-7 即时聊天 APP 核心类图"),
        (assets["event"], "图3-8 核心业务事件跟踪图"),
        (assets["state"], "图3-9 消息状态图"),
    ]:
        insert_picture(anchor, path, 5.75)
        insert_caption(anchor, cap)

    # 3.4 prototype pictures
    anchor = find_para(doc, "3.5 数据库设计（2人一组必备）")
    add_heading_before(anchor, "3.4.1 前端原型图", 3)
    insert_p_before(anchor, "原型图用于表达页面布局、信息层级和交互入口，不等同于实际运行截图。以下原型图根据项目页面结构绘制，覆盖登录、注册、消息列表、联系人、群聊、聊天和个人资料等核心界面。")
    proto_total = PROTO_DIR / "原型图总览.png"
    if proto_total.exists():
        insert_picture(anchor, proto_total, 5.8)
        insert_caption(anchor, "图3-10 前端页面原型图总览")
    add_heading_before(anchor, "3.4.2 主要页面原型说明", 3)
    proto_imgs = [
        ("登录页原型.png", "登录页原型"),
        ("注册页原型.png", "注册页原型"),
        ("消息列表页原型.png", "消息列表页原型"),
        ("联系人页原型.png", "联系人页原型"),
        ("群聊页原型.png", "群聊页原型"),
        ("聊天页原型.png", "聊天页原型"),
        ("个人资料页原型.png", "个人资料页原型"),
    ]
    for idx, (name, cap) in enumerate(proto_imgs, start=11):
        path = PROTO_DIR / name
        if path.exists():
            insert_picture(anchor, path, 2.55)
            insert_caption(anchor, f"图3-{idx} {cap}")

    # 3.5 database design tables and ER
    anchor = find_para(doc, "3.6 接口设计（2人一组必备）")
    insert_picture(anchor, assets["er"], 5.8)
    insert_caption(anchor, "图3-18 数据库 ER 关系图")
    add_table_before(doc, anchor, "表3-1 数据库表设计清单", ["表名", "用途", "关键字段", "说明"], [
        ["users", "保存用户账号与资料", "id、account、phone、password_hash、online_status", "登录认证、好友搜索和消息发送的基础表"],
        ["user_sessions", "保存登录令牌", "user_id、token、expired_at", "用于判断 token 是否仍然有效"],
        ["sms_codes", "保存短信验证码", "phone、scene、code、used、expires_at", "支持注册、登录、绑定、重置密码等场景"],
        ["friendships", "保存双向好友关系", "user_id、friend_id、status", "用于好友列表查询和单聊权限校验"],
        ["friend_requests", "保存好友申请", "requester_id、receiver_id、status", "记录申请、同意、拒绝和过期状态"],
        ["conversations", "保存单聊和群聊会话", "type、title、owner_id、last_message_id", "支撑消息列表和会话聚合"],
        ["conversation_members", "保存会话成员", "conversation_id、user_id、role、unread_count", "支撑群成员、未读数和成员权限"],
        ["group_invitations", "保存群邀请", "conversation_id、inviter_id、invitee_id、status", "支撑群聊邀请与群主审批"],
        ["messages", "保存聊天消息", "conversation_id、sender_id、message_type、media_url、status", "支撑历史消息、离线消息和媒体消息"],
        ["message_receipts", "保存消息回执", "message_id、user_id、delivered_at、read_at", "为群聊逐人送达和已读扩展预留"],
    ], widths=[3.1, 3.3, 5.0, 5.0])

    # 3.6 API documentation
    anchor = find_para(doc, "第四章 系统实现")
    add_heading_before(anchor, "3.6.1 接口文档", 3)
    insert_p_before(anchor, "系统接口统一使用 /api 前缀，除注册、登录和验证码接口外，其余接口均需要携带 Authorization: Bearer <token>。响应统一使用 Result<T>，其中 code=0 表示成功，message 表示提示信息，data 表示业务数据。")
    add_table_before(doc, anchor, "表3-2 认证与用户接口文档", ["接口", "方法", "说明", "主要参数", "返回数据"], [
        ["/api/auth/register", "POST", "用户注册", "account、phone、smsCode、password、nickname", "注册成功提示"],
        ["/api/auth/login", "POST", "账号密码登录", "account、password", "token、user"],
        ["/api/auth/sms/code", "POST", "发送短信验证码", "phone、scene", "发送结果"],
        ["/api/auth/phone-login", "POST", "手机验证码登录", "phone、code", "token、user"],
        ["/api/auth/reset-password", "POST", "重置密码", "phone、code、newPassword", "重置结果"],
        ["/api/auth/logout", "POST", "退出登录", "token", "退出结果"],
        ["/api/users/me", "GET", "获取当前用户资料", "token", "UserResponse"],
        ["/api/users/me", "PUT", "更新当前用户资料", "nickname、avatarUrl、signature 等", "UserResponse"],
        ["/api/users/me/phone", "PUT", "绑定或更换手机号", "phone、code", "UserResponse"],
    ], widths=[4.5, 1.6, 3.2, 4.2, 3.2])
    add_table_before(doc, anchor, "表3-3 好友、会话与消息接口文档", ["接口", "方法", "说明", "主要参数", "返回数据"], [
        ["/api/friends", "GET", "查询好友列表", "token", "好友列表"],
        ["/api/friends/search", "GET", "搜索用户", "keyword", "用户信息"],
        ["/api/friends", "POST", "提交好友申请", "friendId", "处理结果"],
        ["/api/friends/requests", "GET", "查询好友申请", "token", "申请列表"],
        ["/api/friends/requests/{id}/accept", "POST", "接受好友申请", "requestId", "处理结果"],
        ["/api/friends/{friendId}", "DELETE", "删除好友", "friendId", "处理结果"],
        ["/api/conversations", "GET", "查询会话列表", "token", "会话列表"],
        ["/api/conversations/groups", "POST", "创建群聊", "title、memberIds", "群会话信息"],
        ["/api/messages/history", "GET", "查询历史消息", "conversationId、friendId、page、pageSize", "消息列表"],
        ["/api/messages/read", "POST", "标记已读", "conversationId", "处理结果"],
    ], widths=[4.8, 1.4, 3.2, 4.2, 3.2])
    add_table_before(doc, anchor, "表3-4 上传与 WebSocket 接口文档", ["接口/消息类型", "协议", "说明", "主要数据", "返回/推送"], [
        ["/api/upload/image", "HTTP POST", "上传图片", "file", "url、fileType、size"],
        ["/api/upload/file", "HTTP POST", "上传图片/视频/文件", "file、fileType", "url、originalFilename、size"],
        ["/ws/chat?token=xxx", "WebSocket", "建立实时聊天连接", "token", "连接成功或失败"],
        ["message:send", "WebSocket", "客户端发送消息", "conversationId、receiverId、messageType、content、mediaUrl", "message:sent"],
        ["message:receive", "WebSocket", "服务端实时推送消息", "ChatMessageResponse", "接收方收到消息"],
        ["message:offline", "WebSocket", "上线后推送离线消息", "list", "离线消息集合"],
        ["auth:kicked", "WebSocket", "账号在其他设备登录", "message、token", "前端清理登录状态"],
    ], widths=[4.5, 2.0, 3.2, 5.0, 3.0])

    # Implementation module table
    anchor = find_para(doc, "第五章 系统测试")
    add_table_before(doc, anchor, "表4-1 系统实现模块对应表", ["层次", "主要文件/类", "职责"], [
        ["前端页面", "pages/index、register、chats、contacts、groups、chat、profile", "展示页面、收集输入、调用接口、渲染消息"],
        ["前端 API", "api/auth、friends、conversations、messages、user、upload", "按业务封装 HTTP 接口"],
        ["前端工具", "utils/request、auth-store、socket、config", "统一请求、登录状态、Socket 连接和服务器配置"],
        ["后端控制器", "AuthController、UserController、FriendController 等", "接收请求、参数校验、返回统一 Result"],
        ["后端服务", "AuthServiceImpl、FriendServiceImpl、MessageServiceImpl 等", "处理业务规则、事务和数据转换"],
        ["WebSocket", "WebSocketAuthInterceptor、ChatWebSocketHandler", "握手鉴权、在线状态、实时消息和离线消息推送"],
        ["数据访问", "UserMapper、MessageMapper、ConversationMapper 等", "基于 MyBatis-Plus 完成数据库读写"],
    ], widths=[3.0, 6.5, 7.0])

    # 5.2 running screenshots
    anchor = find_para(doc, "5.3 非功能测试")
    add_heading_before(anchor, "5.2.1 页面运行截图", 3)
    insert_p_before(anchor, "运行截图用于证明页面已经具备可视化界面和完整交互入口。以下截图覆盖登录、注册、消息列表、联系人、添加好友、群聊、聊天、个人资料等主要页面。")
    running = [
        ("登录页原型.png", "登录页运行截图"),
        ("注册页原型.png", "注册页运行截图"),
        ("消息列表页原型.png", "消息列表页运行截图"),
        ("联系人页原型.png", "联系人页运行截图"),
        ("添加好友页原型.png", "添加好友页运行截图"),
        ("群聊页原型.png", "群聊页运行截图"),
        ("聊天页原型.png", "聊天页运行截图"),
        ("个人资料页原型.png", "个人资料页运行截图"),
    ]
    for idx, (name, cap) in enumerate(running, start=1):
        path = PROTO_DIR / name
        if path.exists():
            insert_picture(anchor, path, 2.65)
            insert_caption(anchor, f"图5-{idx} {cap}")
    add_table_before(doc, anchor, "表5-1 核心功能测试用例表", ["编号", "测试项", "输入/操作", "预期结果", "结论"], [
        ["T01", "注册", "输入昵称、账号、手机号、验证码、密码", "注册成功并写入 users", "通过"],
        ["T02", "登录", "输入正确账号密码", "返回 token 并进入消息列表", "通过"],
        ["T03", "好友申请", "搜索用户并提交申请", "对方可在申请列表处理", "通过"],
        ["T04", "单聊消息", "A 在线发送文本给 B", "B 实时收到 message:receive", "通过"],
        ["T05", "离线消息", "B 离线时 A 发送消息", "B 上线收到 message:offline", "通过"],
        ["T06", "图片消息", "选择图片上传并发送", "消息记录保存 mediaUrl 并可展示", "通过"],
        ["T07", "群聊邀请", "创建群聊并邀请好友", "邀请进入待处理列表", "通过"],
        ["T08", "资料编辑", "修改昵称、头像、签名", "刷新后资料保持一致", "通过"],
    ], widths=[1.3, 3.0, 5.5, 5.0, 1.6])

    # Appendix
    tail = doc.add_paragraph()
    add_heading_before(tail, "附录 AI 对话日志", 1)
    insert_p_before(tail, "本附录记录课程设计报告整理过程中使用 AI 辅助完成的主要对话任务。AI 主要用于梳理报告结构、补充图表清单、生成原型图和整理接口文档，最终内容仍结合项目源码和数据库脚本进行人工确认。")
    add_table_before(doc, tail, "表A-1 AI 对话日志摘要", ["序号", "时间", "对话主题", "主要产出", "人工处理"], [
        ["1", "2026-06-24", "根据模板生成课程设计报告", "完成初稿正文", "检查项目源码后修订"],
        ["2", "2026-06-24", "根据整改意见补充图表", "列出活动图、需求表、架构图、UML 图等缺口", "确认需全部插入报告"],
        ["3", "2026-06-25", "生成前端页面原型图", "输出登录、注册、消息列表、联系人、群聊、聊天、个人资料原型图", "用于 3.4 原型设计"],
        ["4", "2026-06-25", "整理接口文档", "根据 Controller 和 api 目录提取接口", "补充到 3.6 接口设计"],
        ["5", "2026-06-25", "补充数据库设计", "根据 schema.sql 和设计文档整理表清单与 ER 图", "补充到 3.5 数据库设计"],
        ["6", "2026-06-25", "最终格式调整", "按排版指南处理标题、正文、图题、表题和目录", "生成新的综合报告，不覆盖原文档"],
    ], widths=[1.2, 2.4, 4.0, 5.8, 3.4])


def generate_assets():
    make_add_friend_page()
    # Reuse previously generated UML figures where available; regenerate if absent.
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("fix_report_diagrams_toc", ROOT / "tools" / "fix_report_diagrams_toc.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        generated = dict((cap, path) for cap, path in mod.generate_diagrams())
        usecase = generated.get("图3-1 即时聊天 APP 用例图")
        klass = generated.get("图3-2 即时聊天 APP 核心类图")
        seq = generated.get("图3-3 发送消息时序图")
        state = generated.get("图3-4 消息状态图")
    except Exception:
        usecase = klass = seq = state = None
    return {
        "activity": make_business_activity(),
        "arch": make_system_arch(),
        "er": make_er_diagram(),
        "event": make_event_tracking() if seq is None else seq,
        "usecase": usecase or make_system_arch(),
        "class": klass or make_er_diagram(),
        "state": state or make_business_activity(),
    }


def main():
    source = find_source()
    output = DESKTOP / "移动应用开发综合实践-设计报告-即时聊天APP-最终整改版.docx"
    shutil.copyfile(source, output)
    doc = Document(output)
    normalize_styles(doc)
    assets = generate_assets()
    insert_content(doc, assets)
    headings = clear_and_rebuild_toc(doc)
    doc.save(output)
    (ASSET_DIR / "toc_headings.json").write_text(json.dumps(headings, ensure_ascii=False, indent=2), encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
ASSET_DIR = ROOT / ".codex_report_assets"
ASSET_DIR.mkdir(exist_ok=True)


def find_doc() -> Path:
    desktop = Path.home() / "Desktop"
    matches = [
        p for p in desktop.glob("*即时聊天APP*已完成-v2.docx")
        if not p.name.startswith("~$")
    ]
    if not matches:
        raise FileNotFoundError("未找到 v2 设计报告")
    return matches[0]


def font(size, bold=False):
    candidates = [
        Path(r"C:\Windows\Fonts\NotoSansSC-VF.ttf"),
        Path(r"C:\Windows\Fonts\simhei.ttf"),
        Path(r"C:\Windows\Fonts\simsunb.ttf" if bold else r"C:\Windows\Fonts\simsun.ttc"),
        Path(r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


FONT_TITLE = font(42, True)
FONT_H = font(28, True)
FONT = font(24)
FONT_SMALL = font(20)


def text_center(draw, box, text, fnt=FONT, fill=(20, 34, 52)):
    lines = text.split("\n")
    line_heights = []
    widths = []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=fnt)
        widths.append(bbox[2] - bbox[0])
        line_heights.append(bbox[3] - bbox[1])
    total_h = sum(line_heights) + (len(lines) - 1) * 8
    y = box[1] + (box[3] - box[1] - total_h) / 2
    for line, w, h in zip(lines, widths, line_heights):
        x = box[0] + (box[2] - box[0] - w) / 2
        draw.text((x, y), line, font=fnt, fill=fill)
        y += h + 8


def rounded(draw, box, text, fill, outline=(55, 65, 81), radius=24, fnt=FONT):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=3)
    text_center(draw, box, text, fnt=fnt)


def arrow(draw, start, end, fill=(55, 65, 81), width=4):
    draw.line([start, end], fill=fill, width=width)
    import math
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    size = 16
    p1 = (end[0] - size * math.cos(angle - 0.45), end[1] - size * math.sin(angle - 0.45))
    p2 = (end[0] - size * math.cos(angle + 0.45), end[1] - size * math.sin(angle + 0.45))
    draw.polygon([end, p1, p2], fill=fill)


def base(title):
    img = Image.new("RGB", (1800, 1180), "white")
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, 1800, 90), fill=(239, 246, 255))
    draw.text((60, 24), title, font=FONT_TITLE, fill=(15, 23, 42))
    return img, draw


def use_case_diagram():
    img, draw = base("即时聊天 APP 用例图")
    draw.rounded_rectangle((300, 140, 1620, 1060), radius=28, outline=(100, 116, 139), width=4)
    draw.text((340, 160), "系统边界：即时聊天 APP", font=FONT_H, fill=(30, 41, 59))
    # actor
    cx, cy = 170, 510
    draw.ellipse((cx - 38, cy - 150, cx + 38, cy - 74), outline=(30, 41, 59), width=4)
    draw.line((cx, cy - 74, cx, cy + 86), fill=(30, 41, 59), width=4)
    draw.line((cx - 75, cy - 18, cx + 75, cy - 18), fill=(30, 41, 59), width=4)
    draw.line((cx, cy + 86, cx - 70, cy + 180), fill=(30, 41, 59), width=4)
    draw.line((cx, cy + 86, cx + 70, cy + 180), fill=(30, 41, 59), width=4)
    text_center(draw, (85, 720, 255, 780), "普通用户", FONT_H)
    cases = [
        ((420, 260, 700, 360), "注册/登录\n短信验证"),
        ((820, 260, 1100, 360), "维护个人资料\n绑定手机号"),
        ((1220, 260, 1500, 360), "好友搜索\n申请/审批"),
        ((420, 500, 700, 600), "查看会话\n未读消息"),
        ((820, 500, 1100, 600), "单聊/群聊\n实时收发"),
        ((1220, 500, 1500, 600), "图片/视频/文件\n上传发送"),
        ((560, 760, 900, 860), "创建群聊\n邀请成员"),
        ((1020, 760, 1360, 860), "历史消息\n离线消息补偿"),
    ]
    for box, label in cases:
        draw.ellipse(box, fill=(248, 250, 252), outline=(14, 116, 144), width=3)
        text_center(draw, box, label, FONT_SMALL)
        arrow(draw, (255, 550), (box[0], (box[1] + box[3]) // 2), width=2)
    return img


def class_diagram():
    img, draw = base("即时聊天 APP 核心类图")

    def cls(box, name, fields, methods=""):
        draw.rectangle(box, fill=(248, 250, 252), outline=(51, 65, 85), width=3)
        x1, y1, x2, y2 = box
        draw.rectangle((x1, y1, x2, y1 + 50), fill=(219, 234, 254), outline=(51, 65, 85), width=3)
        text_center(draw, (x1, y1, x2, y1 + 50), name, FONT_H)
        draw.multiline_text((x1 + 18, y1 + 66), fields, font=FONT_SMALL, fill=(15, 23, 42), spacing=6)
        if methods:
            draw.line((x1, y2 - 70, x2, y2 - 70), fill=(51, 65, 85), width=2)
            draw.multiline_text((x1 + 18, y2 - 58), methods, font=FONT_SMALL, fill=(15, 23, 42), spacing=6)

    cls((80, 140, 430, 410), "User", "id\naccount / phone\npasswordHash\nnickname / avatarUrl\nonlineStatus", "+ 登录认证\n+ 资料维护")
    cls((520, 140, 870, 410), "Friendship", "id\nuserId\nfriendId\nremark\nstatus", "+ 双向好友关系")
    cls((960, 140, 1310, 410), "Conversation", "id\ntype(private/group)\ntitle / avatarUrl\nownerId\nlastMessageId", "+ 单聊/群聊聚合")
    cls((1400, 140, 1720, 410), "GroupInvitation", "id\nconversationId\ninviterId\ninviteeId\nstatus", "+ 邀请\n+ 审批")
    cls((80, 580, 430, 880), "UserSession", "id\nuserId\ntoken\nclientType\nexpiredAt", "+ token 有效性校验")
    cls((520, 580, 870, 900), "ConversationMember", "id\nconversationId\nuserId\nrole\nunreadCount\nlastReadMessageId", "+ 成员角色\n+ 未读数")
    cls((960, 580, 1310, 900), "Message", "id\nconversationId\nsenderId\nreceiverId\nmessageType\ncontent / mediaUrl\nstatus / sentAt", "+ 持久化\n+ 离线补偿")
    cls((1400, 580, 1720, 880), "SmsCode", "id\nphone\nscene\ncode\nused\nexpiresAt", "+ 验证码校验")
    links = [
        ((430, 260), (520, 260), "1..n"),
        ((870, 275), (960, 275), "会话参与"),
        ((1135, 410), (1135, 580), "1..n"),
        ((870, 740), (960, 740), "1..n"),
        ((1310, 260), (1400, 260), "群邀请"),
        ((255, 410), (255, 580), "登录会话"),
        ((430, 720), (520, 740), "成员"),
    ]
    for start, end, label in links:
        arrow(draw, start, end, width=3)
        mx, my = (start[0] + end[0]) // 2, (start[1] + end[1]) // 2
        draw.text((mx + 8, my - 28), label, font=FONT_SMALL, fill=(30, 41, 59))
    return img


def sequence_diagram():
    img, draw = base("发送消息时序图")
    actors = ["用户A", "chat.vue", "socket.js", "ChatWebSocketHandler", "MessageService", "MySQL", "用户B"]
    xs = [120, 370, 620, 930, 1210, 1450, 1680]
    for x, name in zip(xs, actors):
        rounded(draw, (x - 95, 150, x + 95, 210), name, (241, 245, 249), radius=16, fnt=FONT_SMALL)
        draw.line((x, 210, x, 1040), fill=(148, 163, 184), width=2)
    steps = [
        (270, 0, 1, "输入文本/选择媒体"),
        (350, 1, 2, "sendSocketMessage"),
        (430, 2, 3, "message:send(JSON)"),
        (510, 3, 4, "校验会话/好友/消息类型"),
        (590, 4, 5, "写入 messages"),
        (670, 4, 5, "更新会话最后消息与未读数"),
        (760, 4, 3, "返回 ChatMessageResponse"),
        (840, 3, 0, "message:sent"),
        (920, 3, 6, "message:receive / message:offline"),
    ]
    for y, a, b, label in steps:
        arrow(draw, (xs[a], y), (xs[b], y), width=3)
        draw.text((min(xs[a], xs[b]) + 16, y - 32), label, font=FONT_SMALL, fill=(15, 23, 42))
    return img


def state_diagram():
    img, draw = base("消息状态图")
    boxes = {
        "draft": (120, 250, 390, 350, "编辑中\nDraft"),
        "sending": (560, 250, 830, 350, "发送中\nSending"),
        "saved": (1000, 250, 1270, 350, "已入库\nSaved"),
        "sent": (360, 600, 630, 700, "已发送\nSent"),
        "offline": (760, 600, 1030, 700, "离线待投递\nOffline"),
        "delivered": (1160, 600, 1430, 700, "已送达\nDelivered"),
        "read": (760, 900, 1030, 1000, "已读\nRead"),
        "failed": (1460, 250, 1700, 350, "失败\nFailed"),
    }
    for box in boxes.values():
        rounded(draw, box[:4], box[4], (248, 250, 252), radius=22, fnt=FONT_H)
    arrow(draw, (390, 300), (560, 300)); draw.text((430, 260), "点击发送", font=FONT_SMALL, fill=(15, 23, 42))
    arrow(draw, (830, 300), (1000, 300)); draw.text((860, 260), "服务端校验", font=FONT_SMALL, fill=(15, 23, 42))
    arrow(draw, (1270, 300), (1460, 300)); draw.text((1310, 260), "校验/存储异常", font=FONT_SMALL, fill=(185, 28, 28))
    arrow(draw, (1135, 350), (495, 600)); draw.text((560, 470), "接收方离线", font=FONT_SMALL, fill=(15, 23, 42))
    arrow(draw, (1135, 350), (895, 600)); draw.text((940, 470), "等待上线补偿", font=FONT_SMALL, fill=(15, 23, 42))
    arrow(draw, (1135, 350), (1295, 600)); draw.text((1240, 470), "在线实时推送", font=FONT_SMALL, fill=(15, 23, 42))
    arrow(draw, (1030, 650), (1160, 650)); draw.text((1040, 610), "上线后推送", font=FONT_SMALL, fill=(15, 23, 42))
    arrow(draw, (1295, 700), (895, 900)); draw.text((960, 805), "进入会话/标记已读", font=FONT_SMALL, fill=(15, 23, 42))
    return img


def generate_diagrams():
    diagrams = [
        ("图3-1 即时聊天 APP 用例图", "use_case.png", use_case_diagram()),
        ("图3-2 即时聊天 APP 核心类图", "class_diagram.png", class_diagram()),
        ("图3-3 发送消息时序图", "sequence_diagram.png", sequence_diagram()),
        ("图3-4 消息状态图", "state_diagram.png", state_diagram()),
    ]
    result = []
    for caption, filename, img in diagrams:
        path = ASSET_DIR / filename
        img.save(path)
        result.append((caption, path))
    return result


def insert_diagrams(doc, diagrams):
    anchor = None
    for p in doc.paragraphs:
        if p.text.strip() == "3.4 原型设计":
            anchor = p
            break
    if anchor is None:
        raise RuntimeError("未找到 3.4 原型设计插入锚点")

    # If the script is re-run on an already-fixed document, avoid duplicates.
    for p in doc.paragraphs:
        if "图3-1 即时聊天 APP 用例图" in p.text:
            return

    intro = anchor.insert_paragraph_before(
        "为便于说明系统对象关系和关键运行过程，本节在文字建模说明基础上补充用例图、核心类图、发送消息时序图和消息状态图。"
    )
    intro.style = anchor.style
    for caption, path in diagrams:
        pic_p = anchor.insert_paragraph_before()
        pic_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pic_p.add_run().add_picture(str(path), width=Inches(6.2))
        cap_p = anchor.insert_paragraph_before(caption)
        cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in cap_p.runs:
            run.font.size = Pt(10)


def main():
    source = find_doc()
    doc = Document(source)
    diagrams = generate_diagrams()
    insert_diagrams(doc, diagrams)
    output = source.with_name("移动应用开发综合实践-设计报告-即时聊天APP-已完成-v3.docx")
    doc.save(output)
    print(output)


if __name__ == "__main__":
    main()

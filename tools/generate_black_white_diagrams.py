from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
ASSET_DIR = ROOT / "docs" / "report-assets"
ASSET_DIR.mkdir(parents=True, exist_ok=True)

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)


def font(size, bold=False):
    candidates = [
        Path(r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\simhei.ttf"),
        Path(r"C:\Windows\Fonts\simsun.ttc"),
        Path(r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


F36 = font(36, True)
F30 = font(30, True)
F26 = font(26, True)
F24 = font(24)
F22 = font(22)
F20 = font(20)
F18 = font(18)


def canvas(w=2200, h=1500):
    img = Image.new("RGB", (w, h), WHITE)
    return img, ImageDraw.Draw(img)


def text_size(draw, text, fnt):
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0], box[3] - box[1]


def wrap_text(draw, text, fnt, max_width):
    lines = []
    for raw in str(text).split("\n"):
        line = ""
        for ch in raw:
            test = line + ch
            if line and text_size(draw, test, fnt)[0] > max_width:
                lines.append(line)
                line = ch
            else:
                line = test
        lines.append(line)
    return lines


def draw_center(draw, box, text, fnt=F24, spacing=8):
    lines = wrap_text(draw, text, fnt, max(20, box[2] - box[0] - 24))
    heights = [text_size(draw, line, fnt)[1] for line in lines]
    y = box[1] + ((box[3] - box[1]) - sum(heights) - spacing * (len(lines) - 1)) / 2
    for line, h in zip(lines, heights):
        w, _ = text_size(draw, line, fnt)
        x = box[0] + ((box[2] - box[0]) - w) / 2
        draw.text((x, y), line, font=fnt, fill=BLACK)
        y += h + spacing


def rect(draw, box, text="", fnt=F22, width=3):
    draw.rectangle(box, outline=BLACK, fill=WHITE, width=width)
    if text:
        draw_center(draw, box, text, fnt)


def rounded(draw, box, text="", fnt=F22, radius=18, width=3):
    draw.rounded_rectangle(box, radius=radius, outline=BLACK, fill=WHITE, width=width)
    if text:
        draw_center(draw, box, text, fnt)


def ellipse(draw, box, text="", fnt=F22, width=3):
    draw.ellipse(box, outline=BLACK, fill=WHITE, width=width)
    if text:
        draw_center(draw, box, text, fnt)


def line(draw, p1, p2, width=3):
    draw.line([p1, p2], fill=BLACK, width=width)


def arrow(draw, p1, p2, width=3):
    draw.line([p1, p2], fill=BLACK, width=width)
    angle = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    size = 18
    p3 = (p2[0] - size * math.cos(angle - 0.48), p2[1] - size * math.sin(angle - 0.48))
    p4 = (p2[0] - size * math.cos(angle + 0.48), p2[1] - size * math.sin(angle + 0.48))
    draw.polygon([p2, p3, p4], fill=BLACK)


def dashed_arrow(draw, p1, p2, width=3, dash=18, gap=12):
    x1, y1 = p1
    x2, y2 = p2
    dist = math.hypot(x2 - x1, y2 - y1)
    if dist == 0:
        return
    dx = (x2 - x1) / dist
    dy = (y2 - y1) / dist
    pos = 0
    while pos < dist - dash:
        start = (x1 + dx * pos, y1 + dy * pos)
        end = (x1 + dx * min(pos + dash, dist), y1 + dy * min(pos + dash, dist))
        draw.line([start, end], fill=BLACK, width=width)
        pos += dash + gap
    angle = math.atan2(y2 - y1, x2 - x1)
    size = 18
    p3 = (x2 - size * math.cos(angle - 0.48), y2 - size * math.sin(angle - 0.48))
    p4 = (x2 - size * math.cos(angle + 0.48), y2 - size * math.sin(angle + 0.48))
    draw.polygon([(x2, y2), p3, p4], fill=BLACK)


def label(draw, xy, text, fnt=F20, anchor=None):
    draw.text(xy, text, font=fnt, fill=BLACK, anchor=anchor)


def association(draw, p1, p2, text="", offset=(0, 0), width=3):
    line(draw, p1, p2, width)
    if text:
        mx = (p1[0] + p2[0]) / 2 + offset[0]
        my = (p1[1] + p2[1]) / 2 + offset[1]
        label(draw, (mx, my), text, F18)


def actor(draw, cx, cy, name):
    draw.ellipse((cx - 42, cy - 170, cx + 42, cy - 86), outline=BLACK, width=4)
    line(draw, (cx, cy - 86), (cx, cy + 90), 4)
    line(draw, (cx - 90, cy - 18), (cx + 90, cy - 18), 4)
    line(draw, (cx, cy + 90), (cx - 82, cy + 205), 4)
    line(draw, (cx, cy + 90), (cx + 82, cy + 205), 4)
    draw_center(draw, (cx - 110, cy + 230, cx + 110, cy + 285), name, F26)


def use_case_diagram():
    img, d = canvas()
    actor(d, 210, 650, "用户")
    boundary = (380, 90, 2100, 1400)
    rounded(d, boundary, "", radius=30, width=4)
    label(d, (430, 130), "即时聊天APP", F30)
    main_cases = [
        ((510, 270, 810, 380), "账号认证"),
        ((510, 555, 810, 665), "个人资料"),
        ((510, 840, 810, 950), "好友管理"),
        ((510, 1125, 810, 1235), "会话与消息"),
    ]
    sub_cases = [
        ((970, 170, 1270, 280), "注册账号"),
        ((1340, 170, 1640, 280), "密码登录"),
        ((1710, 170, 2010, 280), "验证码登录"),
        ((1340, 350, 1640, 460), "找回密码"),
        ((970, 545, 1270, 655), "编辑资料"),
        ((1340, 545, 1640, 655), "绑定手机号"),
        ((1710, 545, 2010, 655), "退出登录"),
        ((970, 810, 1270, 920), "搜索用户"),
        ((1340, 810, 1640, 920), "提交好友申请"),
        ((1710, 810, 2010, 920), "处理好友申请"),
        ((970, 1080, 1270, 1190), "查看会话"),
        ((1340, 1080, 1640, 1190), "发送文本消息"),
        ((1710, 1080, 2010, 1190), "发送媒体消息"),
        ((970, 1260, 1270, 1370), "创建群聊"),
        ((1340, 1260, 1640, 1370), "邀请群成员"),
        ((1710, 1260, 2010, 1370), "历史/离线消息"),
    ]
    for box, text in main_cases + sub_cases:
        ellipse(d, box, text, F22)
    for box, _ in main_cases:
        line(d, (320, 650), (box[0], (box[1] + box[3]) // 2), 2)
    return img


def class_box(draw, box, name, fields, methods=None):
    x1, y1, x2, y2 = box
    rect(draw, box, width=3)
    h1 = y1 + 55
    h2 = y1 + 55 + max(86, len(fields) * 28 + 22)
    line(draw, (x1, h1), (x2, h1), 3)
    line(draw, (x1, h2), (x2, h2), 2)
    draw_center(draw, (x1, y1, x2, h1), name, F24)
    yy = h1 + 18
    for field in fields:
        label(draw, (x1 + 18, yy), field, F18)
        yy += 28
    if methods:
        yy = h2 + 18
        for method in methods:
            label(draw, (x1 + 18, yy), method, F18)
            yy += 28


def class_diagram():
    img, d = canvas(2300, 1500)
    classes = {
        "User": (80, 90, 420, 365),
        "UserSession": (80, 560, 420, 805),
        "SmsCode": (80, 1030, 420, 1275),
        "Friendship": (565, 90, 905, 365),
        "FriendRequest": (565, 560, 905, 835),
        "Conversation": (1050, 90, 1390, 395),
        "ConversationMember": (1050, 560, 1390, 895),
        "GroupInvitation": (1050, 1030, 1390, 1305),
        "Message": (1535, 90, 1875, 455),
        "MessageReceipt": (1535, 620, 1875, 865),
    }
    class_box(d, classes["User"], "User", [
        "- id: Long", "- account: String", "- phone: String",
        "- passwordHash: String", "- nickname: String",
        "- onlineStatus: String",
    ])
    class_box(d, classes["UserSession"], "UserSession", [
        "- id: Long", "- userId: Long", "- token: String",
        "- clientType: String", "- expiredAt: LocalDateTime",
    ])
    class_box(d, classes["SmsCode"], "SmsCode", [
        "- id: Long", "- phone: String", "- scene: String",
        "- code: String", "- used: Boolean",
    ])
    class_box(d, classes["Friendship"], "Friendship", [
        "- id: Long", "- userId: Long", "- friendId: Long",
        "- remark: String", "- status: String",
    ])
    class_box(d, classes["FriendRequest"], "FriendRequest", [
        "- id: Long", "- requesterId: Long", "- receiverId: Long",
        "- message: String", "- status: String", "- handledAt: LocalDateTime",
    ])
    class_box(d, classes["Conversation"], "Conversation", [
        "- id: Long", "- type: String", "- title: String",
        "- ownerId: Long", "- lastMessageId: Long", "- lastMessageAt: LocalDateTime",
    ])
    class_box(d, classes["ConversationMember"], "ConversationMember", [
        "- id: Long", "- conversationId: Long", "- userId: Long",
        "- role: String", "- unreadCount: Integer",
        "- lastReadMessageId: Long", "- joinedAt: LocalDateTime",
    ])
    class_box(d, classes["GroupInvitation"], "GroupInvitation", [
        "- id: Long", "- conversationId: Long", "- inviterId: Long",
        "- inviteeId: Long", "- status: String", "- ownerApproval: Boolean",
    ])
    class_box(d, classes["Message"], "Message", [
        "- id: Long", "- conversationId: Long", "- senderId: Long",
        "- receiverId: Long", "- messageType: String", "- content: String",
        "- mediaUrl: String", "- status: String", "- sentAt: LocalDateTime",
    ])
    class_box(d, classes["MessageReceipt"], "MessageReceipt", [
        "- id: Long", "- messageId: Long", "- userId: Long",
        "- deliveredAt: LocalDateTime", "- readAt: LocalDateTime",
    ])
    associations = [
        ((250, 365), (250, 560), ""),
        ((420, 225), (565, 225), ""),
        ((420, 695), (565, 695), ""),
        ((1390, 245), (1535, 245), ""),
        ((1220, 395), (1220, 560), ""),
        ((1220, 895), (1220, 1030), ""),
        ((1705, 455), (1705, 620), ""),
        ((905, 695), (1050, 720), ""),
        ((1390, 720), (1535, 720), ""),
        ((1390, 1165), (1535, 350), ""),
    ]
    for p1, p2, text in associations:
        association(d, p1, p2, text, (8, -24), 2)
    return img


def sequence_diagram():
    img, d = canvas(2400, 1550)
    roles = [
        ("用户A", 120),
        ("chat.vue", 410),
        ("socket.js", 700),
        ("握手拦截器", 1040),
        ("WebSocketHandler", 1390),
        ("MessageService", 1690),
        ("MySQL", 1970),
        ("用户B", 2260),
    ]
    for name, x in roles:
        rounded(d, (x - 120, 70, x + 120, 130), name, F18, radius=10, width=3)
        draw_lifeline(d, x, 130, 1460)
    xs = {name: x for name, x in roles}
    steps = [
        (220, "用户A", "chat.vue", "输入内容并点击发送"),
        (310, "chat.vue", "socket.js", "sendSocketMessage(payload)"),
        (400, "socket.js", "握手拦截器", "握手 token 校验"),
        (490, "socket.js", "WebSocketHandler", "message:send"),
        (580, "WebSocketHandler", "MessageService", "sendMessage(request)"),
        (670, "MessageService", "MySQL", "校验好友/会话成员"),
        (760, "MessageService", "MySQL", "insert messages"),
        (850, "MessageService", "MySQL", "update conversations"),
        (940, "MessageService", "WebSocketHandler", "ChatMessageResponse"),
        (1030, "WebSocketHandler", "socket.js", "message:sent"),
        (1120, "socket.js", "chat.vue", "追加本地消息"),
        (1210, "WebSocketHandler", "用户B", "message:receive"),
        (1300, "WebSocketHandler", "MySQL", "离线: status=sent,is_offline=1"),
        (1390, "WebSocketHandler", "用户B", "上线后 message:offline"),
    ]
    for y, a, b, text in steps:
        p1 = (xs[a], y)
        p2 = (xs[b], y)
        if b in ("socket.js", "chat.vue") and xs[a] > xs[b]:
            dashed_arrow(d, p1, p2, 2)
        else:
            arrow(d, p1, p2, 2)
        label_x = min(xs[a], xs[b]) + 14
        label(d, (label_x, y - 34), text, F18)
    return img


def draw_lifeline(draw, x, y1, y2):
    dash = 18
    gap = 14
    y = y1
    while y < y2:
        draw.line([(x, y), (x, min(y + dash, y2))], fill=BLACK, width=2)
        y += dash + gap


def state_diagram():
    img, d = canvas(2200, 1450)
    states = {
        "draft": (90, 150, 390, 260, "编辑中\nDraft"),
        "validating": (590, 150, 890, 260, "校验中\nValidating"),
        "sending": (1090, 150, 1390, 260, "发送中\nSending"),
        "saved": (1590, 150, 1890, 260, "已入库\nSaved"),
        "sent": (320, 560, 620, 670, "已发送\nSent"),
        "offline": (820, 560, 1120, 670, "离线待投递\nOffline"),
        "delivered": (1320, 560, 1620, 670, "已送达\nDelivered"),
        "read": (820, 980, 1120, 1090, "已读\nRead"),
        "failed": (1750, 560, 2050, 670, "发送失败\nFailed"),
        "recalled": (1320, 980, 1620, 1090, "已撤回\nRecalled"),
    }
    for box in states.values():
        rounded(d, box[:4], box[4], F24, radius=20, width=3)
    arrow(d, (390, 205), (590, 205), 3)
    label(d, (430, 166), "点击发送", F20)
    arrow(d, (890, 205), (1090, 205), 3)
    label(d, (925, 166), "参数合法", F20)
    arrow(d, (1390, 205), (1590, 205), 3)
    label(d, (1430, 166), "服务端保存", F20)
    arrow(d, (1740, 260), (470, 560), 3)
    label(d, (900, 390), "接收方离线", F20)
    arrow(d, (1740, 260), (970, 560), 3)
    label(d, (1240, 390), "等待上线", F20)
    arrow(d, (1740, 260), (1470, 560), 3)
    label(d, (1530, 390), "在线推送", F20)
    arrow(d, (1120, 615), (1320, 615), 3)
    label(d, (1150, 576), "补偿投递", F20)
    arrow(d, (1470, 670), (970, 980), 3)
    label(d, (1110, 815), "进入会话", F20)
    arrow(d, (1090, 260), (1900, 560), 3)
    label(d, (1570, 395), "校验/网络/存储异常", F20)
    arrow(d, (1470, 670), (1470, 980), 3)
    label(d, (1490, 805), "撤回", F20)
    arrow(d, (970, 1090), (1470, 1090), 3)
    label(d, (1150, 1114), "发送方撤回", F20)
    return img


def event_tracking_diagram():
    img, d = canvas(2400, 1700)
    lanes = [
        ("用户操作", 60, 360),
        ("前端事件", 360, 780),
        ("WebSocket事件", 780, 1200),
        ("服务端业务事件", 1200, 1680),
        ("数据事件", 1680, 2020),
        ("接收端事件", 2020, 2340),
    ]
    for name, x1, x2 in lanes:
        rect(d, (x1, 70, x2, 160), name, F22, 3)
        rect(d, (x1, 160, x2, 1620), "", F22, 2)
    events = [
        ("E01\n选择会话", (105, 245, 315, 335)),
        ("E02\n输入消息", (105, 440, 315, 530)),
        ("E03\n点击发送", (105, 635, 315, 725)),
        ("E04\n组装 payload", (455, 635, 685, 725)),
        ("E05\n进入发送队列", (455, 830, 685, 920)),
        ("E06\nmessage:send", (875, 830, 1105, 920)),
        ("E07\ntoken 鉴权", (1280, 830, 1540, 920)),
        ("E08\n会话权限校验", (1280, 1025, 1540, 1115)),
        ("E09\n写入 messages", (1715, 1025, 1985, 1115)),
        ("E10\n更新会话摘要", (1715, 1220, 1985, 1310)),
        ("E11\nmessage:sent", (875, 1220, 1105, 1310)),
        ("E12\nmessage:receive", (2060, 1220, 2300, 1310)),
        ("E13\nmessage:offline", (2060, 1435, 2300, 1525)),
    ]
    for text, box in events:
        rounded(d, box, text, F20, radius=12, width=3)
    flow = [
        ((315, 290), (455, 680)),
        ((315, 485), (455, 680)),
        ((315, 680), (455, 680)),
        ((570, 725), (570, 830)),
        ((685, 875), (875, 875)),
        ((1105, 875), (1280, 875)),
        ((1410, 920), (1410, 1025)),
        ((1540, 1070), (1715, 1070)),
        ((1850, 1115), (1850, 1220)),
        ((1715, 1265), (1105, 1265)),
        ((1985, 1265), (2060, 1265)),
        ((1985, 1070), (2060, 1480)),
    ]
    for p1, p2 in flow:
        arrow(d, p1, p2, 3)
    return img


def save(img, name):
    path = ASSET_DIR / name
    img.convert("1", dither=Image.Dither.NONE).convert("RGB").save(path)
    return path


def main():
    outputs = [
        save(use_case_diagram(), "用例图.png"),
        save(class_diagram(), "核心类图.png"),
        save(sequence_diagram(), "发送消息时序图.png"),
        save(state_diagram(), "消息状态图.png"),
        save(event_tracking_diagram(), "核心业务事件跟踪图.png"),
    ]
    for path in outputs:
        print(path)


if __name__ == "__main__":
    main()

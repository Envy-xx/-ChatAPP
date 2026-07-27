from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "report-assets" / "数据库ER图.png"

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)


def font(size, bold=False):
    for path in [
        Path(r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\simhei.ttf"),
        Path(r"C:\Windows\Fonts\simsun.ttc"),
        Path(r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"),
    ]:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


F_TITLE = font(28, True)
F_BODY = font(20)
F_REL = font(18)


def arrow(draw, points, width=3):
    for i in range(len(points) - 1):
        draw.line([points[i], points[i + 1]], fill=BLACK, width=width)
    p1 = points[-2]
    p2 = points[-1]
    angle = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    size = 16
    a = (p2[0] - size * math.cos(angle - 0.5), p2[1] - size * math.sin(angle - 0.5))
    b = (p2[0] - size * math.cos(angle + 0.5), p2[1] - size * math.sin(angle + 0.5))
    draw.polygon([p2, a, b], fill=BLACK)


def label(draw, text, xy, anchor=None):
    draw.text(xy, text, font=F_REL, fill=BLACK, anchor=anchor)


def table(draw, box, name, cn, fields):
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(box, radius=18, outline=BLACK, fill=WHITE, width=3)
    header_h = 74
    draw.line((x1, y1 + header_h, x2, y1 + header_h), fill=BLACK, width=3)
    draw.text(((x1 + x2) / 2, y1 + 18), name, font=F_TITLE, fill=BLACK, anchor="ma")
    draw.text(((x1 + x2) / 2, y1 + 48), cn, font=F_BODY, fill=BLACK, anchor="ma")
    y = y1 + header_h + 16
    for item in fields:
        draw.text((x1 + 20, y), item, font=F_BODY, fill=BLACK)
        y += 30


def right(box, y_offset=0):
    return box[2], (box[1] + box[3]) // 2 + y_offset


def left(box, y_offset=0):
    return box[0], (box[1] + box[3]) // 2 + y_offset


def top(box, x_offset=0):
    return (box[0] + box[2]) // 2 + x_offset, box[1]


def bottom(box, x_offset=0):
    return (box[0] + box[2]) // 2 + x_offset, box[3]


def main():
    img = Image.new("RGB", (2600, 1750), WHITE)
    draw = ImageDraw.Draw(img)

    boxes = {
        "users": (90, 690, 430, 930),
        "user_sessions": (590, 80, 970, 290),
        "sms_codes": (590, 390, 970, 600),
        "friendships": (590, 700, 970, 910),
        "friend_requests": (590, 1010, 970, 1250),
        "conversations": (1130, 420, 1510, 660),
        "conversation_members": (1130, 820, 1510, 1090),
        "group_invitations": (1130, 1250, 1510, 1490),
        "messages": (1690, 570, 2070, 870),
        "message_receipts": (1690, 1060, 2070, 1270),
    }

    table(draw, boxes["users"], "users", "用户", [
        "PK id",
        "account",
        "phone",
        "password_hash",
        "nickname",
    ])
    table(draw, boxes["user_sessions"], "user_sessions", "登录会话", [
        "PK id",
        "FK user_id",
        "token",
        "client_type",
    ])
    table(draw, boxes["sms_codes"], "sms_codes", "短信验证码", [
        "PK id",
        "phone",
        "scene",
        "code",
    ])
    table(draw, boxes["friendships"], "friendships", "好友关系", [
        "PK id",
        "FK user_id",
        "FK friend_id",
        "status",
    ])
    table(draw, boxes["friend_requests"], "friend_requests", "好友申请", [
        "PK id",
        "FK requester_id",
        "FK receiver_id",
        "status",
        "handled_at",
    ])
    table(draw, boxes["conversations"], "conversations", "会话", [
        "PK id",
        "type",
        "title",
        "FK owner_id",
        "last_message_id",
    ])
    table(draw, boxes["conversation_members"], "conversation_members", "会话成员", [
        "PK id",
        "FK conversation_id",
        "FK user_id",
        "role",
        "unread_count",
        "last_read_message_id",
    ])
    table(draw, boxes["group_invitations"], "group_invitations", "群邀请", [
        "PK id",
        "FK conversation_id",
        "FK inviter_id",
        "FK invitee_id",
        "status",
    ])
    table(draw, boxes["messages"], "messages", "消息", [
        "PK id",
        "FK conversation_id",
        "FK sender_id",
        "FK receiver_id",
        "message_type",
        "status",
        "sent_at",
    ])
    table(draw, boxes["message_receipts"], "message_receipts", "消息回执", [
        "PK id",
        "FK message_id",
        "FK user_id",
        "delivered_at",
    ])

    # Parent table -> dependent table. Arrowheads point at the table carrying the FK.
    routes = [
        ("users", "user_sessions", [right(boxes["users"], -82), (510, 280), (510, 185), left(boxes["user_sessions"])]),
        ("users", "sms_codes", [right(boxes["users"], -28), (520, 520), left(boxes["sms_codes"])]),
        ("users", "friendships", [right(boxes["users"], 26), left(boxes["friendships"], 0)]),
        ("users", "friend_requests", [right(boxes["users"], 82), (520, 1130), left(boxes["friend_requests"])]),
        ("users", "conversations", [top(boxes["users"], 30), (260, 340), (1320, 340), top(boxes["conversations"])]),
        ("users", "conversation_members", [right(boxes["users"], 105), (520, 960), (1045, 960), left(boxes["conversation_members"], -35)]),
        ("users", "group_invitations", [bottom(boxes["users"], 40), (260, 1580), (1320, 1580), bottom(boxes["group_invitations"])]),
        ("users", "messages", [top(boxes["users"], -40), (230, 35), (1880, 35), top(boxes["messages"])]),
        ("users", "message_receipts", [bottom(boxes["users"], -40), (230, 1640), (1880, 1640), bottom(boxes["message_receipts"])]),
        ("conversations", "conversation_members", [bottom(boxes["conversations"]), top(boxes["conversation_members"])]),
        ("conversations", "group_invitations", [bottom(boxes["conversations"], 85), (1600, 750), (1600, 1370), right(boxes["group_invitations"])]),
        ("conversations", "messages", [right(boxes["conversations"], -20), left(boxes["messages"], -50)]),
        ("messages", "message_receipts", [bottom(boxes["messages"]), top(boxes["message_receipts"])]),
    ]

    for _, _, pts in routes:
        arrow(draw, pts)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.convert("1", dither=Image.Dither.NONE).convert("RGB").save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()

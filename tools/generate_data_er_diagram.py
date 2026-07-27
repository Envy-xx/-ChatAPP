from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "report-assets" / "数据E-R图.png"

WIDTH = 3000
HEIGHT = 1920
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        Path(r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\simhei.ttf"),
        Path(r"C:\Windows\Fonts\simsun.ttc"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default()


TITLE_FONT = load_font(48, True)
TABLE_FONT = load_font(29, True)
CN_FONT = load_font(21)
FIELD_FONT = load_font(21)
KEY_FONT = load_font(21, True)
REL_FONT = load_font(20)
CARD_FONT = load_font(21, True)
LEGEND_FONT = load_font(20)


TABLES = {
    "users": {
        "box": (180, 170, 740, 530),
        "cn": "用户",
        "fields": [
            "PK  id",
            "UK  account",
            "UK  phone",
            "password_hash",
            "nickname",
            "avatar_url",
            "online_status",
        ],
    },
    "conversations": {
        "box": (1220, 170, 1780, 530),
        "cn": "会话",
        "fields": [
            "PK  id",
            "type",
            "title",
            "avatar_url",
            "FK  owner_id",
            "FK  last_message_id",
        ],
    },
    "messages": {
        "box": (2260, 150, 2860, 570),
        "cn": "消息",
        "fields": [
            "PK  id",
            "FK  conversation_id",
            "FK  sender_id",
            "FK  receiver_id",
            "message_type",
            "content / media_url",
            "status",
            "sent_at",
        ],
    },
    "user_sessions": {
        "box": (40, 760, 500, 1050),
        "cn": "登录会话",
        "fields": [
            "PK  id",
            "FK  user_id",
            "UK  token",
            "client_type",
            "expired_at",
        ],
    },
    "sms_codes": {
        "box": (550, 760, 1010, 1050),
        "cn": "短信验证码",
        "fields": [
            "PK  id",
            "phone",
            "scene",
            "code",
            "expired_at / used",
        ],
    },
    "friendships": {
        "box": (40, 1230, 500, 1570),
        "cn": "好友关系",
        "fields": [
            "PK  id",
            "FK  user_id",
            "FK  friend_id",
            "remark",
            "status",
            "created_at",
        ],
    },
    "friend_requests": {
        "box": (550, 1230, 1010, 1570),
        "cn": "好友申请",
        "fields": [
            "PK  id",
            "FK  requester_id",
            "FK  receiver_id",
            "message",
            "status",
            "handled_at",
        ],
    },
    "conversation_members": {
        "box": (1120, 760, 1660, 1130),
        "cn": "会话成员",
        "fields": [
            "PK  id",
            "FK  conversation_id",
            "FK  user_id",
            "role",
            "group_remark",
            "unread_count",
            "last_read_message_id",
        ],
    },
    "group_invitations": {
        "box": (1120, 1260, 1660, 1620),
        "cn": "群聊邀请",
        "fields": [
            "PK  id",
            "FK  conversation_id",
            "FK  inviter_id",
            "FK  invitee_id",
            "status",
            "owner_approval",
        ],
    },
    "message_receipts": {
        "box": (2200, 870, 2860, 1230),
        "cn": "消息回执",
        "fields": [
            "PK  id",
            "FK  message_id",
            "FK  user_id",
            "delivered_at",
            "read_at",
        ],
    },
}


def centered_text(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
) -> None:
    bounds = draw.textbbox((0, 0), text, font=font)
    text_width = bounds[2] - bounds[0]
    text_height = bounds[3] - bounds[1]
    x = box[0] + (box[2] - box[0] - text_width) / 2
    y = box[1] + (box[3] - box[1] - text_height) / 2 - bounds[1]
    draw.text((x, y), text, fill=BLACK, font=font)


def draw_table(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    name: str,
    cn_name: str,
    fields: list[str],
) -> None:
    x1, y1, x2, y2 = box
    header_height = 84
    draw.rectangle(box, fill=WHITE, outline=BLACK, width=3)
    draw.line((x1, y1 + header_height, x2, y1 + header_height), fill=BLACK, width=3)
    centered_text(draw, (x1, y1 + 5, x2, y1 + 49), name, TABLE_FONT)
    centered_text(draw, (x1, y1 + 45, x2, y1 + 78), cn_name, CN_FONT)

    field_top = y1 + header_height + 13
    row_height = (y2 - field_top - 10) / max(1, len(fields))
    for index, field in enumerate(fields):
        font = KEY_FONT if field.startswith(("PK", "FK", "UK")) else FIELD_FONT
        draw.text(
            (x1 + 20, field_top + index * row_height),
            field,
            fill=BLACK,
            font=font,
        )


def dashed_segment(
    draw: ImageDraw.ImageDraw,
    start: tuple[float, float],
    end: tuple[float, float],
    width: int = 3,
    dash: int = 16,
    gap: int = 10,
) -> None:
    x1, y1 = start
    x2, y2 = end
    distance = math.hypot(x2 - x1, y2 - y1)
    if distance == 0:
        return
    dx = (x2 - x1) / distance
    dy = (y2 - y1) / distance
    position = 0.0
    while position < distance:
        segment_end = min(position + dash, distance)
        draw.line(
            [
                (x1 + dx * position, y1 + dy * position),
                (x1 + dx * segment_end, y1 + dy * segment_end),
            ],
            fill=BLACK,
            width=width,
        )
        position += dash + gap


def draw_path(
    draw: ImageDraw.ImageDraw,
    points: list[tuple[int, int]],
    dashed: bool = False,
    width: int = 3,
) -> None:
    for index in range(len(points) - 1):
        if dashed:
            dashed_segment(draw, points[index], points[index + 1], width=width)
        else:
            draw.line([points[index], points[index + 1]], fill=BLACK, width=width)


def text_tag(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    anchor: str = "mm",
    padding: int = 5,
) -> None:
    bounds = draw.textbbox(xy, text, font=font, anchor=anchor)
    background = (
        bounds[0] - padding,
        bounds[1] - padding,
        bounds[2] + padding,
        bounds[3] + padding,
    )
    draw.rectangle(background, fill=WHITE)
    draw.text(xy, text, fill=BLACK, font=font, anchor=anchor)


def point_along(
    start: tuple[int, int],
    end: tuple[int, int],
    distance: float,
) -> tuple[float, float]:
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = math.hypot(dx, dy)
    if length == 0:
        return start
    safe_distance = min(distance, length / 2)
    return (
        start[0] + dx / length * safe_distance,
        start[1] + dy / length * safe_distance,
    )


def relation(
    draw: ImageDraw.ImageDraw,
    points: list[tuple[int, int]],
    label: str,
    label_xy: tuple[int, int],
    start_cardinality: str = "1",
    end_cardinality: str = "N",
    dashed: bool = False,
) -> None:
    draw_path(draw, points, dashed=dashed)
    start_card_xy = point_along(points[0], points[1], 27)
    end_card_xy = point_along(points[-1], points[-2], 27)
    text_tag(draw, start_card_xy, start_cardinality, CARD_FONT)
    text_tag(draw, end_card_xy, end_cardinality, CARD_FONT)
    text_tag(draw, label_xy, label, REL_FONT)


def main() -> None:
    image = Image.new("RGB", (WIDTH, HEIGHT), WHITE)
    draw = ImageDraw.Draw(image)

    centered_text(draw, (0, 22, WIDTH, 96), "即时聊天 APP 数据库 E-R 图", TITLE_FONT)

    # Draw relationships first so entity boxes remain visually dominant.
    relation(
        draw,
        [(740, 285), (1220, 285)],
        "创建 / 拥有（owner_id）",
        (980, 250),
    )
    relation(
        draw,
        [(1780, 285), (2260, 285)],
        "包含消息（conversation_id）",
        (2020, 250),
    )
    relation(
        draw,
        [(2260, 470), (1780, 470)],
        "最后一条消息（last_message_id）",
        (2020, 505),
        start_cardinality="1",
        end_cardinality="0..N",
    )
    relation(
        draw,
        [(460, 170), (460, 120), (2560, 120), (2560, 150)],
        "发送者 / 接收者（sender_id、receiver_id）",
        (1990, 120),
    )

    relation(
        draw,
        [(320, 530), (320, 660), (270, 660), (270, 760)],
        "登录会话（user_id）",
        (270, 625),
    )
    relation(
        draw,
        [(440, 530), (440, 690), (780, 690), (780, 760)],
        "手机号匹配（逻辑关联）",
        (650, 690),
        start_cardinality="0..1",
        end_cardinality="N",
        dashed=True,
    )
    relation(
        draw,
        [(180, 400), (20, 400), (20, 1400), (40, 1400)],
        "用户 / 好友（user_id、friend_id）",
        (210, 1185),
    )
    relation(
        draw,
        [(740, 410), (1060, 410), (1060, 1180), (780, 1180), (780, 1230)],
        "申请者 / 接收者",
        (920, 1180),
    )
    relation(
        draw,
        [(740, 360), (1080, 360), (1080, 930), (1120, 930)],
        "参与会话（user_id）",
        (1080, 700),
    )
    relation(
        draw,
        [(180, 480), (25, 480), (25, 1740), (1390, 1740), (1390, 1620)],
        "邀请者 / 被邀请者",
        (820, 1740),
    )
    relation(
        draw,
        [(740, 470), (1045, 470), (1045, 1810), (2530, 1810), (2530, 1230)],
        "用户消息回执（user_id）",
        (1900, 1810),
    )

    relation(
        draw,
        [(1370, 530), (1370, 760)],
        "拥有成员",
        (1425, 645),
    )
    relation(
        draw,
        [(1780, 410), (1720, 410), (1720, 1440), (1660, 1440)],
        "产生群聊邀请",
        (1720, 1190),
    )
    relation(
        draw,
        [(2560, 570), (2560, 870)],
        "产生消息回执",
        (2655, 720),
    )

    for table_name, table_data in TABLES.items():
        draw_table(
            draw,
            table_data["box"],
            table_name,
            table_data["cn"],
            table_data["fields"],
        )

    text_tag(
        draw,
        (1500, 1875),
        "PK：主键    FK：外键    UK：唯一键    1 / N：一对多    虚线：逻辑关联",
        LEGEND_FONT,
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUTPUT, dpi=(300, 300))
    print(OUTPUT)


if __name__ == "__main__":
    main()

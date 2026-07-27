from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "report-assets" / "功能模块图.png"

WIDTH = 2560
HEIGHT = 1120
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
ROOT_FONT = load_font(34, True)
MODULE_FONT = load_font(28, True)
ITEM_FONT = load_font(23)


MODULES = [
    (
        "账号认证",
        [
            "账号注册",
            "密码登录",
            "验证码登录",
            "找回与重置密码",
            "退出登录",
            "异地登录下线",
        ],
    ),
    (
        "好友管理",
        [
            "搜索用户",
            "发送好友申请",
            "接受或拒绝申请",
            "好友列表",
            "好友在线状态",
            "删除好友",
        ],
    ),
    (
        "会话与消息",
        [
            "会话列表与未读数",
            "单聊与群聊",
            "WebSocket 实时收发",
            "历史消息",
            "离线消息",
            "消息已读处理",
        ],
    ),
    (
        "群聊管理",
        [
            "创建群聊",
            "邀请群成员",
            "接受或拒绝邀请",
            "群主审批",
            "修改群名与群头像",
            "设置群备注与群昵称",
        ],
    ),
    (
        "个人中心",
        [
            "查看个人资料",
            "编辑基本资料",
            "修改签名与地区",
            "更换头像",
            "绑定或换绑手机号",
        ],
    ),
    (
        "媒体与文件",
        [
            "文本消息",
            "图片上传与预览",
            "视频消息",
            "文件消息",
            "媒体地址持久化",
        ],
    ),
]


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


def draw_box(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    width: int = 3,
) -> None:
    draw.rectangle(box, fill=WHITE, outline=BLACK, width=width)
    centered_text(draw, box, text, font)


def main() -> None:
    image = Image.new("RGB", (WIDTH, HEIGHT), WHITE)
    draw = ImageDraw.Draw(image)

    title_box = (0, 24, WIDTH, 96)
    centered_text(draw, title_box, "即时聊天 APP 功能模块图", TITLE_FONT)

    root_box = (1000, 130, 1560, 225)
    draw_box(draw, root_box, "即时聊天 APP", ROOT_FONT, width=4)

    column_width = 360
    column_gap = 48
    left_margin = 80
    module_top = 350
    module_bottom = 435
    trunk_y = 290

    root_center_x = (root_box[0] + root_box[2]) // 2
    draw.line(
        [(root_center_x, root_box[3]), (root_center_x, trunk_y)],
        fill=BLACK,
        width=4,
    )

    module_centers = [
        left_margin + index * (column_width + column_gap) + column_width // 2
        for index in range(len(MODULES))
    ]
    draw.line(
        [(module_centers[0], trunk_y), (module_centers[-1], trunk_y)],
        fill=BLACK,
        width=4,
    )

    for index, (module_name, items) in enumerate(MODULES):
        column_left = left_margin + index * (column_width + column_gap)
        column_right = column_left + column_width
        center_x = (column_left + column_right) // 2

        draw.line(
            [(center_x, trunk_y), (center_x, module_top)],
            fill=BLACK,
            width=3,
        )
        module_box = (column_left, module_top, column_right, module_bottom)
        draw_box(draw, module_box, module_name, MODULE_FONT, width=3)

        detail_left = column_left + 32
        detail_right = column_right
        branch_x = column_left + 12
        first_center_y = 510 + 29
        last_center_y = 510 + (len(items) - 1) * 86 + 29

        draw.line(
            [(center_x, module_bottom), (center_x, 474), (branch_x, 474), (branch_x, last_center_y)],
            fill=BLACK,
            width=3,
        )

        for item_index, item in enumerate(items):
            top = 510 + item_index * 86
            bottom = top + 58
            center_y = (top + bottom) // 2
            draw.line(
                [(branch_x, center_y), (detail_left, center_y)],
                fill=BLACK,
                width=3,
            )
            draw_box(
                draw,
                (detail_left, top, detail_right, bottom),
                item,
                ITEM_FONT,
                width=2,
            )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUTPUT, dpi=(300, 300))
    print(OUTPUT)


if __name__ == "__main__":
    main()

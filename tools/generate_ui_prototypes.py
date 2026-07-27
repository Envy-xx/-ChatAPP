from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "ui-prototypes"
OUT.mkdir(parents=True, exist_ok=True)

W, H = 750, 1624


def font(size, bold=False):
    candidates = [
        Path(r"C:\Windows\Fonts\NotoSansSC-VF.ttf"),
        Path(r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\simhei.ttf"),
        Path(r"C:\Windows\Fonts\simsun.ttc"),
        Path(r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"),
    ]
    for p in candidates:
        if p.exists():
            return ImageFont.truetype(str(p), size=size)
    return ImageFont.load_default()


F = {
    "xs": font(20),
    "sm": font(24),
    "base": font(28),
    "med": font(32),
    "lg": font(38, True),
    "xl": font(50, True),
    "brand": font(58, True),
}


def rounded(draw, box, r, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def text(draw, xy, s, f="base", fill="#111111", anchor=None):
    draw.text(xy, s, font=F[f], fill=fill, anchor=anchor)


def center_text(draw, box, s, f="base", fill="#111111"):
    lines = str(s).split("\n")
    heights = []
    widths = []
    for line in lines:
        b = draw.textbbox((0, 0), line, font=F[f])
        widths.append(b[2] - b[0])
        heights.append(b[3] - b[1])
    total_h = sum(heights) + (len(lines) - 1) * 8
    y = box[1] + (box[3] - box[1] - total_h) / 2
    for line, wid, hei in zip(lines, widths, heights):
        x = box[0] + (box[2] - box[0] - wid) / 2
        text(draw, (x, y), line, f, fill)
        y += hei + 8


def avatar(draw, xy, size, label, fill="#12a8f4", round_rect=False):
    x, y = xy
    if round_rect:
        rounded(draw, (x, y, x + size, y + size), 20, fill)
    else:
        draw.ellipse((x, y, x + size, y + size), fill=fill)
    center_text(draw, (x, y, x + size, y + size), label[:1], "lg", "white")


def status_bar(draw, dark=True):
    c = "#111111" if dark else "white"
    text(draw, (42, 24), "10:25", "sm", c)
    draw.rounded_rectangle((608, 27, 664, 51), radius=8, outline=c, width=2)
    draw.rectangle((613, 32, 650, 46), fill=c)
    draw.rectangle((668, 34, 673, 44), fill=c)
    text(draw, (558, 23), "5G", "xs", c)


def nav_title(draw, title):
    status_bar(draw)
    text(draw, (375, 88), title, "lg", "#111111", anchor="mm")


def tabbar(draw, active):
    y = H - 132
    draw.rectangle((0, y, W, H), fill="white")
    draw.line((0, y, W, y), fill="#eeeeee", width=2)
    items = [("消息", "●"), ("好友", "◆"), ("群聊", "■"), ("我的", "▲")]
    xs = [94, 282, 470, 658]
    for x, (name, ico) in zip(xs, items):
        c = "#12a8f4" if name == active else "#8B8B8B"
        text(draw, (x, y + 28), ico, "med", c, anchor="mm")
        text(draw, (x, y + 82), name, "sm", c, anchor="mm")


def input_box(draw, box, label=None, value="", placeholder="", code=False):
    if label:
        text(draw, (box[0], box[1] - 42), label, "sm", "#334139")
    rounded(draw, box, 28, "white", "#dce8e2", 2)
    text(draw, (box[0] + 28, box[1] + 28), value or placeholder, "base", "#1f2b24" if value else "#a8afa8")
    if code:
        rounded(draw, (box[2] - 170, box[1], box[2], box[3]), 28, "#1b6b54")
        center_text(draw, (box[2] - 170, box[1], box[2], box[3]), "获取验证码", "sm", "white")


def button(draw, box, label, fill="#12a8f4", color="white"):
    rounded(draw, box, 24, fill)
    center_text(draw, box, label, "base", color)


def login_page():
    img = Image.new("RGB", (W, H), "#fffaf0")
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, W, H), fill="#eef7f2")
    # soft decorative circles from original login page
    orb = Image.new("RGBA", (260, 260), (0, 0, 0, 0))
    od = ImageDraw.Draw(orb)
    od.ellipse((0, 0, 260, 260), fill=(240, 163, 74, 135))
    img.alpha_composite(orb.filter(ImageFilter.GaussianBlur(3)), (-110, 120)) if img.mode == "RGBA" else None
    draw.ellipse((-120, 90, 140, 350), fill="#f0c276")
    draw.ellipse((610, 320, 820, 530), fill="#6ab39b")
    status_bar(draw)
    rounded(draw, (311, 130, 439, 258), 40, "#1b6b54")
    text(draw, (375, 194), "聊", "brand", "white", anchor="mm")
    text(draw, (375, 315), "闪聊 Chat", "brand", "#16251d", anchor="mm")
    text(draw, (375, 370), "实时消息、好友状态、离线提醒", "base", "#68756c", anchor="mm")
    rounded(draw, (32, 430, 718, 1040), 36, "white")
    text(draw, (72, 480), "欢迎回来", "xl", "#1f2b24")
    text(draw, (72, 538), "登录后进入消息列表", "base", "#7b8379")
    rounded(draw, (72, 598, 678, 664), 24, "#edf6f2")
    rounded(draw, (80, 606, 375, 656), 20, "#1b6b54")
    center_text(draw, (80, 606, 375, 656), "密码登录", "sm", "white")
    center_text(draw, (382, 606, 670, 656), "验证码登录", "sm", "#66736b")
    input_box(draw, (72, 730, 678, 826), "账号", placeholder="请输入手机号或用户名")
    input_box(draw, (72, 910, 678, 1006), "密码", placeholder="请输入密码")
    text(draw, (76, 1046), "演示账号：chat_demo", "sm", "#8a8d84")
    text(draw, (564, 1046), "一键填充", "sm", "#1b6b54")
    button(draw, (72, 1102, 678, 1188), "登录", "#1b6b54")
    button(draw, (72, 1212, 678, 1298), "创建新账号", "#f4f6f4", "#1b6b54")
    text(draw, (375, 1350), "忘记密码？", "sm", "#1b6b54", anchor="mm")
    # feature cards
    x = 32
    for title, desc, ico in [("实时聊天", "文本与图片消息", "●"), ("好友管理", "在线状态与好友列表", "◆"), ("离线消息", "待收消息提醒展示", "▲")]:
        rounded(draw, (x, 1404, x + 214, 1560), 28, "#fff9ee", "#f3eadb")
        text(draw, (x + 20, 1426), ico, "base", "#f0a34a")
        text(draw, (x + 20, 1470), title, "sm", "#1f2b24")
        text(draw, (x + 20, 1510), desc, "xs", "#7b8379")
        x += 236
    return img


def register_page():
    img = Image.new("RGB", (W, H), "#f7f7f7")
    draw = ImageDraw.Draw(img)
    nav_title(draw, "")
    text(draw, (32, 150), "Create Account", "sm", "#f0a34a")
    text(draw, (32, 198), "注册闪聊账号", "brand", "#1f2b24")
    text(draw, (32, 270), "注册后即可使用账号或手机号登录。", "base", "#7b8379")
    rounded(draw, (28, 330, 722, 1326), 28, "white")
    y = 402
    fields = [("昵称", "例如：小林"), ("账号", "例如：linxia"), ("手机号", "请输入手机号"), ("短信验证码", "请输入验证码"), ("密码", "设置登录密码"), ("确认密码", "再次输入密码")]
    for label, ph in fields:
        input_box(draw, (68, y, 682, y + 84), label, placeholder=ph, code=(label == "短信验证码"))
        y += 146
    button(draw, (68, 1254, 682, 1338), "完成注册", "#12a8f4")
    button(draw, (68, 1362, 682, 1446), "已有账号，去登录", "#eaf7ff", "#12a8f4")
    return img


def chats_page():
    img = Image.new("RGB", (W, H), "#f3f3f3")
    draw = ImageDraw.Draw(img)
    status_bar(draw)
    draw.rectangle((0, 72, W, 246), fill="white")
    avatar(draw, (34, 112), 92, "肖", "#12a8f4")
    text(draw, (148, 118), "肖湘", "lg")
    draw.ellipse((150, 174, 170, 194), fill="#3ed47d")
    text(draw, (182, 168), "在线  ›", "base", "#333333")
    text(draw, (684, 150), "＋", "xl", "#111111", anchor="mm")
    rounded(draw, (32, 274, 718, 364), 28, "white")
    text(draw, (76, 296), "⌕", "lg", "#8d8d8d")
    text(draw, (128, 304), "搜索", "med", "#8d8d8d")
    convs = [
        ("林小夏", "刚刚那张图我收到了", "10:18", 3, "#14b8a6", "林"),
        ("移动开发小组", "[图片] 登录页原型更新好了", "09:42", 8, "#6366f1", "组"),
        ("张明", "接口联调晚点继续", "昨天", 0, "#f97316", "张"),
        ("课程设计答疑群", "[文件] 数据库设计说明.docx", "周二", 12, "#0ea5e9", "课"),
        ("七牛云测试", "上传成功，返回 URL 正常", "6/18", 0, "#22c55e", "七"),
    ]
    y = 410
    for name, preview, tm, unread, color, lab in convs:
        avatar(draw, (32, y), 108, lab, color)
        text(draw, (168, y + 8), name, "lg")
        text(draw, (682, y + 14), tm, "sm", "#b3b3b3", anchor="ra")
        text(draw, (168, y + 66), preview, "base", "#8b8b8b")
        if unread:
            draw.ellipse((112, y - 8, 154, y + 34), fill="#ff4d4f", outline="#f3f3f3", width=4)
            center_text(draw, (112, y - 8, 154, y + 34), str(unread), "xs", "white")
        y += 150
    tabbar(draw, "消息")
    return img


def contacts_page():
    img = Image.new("RGB", (W, H), "#f7f7f7")
    draw = ImageDraw.Draw(img)
    nav_title(draw, "好友")
    rounded(draw, (28, 136, 722, 220), 24, "white")
    text(draw, (68, 158), "⌕", "lg", "#999")
    text(draw, (122, 166), "搜索好友 / 账号", "base", "#aaa")
    rounded(draw, (28, 244, 360, 356), 28, "white")
    rounded(draw, (52, 268, 116, 332), 20, "#12a8f4")
    center_text(draw, (52, 268, 116, 332), "＋", "med", "white")
    text(draw, (134, 270), "添加好友", "base", "#111")
    text(draw, (134, 312), "通过账号或昵称查找", "xs", "#8b8b8b")
    rounded(draw, (388, 244, 722, 356), 28, "white")
    rounded(draw, (412, 268, 476, 332), 20, "#35c46f")
    center_text(draw, (412, 268, 476, 332), "●", "med", "white")
    text(draw, (494, 270), "在线好友", "base", "#111")
    text(draw, (494, 312), "3 人在线", "xs", "#8b8b8b")
    rounded(draw, (28, 388, 722, 560), 24, "white")
    text(draw, (52, 414), "好友申请", "med", "#111")
    text(draw, (610, 418), "1 条待处理", "sm", "#12a8f4", anchor="mm")
    avatar(draw, (52, 468), 72, "周", "#f59e0b")
    text(draw, (140, 470), "周然", "base", "#111")
    text(draw, (140, 510), "账号：zhouran", "sm", "#888")
    button(draw, (520, 480, 600, 536), "拒绝", "#f0f0f0", "#555")
    button(draw, (620, 480, 700, 536), "同意", "#12a8f4")
    text(draw, (32, 604), "好友列表", "sm", "#666")
    rounded(draw, (28, 642, 722, 1216), 28, "white")
    friends = [("林小夏", "今天也要认真写前端页面", True, "#14b8a6", "林"), ("张明", "后端接口联调中", False, "#f97316", "张"), ("陈可", "数据库脚本已更新", True, "#8b5cf6", "陈"), ("王一", "图片上传测试通过", True, "#0ea5e9", "王")]
    y = 672
    for name, sign, online, color, lab in friends:
        avatar(draw, (52, y), 94, lab, color)
        draw.ellipse((128, y + 72, 152, y + 96), fill="#35c46f" if online else "#c8c8c8", outline="white", width=4)
        text(draw, (170, y + 4), name, "med")
        text(draw, (270, y + 10), "在线" if online else "离线", "sm", "#999")
        text(draw, (170, y + 54), sign, "base", "#8a8a8a")
        button(draw, (628, y + 22, 696, y + 66), "删除", "#fff0f0", "#ff5b5b")
        y += 128
    tabbar(draw, "好友")
    return img


def groups_page():
    img = Image.new("RGB", (W, H), "#f7f7f7")
    draw = ImageDraw.Draw(img)
    nav_title(draw, "群聊")
    text(draw, (32, 140), "群聊", "xl")
    text(draw, (32, 202), "成员邀请需先由好友同意，再由群主审批入群", "sm", "#888")
    button(draw, (590, 144, 718, 208), "新建", "#12a8f4")
    rounded(draw, (28, 250, 722, 438), 22, "white")
    text(draw, (52, 278), "系统通知", "med")
    text(draw, (598, 282), "2 条待处理", "sm", "#12a8f4", anchor="mm")
    avatar(draw, (52, 332), 72, "组", "#6366f1", True)
    text(draw, (140, 330), "林小夏邀请你加入 移动开发小组", "base")
    text(draw, (140, 372), "10:02", "sm", "#999")
    button(draw, (520, 340, 600, 396), "拒绝", "#f0f0f0", "#555")
    button(draw, (620, 340, 700, 396), "接受", "#12a8f4")
    groups = [("移动开发小组", "5人", "[图片] 登录页原型更新好了", 8, "#6366f1", "组"), ("课程设计答疑群", "16人", "老师：报告中要补充类图", 2, "#0ea5e9", "课"), ("后端联调群", "4人", "WebSocket 已连接", 0, "#22c55e", "后")]
    y = 470
    for name, count, last, unread, color, lab in groups:
        rounded(draw, (28, y, 722, y + 126), 20, "white")
        avatar(draw, (52, y + 18), 92, lab, color, True)
        text(draw, (166, y + 20), name, "med")
        text(draw, (630, y + 24), count, "sm", "#999")
        text(draw, (166, y + 70), last, "base", "#888")
        if unread:
            draw.ellipse((668, y + 58, 706, y + 96), fill="#ff4d4f")
            center_text(draw, (668, y + 58, 706, y + 96), str(unread), "xs", "white")
        y += 150
    tabbar(draw, "群聊")
    return img


def chat_page():
    img = Image.new("RGB", (W, H), "#f1f1f1")
    draw = ImageDraw.Draw(img)
    nav_title(draw, "林小夏")
    rounded(draw, (215, 140, 535, 188), 20, "white")
    center_text(draw, (215, 140, 535, 188), "实时聊天已连接", "xs", "#888")
    # messages
    y = 230
    avatar(draw, (24, y), 76, "林", "#14b8a6", True)
    text(draw, (118, y), "林小夏", "xs", "#999")
    rounded(draw, (118, y + 34, 504, y + 118), 22, "white")
    text(draw, (144, y + 58), "课程设计报告写到哪一步啦？", "base")
    y += 172
    avatar(draw, (650, y), 76, "肖", "#12a8f4", True)
    text(draw, (628, y), "我", "xs", "#999", anchor="ra")
    rounded(draw, (226, y + 34, 630, y + 142), 22, "#9eea6a")
    text(draw, (252, y + 58), "我在补原型图和系统设计，\n马上把截图放进文档。", "base")
    y += 206
    avatar(draw, (24, y), 76, "林", "#14b8a6", True)
    rounded(draw, (118, y + 20, 478, y + 260), 18, "#d9e4ef")
    draw.rectangle((150, y + 54, 446, y + 226), fill="#b7d6e8")
    text(draw, (298, y + 140), "图片消息", "med", "#31546b", anchor="mm")
    y += 318
    avatar(draw, (650, y), 76, "肖", "#12a8f4", True)
    rounded(draw, (224, y + 18, 630, y + 136), 18, "#9eea6a")
    rounded(draw, (246, y + 38, 324, y + 116), 10, "#12a8f4")
    center_text(draw, (246, y + 38, 324, y + 116), "FILE", "xs", "white")
    text(draw, (342, y + 44), "数据库设计说明.docx", "base")
    text(draw, (342, y + 88), "84.6KB", "sm", "#666")
    # input bar
    draw.rectangle((0, H - 122, W, H), fill="#f7f7f7")
    draw.line((0, H - 122, W, H - 122), fill="#e2e2e2", width=2)
    draw.ellipse((22, H - 96, 90, H - 28), fill="white")
    text(draw, (56, H - 64), "+", "xl", "#444", anchor="mm")
    rounded(draw, (108, H - 100, 562, H - 24), 20, "white")
    text(draw, (132, H - 78), "发送消息", "base", "#aaa")
    button(draw, (578, H - 96, 718, H - 24), "发送", "#12a8f4")
    return img


def profile_page():
    img = Image.new("RGB", (W, H), "#f7f7f7")
    draw = ImageDraw.Draw(img)
    nav_title(draw, "我的")
    rounded(draw, (28, 136, 722, 310), 28, "white")
    avatar(draw, (62, 170), 132, "肖", "#12a8f4")
    text(draw, (222, 170), "肖湘", "lg")
    draw.ellipse((224, 224, 242, 242), fill="#35c46f")
    text(draw, (252, 216), "在线", "base", "#666")
    text(draw, (222, 264), "这个人很神秘，还没有填写签名", "base", "#888")
    rounded(draw, (28, 336, 722, 986), 24, "white")
    rows = [("账号", "202314060112"), ("手机号", "138****0000"), ("昵称", "肖湘"), ("性别", "保密"), ("年龄", "20"), ("个人签名", "移动开发课程设计中"), ("所在地", "湖南 长沙")]
    y = 362
    for k, v in rows:
        text(draw, (58, y), k, "base", "#111")
        text(draw, (692, y), v, "base", "#888", anchor="ra")
        draw.line((58, y + 62, 692, y + 62), fill="#f0f0f0")
        y += 88
    button(draw, (28, 1036, 722, 1118), "编辑信息", "#12a8f4")
    button(draw, (28, 1148, 722, 1230), "更换手机号", "#eaf7ff", "#12a8f4")
    button(draw, (28, 1260, 722, 1342), "退出登录", "white", "#ff4d4f")
    tabbar(draw, "我的")
    return img


def save_all():
    pages = [
        ("登录页原型.png", login_page()),
        ("注册页原型.png", register_page()),
        ("消息列表页原型.png", chats_page()),
        ("联系人页原型.png", contacts_page()),
        ("群聊页原型.png", groups_page()),
        ("聊天页原型.png", chat_page()),
        ("个人资料页原型.png", profile_page()),
    ]
    paths = []
    for name, img in pages:
        path = OUT / name
        img.save(path)
        paths.append(path)

    thumb_w = 220
    gap = 18
    label_h = 36
    thumbs = []
    for p in paths:
        im = Image.open(p).convert("RGB")
        ratio = thumb_w / im.width
        th = im.resize((thumb_w, int(im.height * ratio)))
        canvas = Image.new("RGB", (thumb_w, th.height + label_h), "white")
        d = ImageDraw.Draw(canvas)
        d.text((8, 6), p.stem, font=F["xs"], fill="#111")
        canvas.paste(th, (0, label_h))
        thumbs.append(canvas)
    cols = 4
    rows = (len(thumbs) + cols - 1) // cols
    cell_h = max(t.height for t in thumbs)
    sheet = Image.new("RGB", (cols * thumb_w + (cols - 1) * gap, rows * cell_h + (rows - 1) * gap), "#eeeeee")
    for i, th in enumerate(thumbs):
        x = (i % cols) * (thumb_w + gap)
        y = (i // cols) * (cell_h + gap)
        sheet.paste(th, (x, y))
    sheet_path = OUT / "原型图总览.png"
    sheet.save(sheet_path)
    print("\n".join(str(p) for p in paths + [sheet_path]))


if __name__ == "__main__":
    save_all()

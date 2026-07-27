from copy import deepcopy
from pathlib import Path

from docx import Document


def find_template() -> Path:
    desktop = Path.home() / "Desktop"
    candidates = [
        p
        for p in desktop.glob("*.docx")
        if not p.name.startswith("~$") and "设计报告模板" in p.name
    ]
    if not candidates:
        raise FileNotFoundError("未在桌面找到设计报告模板 docx")
    return candidates[0]


def clear_paragraph(paragraph):
    for run in list(paragraph.runs):
        run._element.getparent().remove(run._element)


def set_paragraph_text(paragraph, text: str, run_template=None):
    clear_paragraph(paragraph)
    run = paragraph.add_run(text)
    if run_template is not None and run_template._r.rPr is not None:
        run._r.insert(0, deepcopy(run_template._r.rPr))
    return paragraph


def remove_paragraph(paragraph):
    element = paragraph._element
    element.getparent().remove(element)
    paragraph._p = paragraph._element = None


def apply_template_paragraph(paragraph, template):
    paragraph.style = template.style
    ppr = template._p.pPr
    if ppr is not None:
        current = paragraph._p.pPr
        if current is not None:
            paragraph._p.remove(current)
        paragraph._p.insert(0, deepcopy(ppr))


def add_from_template(doc, text, template, run_template=None):
    paragraph = doc.add_paragraph()
    apply_template_paragraph(paragraph, template)
    run = paragraph.add_run(text)
    if run_template is not None and run_template._r.rPr is not None:
        run._r.insert(0, deepcopy(run_template._r.rPr))
    return paragraph


def add_blank(doc, template):
    return add_from_template(doc, "", template)


toc_lines = [
    "第一章 绪论...............................................1",
    "  1.1 课题背景及意义......................................1",
    "  1.2 国内外研究现状......................................2",
    "  1.3 相关技术和工具......................................3",
    "第二章 识别需求...........................................5",
    "  2.1 需求陈述............................................5",
    "  2.2 产品分析............................................6",
    "  2.3 业务流程............................................7",
    "  2.4 功能性需求..........................................9",
    "  2.5 非功能性需求.......................................11",
    "第三章 分析设计..........................................13",
    "  3.1 系统架构...........................................13",
    "  3.2 产品结构...........................................15",
    "  3.3 分析建模（类图、时序图和状态图、用例图）.............16",
    "  3.4 原型设计...........................................19",
    "  3.5 数据库设计（2人一组必备）...........................21",
    "  3.6 接口设计（2人一组必备）.............................24",
    "第四章 系统实现..........................................28",
    "  4.1 用户管理模块的实现.................................28",
    "  4.2 好友管理模块的实现.................................31",
    "  4.3 会话与群聊模块的实现...............................33",
    "  4.4 即时消息模块的实现.................................36",
    "  4.5 文件与图片消息模块的实现...........................39",
    "第五章 系统测试..........................................41",
    "  5.1 测试环境...........................................41",
    "  5.2 功能测试...........................................42",
    "  5.3 非功能测试.........................................45",
    "  5.4 测试结论...........................................47",
    "总结....................................................48",
]


sections = [
    ("chapter", "第一章 绪论"),
    ("section", "1.1 课题背景及意义"),
    ("body", "随着移动互联网和移动终端的普及，用户对即时通信的需求已经从简单文字交流发展到账号体系、好友关系、群组协作、图片与文件传输、离线消息同步以及多端登录状态管理等综合能力。即时聊天 APP 作为移动应用开发课程中的综合实践选题，能够集中训练前端页面开发、后端接口设计、数据库建模、WebSocket 实时通信、身份认证、安全控制和系统测试等能力。"),
    ("body", "本课题以“即时聊天 APP”为题，设计并实现一个面向移动端的轻量级即时通讯系统。系统采用 uni-app + Vue3 构建移动端页面，使用 Spring Boot 2.7.18 提供 RESTful HTTP 接口和 WebSocket 通道，使用 MySQL 作为持久化数据库，并通过 JWT、登录会话表、拦截器、短信验证码、好友申请、群聊邀请和文件上传等机制完善系统功能。项目不只是静态页面演示，而是围绕真实接口、真实数据库和真实消息通道构建可运行闭环。"),
    ("body", "课题的实践意义主要体现在四个方面。第一，移动端需要处理登录注册、页面跳转、表单校验、网络请求、状态缓存、Socket 长连接和消息列表渲染等典型场景，能够覆盖移动应用开发的核心知识点。第二，后端服务需要完成身份认证、业务校验、事务控制、消息持久化和实时推送，能够体现服务端分层设计思想。第三，数据库需要支撑用户、会话、好友、消息、验证码、群邀请等多类业务对象，能够训练规范化建模能力。第四，项目需要考虑网络异常、离线消息、重复登录、未读数、文件上传、接口鉴权等实际问题，能够帮助开发者从“功能能跑”进一步过渡到“系统可用”。"),
    ("body", "本系统最终目标是实现一套功能完整、结构清晰、便于扩展的即时聊天应用。用户可以通过账号密码或手机验证码登录，可以注册账号、重置密码、维护个人资料、绑定手机；登录后可以查看消息会话、搜索好友、发送好友申请、处理好友请求、创建群聊、处理群邀请；聊天过程中可以发送文本、图片、视频或文件消息，在线用户能够实时收到消息，离线用户上线后能够收到未送达消息，历史消息可以分页查询并更新未读状态。"),
    ("section", "1.2 国内外研究现状"),
    ("body", "国内即时通讯产品以微信、QQ、钉钉、飞书等为代表，已经形成较成熟的社交关系链、消息同步、群组管理、文件传输和多终端协同体系。这类产品通常采用长连接推送、消息队列、分布式存储、对象存储、内容安全审核和多端一致性同步等技术来保障高并发和高可靠。在课程实践场景中，不需要完全复刻大型 IM 平台的分布式架构，但其核心思想仍然值得借鉴，例如“先持久化再推送”“在线立即转发、离线延迟补偿”“会话列表通过最后一条消息与未读数快速呈现”等。"),
    ("body", "国外产品如 Telegram、WhatsApp、Discord、Slack 等在跨平台通信、群组协作、富媒体消息和端到端体验方面具有较高成熟度。它们通常强调实时性、安全性、消息可靠性和多设备一致性。与这些成熟产品相比，本项目规模较小，但在功能模型上仍然覆盖了即时通讯系统的关键链路，包括用户身份、好友关系、会话、成员、消息、回执和离线状态。"),
    ("body", "从技术角度看，现代即时通讯系统主要有两类实现方式：一类是基于 HTTP 轮询或长轮询，优点是实现简单，但实时性与资源占用不够理想；另一类是基于 WebSocket、MQTT 或私有 TCP 协议的长连接通信，能够在客户端和服务器之间建立双向通信通道。考虑到课程开发成本、uni-app 支持能力和 Spring Boot 生态，本系统选择 WebSocket 作为实时消息通道，同时使用 HTTP 接口承担登录注册、好友管理、会话查询、历史消息查询、文件上传等非实时业务。"),
    ("body", "本项目在设计上采用“小型单体服务 + 清晰分层 + 可扩展数据模型”的方案。当前版本不引入 Redis、消息队列和分布式网关，但在数据库字段和服务接口中预留了消息状态、未读数、会话成员、群邀请、文件消息等扩展能力。后续如果需要提升并发能力，可以将在线状态、Socket 会话、离线消息推送和文件存储进一步拆分。"),
    ("section", "1.3 相关技术和工具"),
    ("body", "前端采用 uni-app 和 Vue3。uni-app 能够使用一套代码构建 App、小程序和 H5 等多端应用，适合移动应用课程实践。项目中包含登录页、注册页、消息列表页、联系人页、群聊页、聊天页、添加好友页和个人资料页，页面配置集中在 pages.json 中，底部 tabBar 包含消息、好友、群聊和我的四个主入口。"),
    ("body", "前端网络层封装在 utils/request.js 中，统一拼接 HTTP_BASE_URL，自动读取本地 token 并写入 Authorization: Bearer <token> 请求头。登录状态封装在 utils/auth-store.js 中，负责 token 和用户信息的存取与清理。WebSocket 连接封装在 utils/socket.js 中，负责连接复用、连接状态维护、消息发送、消息监听、断线处理和账号被踢下线后的统一跳转。"),
    ("body", "后端采用 Java 17、Spring Boot 2.7.18、Spring Web、Spring WebSocket、Spring Validation、MyBatis-Plus、MySQL Connector/J、Spring Security Crypto、JJWT、七牛云 SDK 和阿里云短信相关 SDK。Spring Web 负责 HTTP 接口，Spring WebSocket 负责实时消息，MyBatis-Plus 简化 Mapper 和实体映射，JJWT 负责登录令牌生成与解析，BCryptPasswordEncoder 用于密码哈希。"),
    ("body", "数据库采用 MySQL，字符集使用 utf8mb4，能够支持中文、Emoji 和图片文件描述。项目提供 database/schema.sql 作为建库建表脚本，包含 users、user_sessions、sms_codes、friendships、friend_requests、conversations、conversation_members、group_invitations、messages、message_receipts 等数据表。"),
    ("body", "开发工具方面，移动端页面可使用 HBuilderX 运行和调试，后端可使用 IntelliJ IDEA 或 Maven 命令构建运行，数据库可使用 Navicat、DataGrip 或 MySQL 命令行管理。接口测试可使用 Postman、Apifox 或浏览器调试工具，WebSocket 可结合前端运行环境和服务日志进行验证。"),
    ("chapter", "第二章 识别需求"),
    ("section", "2.1 需求陈述"),
    ("body", "本系统面向需要进行即时文字与媒体交流的移动端用户。用户打开 APP 后，可以注册新账号或使用已有账号登录，也可以通过手机验证码进行登录和密码重置。登录成功后，用户进入消息列表页，能够查看所有会话的最近消息、未读数量和会话时间；进入联系人页可以查看好友列表、处理好友请求；进入群聊页可以创建群聊、查看群邀请并进行入群审批；进入个人资料页可以修改头像、昵称、性别、年龄、地区、个性签名和手机号绑定信息。"),
    ("body", "聊天需求是系统核心。用户进入单聊或群聊页面后，需要能够加载历史消息，发送文本消息，选择图片、视频或文件上传后作为媒体消息发送。在线接收方应当立即收到 message:receive 类型的 WebSocket 推送；发送方应收到 message:sent 类型确认；接收方离线时消息仍然写入数据库并标记为离线，待接收方重新建立 WebSocket 连接后由服务器推送 message:offline 消息集合。"),
    ("body", "好友需求包括搜索用户、发送好友申请、查看待处理申请、接受或拒绝申请、删除好友。为了避免陌生人随意发起聊天，后端在发送单聊消息时会校验双方是否存在 active 好友关系。这样可以保证聊天行为建立在明确的好友关系之上。"),
    ("body", "群聊需求包括创建群聊、邀请成员、被邀请者接受或拒绝、群主审批入群、修改群名称和头像、修改个人在群内的昵称或备注。系统用 conversations 表统一管理单聊和群聊，用 conversation_members 表保存成员角色、免打扰状态、未读数量和入群时间，用 group_invitations 表记录群邀请流程。"),
    ("body", "资料与账号需求包括获取当前用户资料、修改个人资料、发送绑定手机验证码、验证当前手机、发送新手机验证码和绑定新手机号。系统还支持短信验证码场景，包括注册、登录、绑定和重置密码等。"),
    ("section", "2.2 产品分析"),
    ("body", "从产品结构看，本系统采用底部导航组织主要功能。“消息”页是最高频入口，用于查看最近会话和进入聊天；“好友”页用于管理社交关系；“群聊”页用于创建群和处理群邀请；“我的”页用于查看和维护个人资料。登录和注册页面属于前置流程，添加好友、聊天详情和资料编辑属于二级页面。"),
    ("body", "从用户体验看，系统需要保证关键路径尽量短。用户登录后直接进入消息列表；点击会话即可进入聊天；在联系人页面可以快速搜索和添加好友；在聊天页输入文本后可以直接发送，点击附件入口可以选择图片、视频或文件；收到离线消息后系统自动追加到消息列表，减少用户手动刷新成本。"),
    ("body", "从竞品角度看，微信和 QQ 的功能极其庞大，而课程实践项目需要聚焦核心闭环。因此本系统选择“账号体系 + 好友关系 + 单聊 + 群聊 + 富媒体消息 + 离线消息 + 个人资料”的中等复杂度方案，既能体现即时通讯系统特征，又不会因为支付、小程序、朋友圈等外围功能分散重点。"),
    ("body", "从技术可行性看，uni-app 能够满足移动端页面和 Socket API 调用需求，Spring Boot 能够快速构建 HTTP 与 WebSocket 服务，MyBatis-Plus 能够降低 CRUD 开发成本，MySQL 能够满足课程规模下的数据存储需求。七牛云 SDK 可用于文件对象存储，阿里云短信 SDK 可用于短信验证码扩展。"),
    ("body", "从后续扩展看，系统可以继续增加消息撤回、已读回执、好友备注、黑名单、群公告、群成员管理、消息搜索、音频消息、推送通知、Redis 在线状态缓存、对象存储 CDN 加速等功能。当前表结构和分层代码已经为这些方向预留了一定基础。"),
    ("section", "2.3 业务流程"),
    ("body", "注册流程：用户在注册页面输入账号、昵称、手机号、验证码、密码和确认密码。前端先进行空值、手机号格式、密码一致性等校验，再调用 POST /api/auth/register。后端校验账号和手机号是否重复，校验短信验证码，使用 BCrypt 生成密码哈希，写入 users 表，注册成功后返回统一 Result 结果。"),
    ("body", "账号密码登录流程：用户输入账号和密码，前端调用 POST /api/auth/login。后端查询用户，验证密码哈希，生成 JWT token，同时通过 LoginSessionService 将 token 写入 user_sessions 表。前端保存 token 和用户资料，进入消息列表页，随后建立 WebSocket 连接。"),
    ("body", "手机验证码登录流程：用户输入手机号，前端调用 /api/auth/sms/code 获取验证码，再调用 /api/auth/phone-login。后端验证验证码后，如果手机号已绑定用户，则生成 token 并返回用户信息；若业务需要，也可扩展为自动创建账号或引导注册。"),
    ("body", "好友申请流程：用户在添加好友页输入关键字，前端调用 GET /api/friends/search。找到目标用户后调用 POST /api/friends 提交 friendId。后端进行用户存在性、自我添加、重复关系等校验，写入 friend_requests 或建立好友关系。对方在好友页查看 /api/friends/requests 后，可以调用接受或拒绝接口。接受后系统写入双向 friendships 记录。"),
    ("body", "单聊发送流程：用户进入聊天页，前端通过 /api/messages/history 加载历史消息。发送文本或媒体消息时，前端通过 sendSocketMessage 发送 type=message:send 的 JSON 包。后端 ChatWebSocketHandler 解析消息，调用 MessageService.sendMessage。服务层校验会话、好友关系和消息类型，将消息写入 messages 表，更新 conversations.last_message_id 和 last_message_at，增加接收方未读数。若接收方在线则立即推送，若离线则保留 is_offline 标记。"),
    ("body", "离线消息流程：用户建立 WebSocket 连接时，后端 WebSocketAuthInterceptor 先校验 token 并把 userId 写入 session attributes。连接成功后 ChatWebSocketHandler 将用户加入在线会话映射，更新 users.online_status=online，然后调用 pullOfflineMessages 查询 receiver_id 为当前用户、is_offline=true 且 delivered_at 为空的消息。查询到后更新消息状态为 delivered，并通过 message:offline 推送给客户端。"),
    ("body", "群聊流程：用户创建群聊时，后端写入 group 类型 conversation，并把创建者写入 conversation_members，角色为 owner。被邀请成员先写入 group_invitations，受邀者接受后如果邀请者是群主可以直接入群，否则进入群主审批流程。群消息发送时 receiverId 为空，系统按 conversation_members 查询所有未退出成员，并向除发送者外的在线成员推送。"),
    ("body", "资料维护流程：用户进入“我的”页面后调用 GET /api/users/me 获取资料，修改后调用 PUT /api/users/me。绑定手机号时先验证当前手机验证码，再发送新手机号验证码，最后调用 PUT /api/users/me/phone 完成绑定。"),
    ("section", "2.4 功能性需求"),
    ("body", "用户账号模块：系统应支持账号密码注册、账号密码登录、短信验证码发送、手机验证码登录、密码重置、退出登录、token 保存与清理、重复登录踢下线等功能。后端应保证密码不明文存储，登录成功后返回 token 和用户资料，受保护接口必须通过 Authorization 请求头鉴权。"),
    ("body", "个人资料模块：系统应支持当前用户资料查询和更新，包括昵称、头像、个性签名、性别、年龄、所在地和手机号等字段。前端应在资料页展示当前信息，并在修改成功后刷新本地缓存。"),
    ("body", "好友管理模块：系统应支持好友列表查询、用户搜索、好友申请、待处理申请列表、接受申请、拒绝申请和删除好友。好友列表应展示昵称、账号、头像、个性签名、备注和在线状态。删除好友后，双方不应再出现在 active 好友列表中。"),
    ("body", "会话管理模块：系统应支持会话列表查询、单聊会话自动创建、群聊创建、群聊资料更新、群成员个人群昵称或备注更新、群邀请列表、受邀者接受/拒绝、群主审批/拒绝。消息列表页应展示会话标题、头像、最后一条消息预览、未读数和最后消息时间。"),
    ("body", "即时消息模块：系统应支持文本、图片、视频和文件消息类型。文本消息必须包含非空 content，媒体消息必须包含 mediaUrl。发送消息后系统应写入数据库、更新会话最后消息、更新未读数，并通过 WebSocket 向相关用户推送。"),
    ("body", "历史消息模块：系统应支持按 conversationId 或 friendId 查询历史消息，支持 page 和 pageSize 参数，并按发送时间升序返回。进入聊天页后应调用已读接口清空当前会话未读数，并记录最后已读消息 ID。"),
    ("body", "离线消息模块：系统应在用户上线时查询未送达的离线单聊消息，推送成功后更新 delivered_at 和 status。该功能确保接收方不在线时消息不会丢失。"),
    ("body", "文件上传模块：系统应支持图片、视频和文件上传。前端使用 uni.uploadFile，后端 UploadController 接收 MultipartFile，并通过 UploadService 返回文件访问 URL、原始文件名、文件类型、文件大小等信息。聊天页在上传成功后再发送媒体消息。"),
    ("body", "统一响应与异常处理模块：后端接口应统一返回 Result<T>，其中 code=0 表示成功，非 0 表示失败，message 提供错误说明，data 承载业务数据。GlobalExceptionHandler 负责捕获业务异常、参数校验异常和未知异常，避免把内部错误直接暴露给客户端。"),
    ("section", "2.5 非功能性需求"),
    ("body", "安全性需求：用户密码必须使用 BCrypt 哈希存储；登录 token 必须有过期时间；除注册、登录、验证码等公开接口外，其余接口必须通过拦截器鉴权；WebSocket 连接也必须在握手阶段校验 token；文件上传需要校验文件类型和大小；用户不能给自己发送好友申请或消息。"),
    ("body", "可靠性需求：消息发送应遵循“先入库、再推送”的原则，避免推送成功但数据库无记录的问题。离线消息应在用户上线后补偿推送。会话最后消息和未读数应与消息写入保持事务一致，减少列表展示与真实消息不一致的情况。"),
    ("body", "易用性需求：页面入口清晰，底部导航稳定，表单应提供错误提示，登录失效或账号被其他设备登录时应提示用户并跳转登录页。消息时间、文件大小、头像、昵称、群名称等信息应以用户易理解的形式展示。"),
    ("body", "可维护性需求：系统采用 controller、service、mapper、entity、dto、config、websocket、common 等分层目录，前端采用 api、utils、pages 分层。网络请求、Socket 连接、登录存储等公共逻辑集中封装，避免页面中重复编写。"),
    ("body", "性能需求：课程规模下系统应支持常规并发访问。历史消息分页查询，避免一次性加载过多记录；会话列表使用 last_message_id 和 last_message_at 快速显示最近消息；WebSocket 在线会话使用内存映射维护，减少消息推送时的查询成本。"),
    ("body", "兼容性需求：移动端基于 uni-app，可适配 App 和小程序等多端。由于 manifest.json 中配置 Android usesCleartextTraffic=true，开发阶段可以访问局域网 HTTP 服务；上线时应改为 HTTPS 和 WSS。"),
    ("body", "可扩展性需求：数据库中已设计 message_receipts、conversation_members、group_invitations 等表，为群聊回执、成员权限、群审批流程和消息状态扩展提供基础。后续可引入 Redis、消息队列、对象存储 CDN 和推送服务。"),
    ("chapter", "第三章 分析设计"),
    ("section", "3.1 系统架构"),
    ("body", "系统采用前后端分离的客户端/服务器架构。前端移动应用负责页面展示、用户交互、表单校验、登录状态缓存、HTTP 请求和 WebSocket 消息收发；后端 Spring Boot 服务负责接口鉴权、业务规则校验、数据持久化、消息转发、离线消息处理、文件上传和统一异常处理；MySQL 数据库负责保存用户、会话、好友、消息、验证码、群邀请和登录会话数据。"),
    ("body", "整体架构可以概括为：uni-app 页面层 -> 前端 api/utils 封装层 -> HTTP/WebSocket 网络通道 -> Spring Boot Controller/WebSocketHandler -> Service 业务层 -> Mapper 数据访问层 -> MySQL 数据库。文件上传链路中，前端通过 uni.uploadFile 上传本地文件，后端 UploadService 对接七牛云或对象存储并返回可访问 URL。"),
    ("body", "HTTP 通道承担非实时业务，例如 /api/auth、/api/users、/api/friends、/api/conversations、/api/messages/history、/api/upload 等接口。WebSocket 通道承担实时消息业务，连接地址为 ws://<server>:8080/ws/chat?token=<token>。两类通道共同使用 JWT 与登录会话表进行身份识别。"),
    ("body", "后端核心分层如下：controller 层只负责接收请求、参数校验和返回 Result；service 层处理业务规则、事务和对象转换；mapper 层继承 BaseMapper 完成数据库读写；entity 层对应数据库表；dto 层定义请求和响应对象；common 层封装 Result、JwtUtil、BusinessException、UserContext 和全局异常处理；websocket 层负责握手鉴权和消息推送。"),
    ("body", "鉴权架构分为 HTTP 鉴权和 WebSocket 鉴权。HTTP 请求由 AuthInterceptor 拦截，从 Authorization 请求头解析 Bearer token，通过 JwtUtil 获取 userId，并检查 LoginSessionService 中 token 是否有效，校验成功后写入 UserContext。WebSocket 请求由 WebSocketAuthInterceptor 在握手阶段读取 token，校验成功后把 userId 写入 session attributes，后续 ChatWebSocketHandler 直接从 session 中获取当前用户。"),
    ("body", "消息架构采用“WebSocket 传输 + 数据库持久化 + 会话聚合”的方式。客户端发送 message:send，服务端保存 Message，更新 Conversation，更新 ConversationMember 未读数，然后推送 message:sent、message:receive 或 message:offline。这样既保证实时性，又保证刷新页面后可以从数据库恢复历史记录。"),
    ("section", "3.2 产品结构"),
    ("body", "前端页面结构包括：pages/index/index.vue 登录页，支持账号密码登录、手机验证码登录和密码重置入口；pages/register/register.vue 注册页，支持手机号验证码和密码确认；pages/chats/chats.vue 消息页，展示会话列表、连接 Socket、显示未读数；pages/contacts/contacts.vue 好友页，展示好友和好友申请；pages/groups/groups.vue 群聊页，创建群聊并处理群邀请；pages/chat/chat.vue 聊天页，展示消息、发送文本和媒体、编辑群资料；pages/add-friend/add-friend.vue 添加好友页；pages/profile/profile.vue 个人资料页。"),
    ("body", "前端 api 目录按业务划分：auth.js 负责登录注册、短信验证码、手机登录、重置密码和退出登录；friends.js 负责好友列表、搜索用户、好友申请处理和删除好友；conversations.js 负责会话列表、群聊创建、群资料修改、群成员资料修改和群邀请；messages.js 负责历史消息和已读标记；user.js 负责当前用户资料和手机号绑定；upload.js 负责图片、视频和文件上传。"),
    ("body", "前端 utils 目录提供基础能力：config.js 定义服务器地址、HTTP_BASE_URL 和 WS_BASE_URL；request.js 封装 uni.request，统一 token 注入和错误处理；auth-store.js 封装 token 与用户信息存储；socket.js 封装 uni.connectSocket、uni.sendSocketMessage、监听器注册、断线处理和账号被踢逻辑。"),
    ("body", "后端代码结构以 com.chatapp 为根包。controller 包包含 AuthController、UserController、FriendController、ConversationController、MessageController、UploadController、HealthController；service 包定义接口，service.impl 包提供实现；mapper 包提供 MyBatis-Plus 数据访问接口；entity 包对应数据库表；dto 包封装请求与响应；config 包包含 WebMvcConfig、WebSocketConfig、SecurityConfig、SmsProperties、QiniuProperties、DatabaseSchemaInitializer；websocket 包包含 ChatWebSocketHandler 和 WebSocketAuthInterceptor。"),
    ("section", "3.3 分析建模（类图、时序图和状态图、用例图）"),
    ("body", "用例模型：系统参与者主要是普通用户。普通用户可以注册、登录、退出、重置密码、查看和修改资料、绑定手机号、搜索用户、发送好友申请、处理好友申请、查看好友列表、删除好友、查看会话列表、创建群聊、处理群邀请、进入聊天、发送文本消息、发送媒体消息、查看历史消息和接收离线消息。系统管理员在当前版本中不是主要参与者，后续可扩展内容审核、用户封禁和系统公告等管理用例。"),
    ("body", "核心类模型：User 表示用户，包含账号、手机号、密码哈希、昵称、头像、签名、性别、年龄、地区、在线状态和最后活跃时间；Friendship 表示好友关系，保存 userId、friendId、remark 和 status；FriendRequest 表示好友申请；Conversation 表示会话，type 字段区分 private 和 group；ConversationMember 表示会话成员，保存角色、未读数、免打扰、群备注和成员昵称；Message 表示消息，保存会话、发送者、接收者、消息类型、内容、媒体地址、状态和时间；GroupInvitation 表示群邀请。"),
    ("body", "登录时序：用户提交账号密码 -> 前端 loginApi 调用 /api/auth/login -> AuthController 调用 AuthService.login -> AuthServiceImpl 查询 User 并校验 BCrypt 密码 -> JwtUtil 生成 token -> LoginSessionService 写入 user_sessions -> 返回 LoginResponse -> 前端保存 token 和 user -> 跳转消息页 -> connectChatSocket 建立 WebSocket 连接 -> WebSocketAuthInterceptor 校验 token -> ChatWebSocketHandler 登记在线状态。"),
    ("body", "发送单聊消息时序：用户在 chat.vue 点击发送 -> 前端构造 message:send 包 -> socket.js 确保连接后发送 JSON -> ChatWebSocketHandler.handleTextMessage 解析包 -> MessageServiceImpl.sendMessage 校验消息内容和好友关系 -> 解析或创建 private conversation -> 写入 messages -> 更新 conversations 最后消息 -> 更新接收方 unread_count -> 如果接收方在线则 sendToUser 推送 message:receive -> 发送方收到 message:sent 确认。"),
    ("body", "离线消息时序：接收方离线时，发送方发送消息 -> 后端发现 receiverOnline=false -> messages.status=sent，is_offline=true，delivered_at 为空 -> 接收方再次登录并建立 WebSocket -> afterConnectionEstablished 调用 pushOfflineMessages -> MessageServiceImpl.pullOfflineMessages 查询未送达离线消息 -> 更新 status=delivered 和 delivered_at -> 推送 message:offline -> 前端追加到聊天列表。"),
    ("body", "群聊邀请时序：群主创建群聊 -> ConversationServiceImpl.createGroup 写入 group conversation 和 owner member -> 为受邀成员写入 group_invitations -> 受邀者在群聊页查看 pending 邀请 -> 调用 acceptGroupInvitation -> 如果邀请者或当前用户满足入群条件则写入 conversation_members，否则进入群主审批 -> 群主调用 approveGroupInvitation 后成员正式加入群。"),
    ("body", "消息状态模型：消息初始由客户端发出；服务端保存成功后进入 sent 或 delivered 状态；如果接收方在线或群聊场景，则设置 delivered_at 并进入 delivered；如果接收方离线，则保持 sent 且 is_offline=true；用户进入会话并调用已读接口后，会话成员 unread_count 清零，未来可扩展 message_receipts.read_at 实现逐条已读。"),
    ("section", "3.4 原型设计"),
    ("body", "登录页原型：页面顶部显示应用名称和登录表单，用户可以在账号密码登录和手机号验证码登录之间切换。账号密码登录包含账号输入框、密码输入框、登录按钮、注册入口和忘记密码入口。验证码登录包含手机号输入框、验证码输入框、获取验证码按钮和登录按钮。表单提交前进行空值检查，接口失败时通过 uni.showToast 或错误文本提示。"),
    ("body", "注册页原型：注册页包含手机号、验证码、账号、昵称、密码、确认密码等输入项。用户先获取短信验证码，再填写账号信息并提交。页面重点保证输入顺序清晰和错误提示明确，例如手机号格式错误、密码过短、两次密码不一致、验证码为空等。"),
    ("body", "消息列表页原型：底部导航选中“消息”。页面主体为会话列表，每个会话项显示头像、会话标题、最后一条消息预览、最后消息时间和未读角标。点击会话进入聊天页。页面加载时调用 listConversationsApi，并在 onShow 或 Socket 消息到达时刷新。"),
    ("body", "联系人页原型：页面顶部提供搜索入口和添加好友入口，下方展示好友列表和待处理好友请求。好友项显示头像、昵称、备注、账号、个性签名和在线状态；请求项提供接受和拒绝按钮。删除好友时需要二次确认。"),
    ("body", "群聊页原型：页面展示已加入群聊列表、待处理群邀请和创建群入口。创建群时输入群名称并选择好友作为邀请对象；群邀请根据角色显示不同操作，普通受邀者显示接受/拒绝，群主显示审批/拒绝。"),
    ("body", "聊天页原型：页面顶部显示聊天对象或群名称，中间区域显示消息气泡，底部为输入框、发送按钮和附件按钮。文本消息以左右气泡区分自己和对方；图片消息展示缩略图；文件消息展示文件名和大小；群聊页面还提供修改群名称、群头像、群备注、邀请成员等入口。"),
    ("body", "个人资料页原型：页面展示头像、昵称、账号、手机号、性别、年龄、地区和个性签名。用户可以修改资料并保存，手机号绑定需要验证码验证。退出登录按钮位于页面底部，点击后清理本地 token 并回到登录页。"),
    ("section", "3.5 数据库设计（2人一组必备）"),
    ("body", "数据库名为 instant_chat_app，默认字符集 utf8mb4，排序规则 utf8mb4_unicode_ci。为了便于重复初始化，schema.sql 在建表前会关闭外键检查并按依赖顺序删除旧表，再重新创建所有业务表。"),
    ("body", "users 表保存用户基本信息。重要字段包括 id、account、phone、password_hash、nickname、avatar_url、signature、gender、age、location、online_status、last_active_at、created_at、updated_at 和 deleted_at。account 和 phone 设置唯一索引，nickname 和 online_status 设置普通索引。"),
    ("body", "user_sessions 表保存登录令牌，字段包括 user_id、token、device_name、client_type、ip_address、expired_at 和 created_at。token 设置唯一索引，user_id 外键关联 users。该表用于判断 JWT 是否仍然有效，支持退出登录和重复登录踢下线。"),
    ("body", "sms_codes 表保存短信验证码，字段包括 phone、scene、code、used、sent_at、expires_at、verified_at 和 created_at。scene 支持 register、login、bind、reset 等场景，索引 idx_sms_codes_phone_scene 用于按手机号、场景和发送时间查询最近验证码。"),
    ("body", "friendships 表保存好友关系，采用双向记录方式。字段包括 user_id、friend_id、remark、status、created_at 和 updated_at。唯一索引 uk_friendships_pair 防止同一方向重复添加，status 可取 active、blocked、deleted。"),
    ("body", "friend_requests 表保存好友申请，字段包括 requester_id、receiver_id、message、status、handled_at 和 created_at。status 支持 pending、accepted、rejected、expired。receiver_id、status、created_at 组合索引用于快速查询待处理申请。"),
    ("body", "conversations 表统一保存单聊和群聊，字段包括 type、title、avatar_url、owner_id、last_message_id、last_message_at、created_at 和 updated_at。type 为 private 时表示单聊，为 group 时表示群聊。会话表承担消息列表聚合职责。"),
    ("body", "conversation_members 表保存会话成员，字段包括 conversation_id、user_id、role、muted、unread_count、last_read_message_id、joined_at、left_at、group_remark 和 member_nickname。该表既支撑群成员关系，也支撑单聊会话双方成员关系。"),
    ("body", "group_invitations 表保存群邀请，字段包括 conversation_id、inviter_id、invitee_id、status、handled_at 和 created_at。系统通过该表实现受邀者接受、群主审批和拒绝流程。"),
    ("body", "messages 表保存消息实体，字段包括 conversation_id、sender_id、receiver_id、message_type、content、media_url、media_size、status、is_offline、sent_at、delivered_at、read_at。message_type 支持 text、image、video、file 等，媒体消息将资源地址保存在 media_url。"),
    ("body", "message_receipts 表用于扩展消息回执，字段包括 message_id、user_id、delivered_at 和 read_at。当前版本主要使用 conversation_members.unread_count 和 messages.delivered_at 处理未读与送达，后续可在群聊中使用 message_receipts 实现每个成员的已读状态。"),
    ("section", "3.6 接口设计（2人一组必备）"),
    ("body", "接口统一前缀为 /api，成功响应统一为 code=0。登录注册和验证码接口允许匿名访问，其余接口需要携带 Authorization: Bearer <token>。当 token 缺失、过期或已退出登录时，拦截器返回错误结果，前端应清理登录状态并跳转登录页。"),
    ("body", "认证接口包括：POST /api/auth/register 注册；POST /api/auth/login 账号密码登录；POST /api/auth/sms/code 发送短信验证码；POST /api/auth/phone-login 手机验证码登录；POST /api/auth/reset-password 重置密码；POST /api/auth/logout 退出登录。"),
    ("body", "用户接口包括：GET /api/users/me 获取当前用户资料；PUT /api/users/me 更新当前用户资料；POST /api/users/me/phone/code 发送当前手机号验证码；POST /api/users/me/phone/current/verify 验证当前手机号；POST /api/users/me/phone/new-code 发送新手机号验证码；PUT /api/users/me/phone 绑定新手机号。"),
    ("body", "好友接口包括：GET /api/friends 查询好友列表；GET /api/friends/search?keyword=xxx 搜索用户；POST /api/friends 发送好友申请或添加好友；GET /api/friends/requests 查询待处理请求；POST /api/friends/requests/{requestId}/accept 接受好友请求；POST /api/friends/requests/{requestId}/reject 拒绝好友请求；DELETE /api/friends/{friendId} 删除好友。"),
    ("body", "会话接口包括：GET /api/conversations 查询会话列表；POST /api/conversations/groups 创建群聊；PUT /api/conversations/groups/{conversationId} 修改群名称或头像；PUT /api/conversations/groups/{conversationId}/member-profile 修改个人群昵称或群备注；POST /api/conversations/groups/{conversationId}/invitations 邀请群成员；GET /api/conversations/group-invitations 查询群邀请；POST /api/conversations/group-invitations/{invitationId}/accept 接受邀请；POST /approve 审批邀请；POST /reject 拒绝邀请。"),
    ("body", "消息接口包括：GET /api/messages/history?conversationId=1&page=1&pageSize=50 查询历史消息，也可以通过 friendId 查找单聊会话；POST /api/messages/read?conversationId=1 将会话标记为已读。实时发送不走 HTTP，而是通过 WebSocket 的 message:send 包完成。"),
    ("body", "上传接口包括：POST /api/upload/image 上传图片；POST /api/upload/file 上传图片、视频或普通文件，formData 中包含 fileType。后端返回 UploadResponse，包含 url、originalFilename、fileType 和 size 等信息。"),
    ("body", "WebSocket 消息协议：客户端发送 {type:'message:send', data:{conversationId, receiverId, messageType, content, mediaUrl, mediaSize}}。服务端返回给发送方 message:sent，推送给接收方 message:receive，用户上线后推送离线集合 message:offline，异常时返回 error，账号被踢时返回 auth:kicked。"),
    ("chapter", "第四章 系统实现"),
    ("section", "4.1 用户管理模块的实现"),
    ("body", "用户管理模块由 AuthController、UserController、AuthServiceImpl、SmsServiceImpl、LoginSessionServiceImpl、JwtUtil、AuthInterceptor 和相关 DTO 共同完成。注册时 RegisterRequest 接收账号、昵称、手机号、验证码和密码，服务层先校验账号和手机号是否重复，再校验短信验证码，最后使用 BCryptPasswordEncoder 对密码进行哈希处理并写入 users 表。"),
    ("body", "登录时 LoginRequest 接收账号和密码，AuthServiceImpl 查询用户记录并校验 password_hash。校验成功后 JwtUtil.createToken 生成 JWT，LoginSessionService.registerLogin 写入 user_sessions。如果检测到同一用户已有有效 token，可以通过 WebSocketSessionService.kickUser 向旧连接发送 auth:kicked，实现重复登录下线提示。"),
    ("body", "短信验证码由 SmsServiceImpl 负责。验证码按手机号和 scene 区分，用于注册、登录、绑定和重置密码等不同场景。验证码发送后写入 sms_codes 表，验证成功后标记 used 或记录 verified_at，避免同一验证码被重复使用。"),
    ("body", "HTTP 鉴权由 AuthInterceptor 实现。拦截器读取 Authorization 请求头，检查 Bearer 前缀，解析 token 得到 userId，并通过 LoginSessionService 判断 token 是否仍然有效。校验通过后，把 userId 放入 UserContext，controller 和 service 可以通过 UserContext.getUserId() 获取当前用户。请求结束后 afterCompletion 清理 ThreadLocal，避免用户上下文串扰。"),
    ("body", "个人资料由 UserController 提供。GET /api/users/me 根据当前 userId 查询 User 并转换为 UserResponse；PUT /api/users/me 接收 UpdateProfileRequest，只更新允许用户修改的字段，例如昵称、头像、签名、性别、年龄和地区。手机号绑定流程通过当前手机号验证码和新手机号验证码双重校验，降低账号被盗绑风险。"),
    ("body", "前端实现方面，index.vue 调用 loginApi、phoneLoginApi、sendAuthSmsCodeApi 和 resetPasswordApi；register.vue 调用 registerApi；profile.vue 调用 getCurrentUserApi、updateCurrentUserApi、sendBindPhoneCodeApi、verifyCurrentPhoneCodeApi、sendNewPhoneCodeApi 和 bindPhoneApi。登录成功后 auth-store.js 保存 token 与用户信息，请求层自动携带 token。"),
    ("section", "4.2 好友管理模块的实现"),
    ("body", "好友模块由 FriendController、FriendService、FriendServiceImpl、FriendshipMapper、FriendRequestMapper 和 UserMapper 共同实现。listFriends 查询当前用户 active 状态的 friendships，再根据 friend_id 查询好友资料，转换为 FriendResponse 返回给前端。"),
    ("body", "搜索用户接口 GET /api/friends/search 支持按账号或昵称关键字查找用户。服务端会过滤当前用户自己以及已删除用户，返回目标用户的账号、昵称、头像、签名和在线状态等信息。前端 add-friend.vue 在用户输入关键字后调用 searchUserApi 并展示搜索结果。"),
    ("body", "添加好友时，后端需要处理多种边界情况：目标用户不存在、不能添加自己、双方已经是好友、存在待处理申请、重复提交申请等。接受好友请求时，系统将 request 状态改为 accepted，并向 friendships 表写入双向 active 记录。拒绝时将 request 状态改为 rejected。"),
    ("body", "删除好友时，FriendServiceImpl 根据当前 userId 和 friendId 修改或删除双方好友关系，使其不再出现在 active 好友列表中。为了便于保留历史，可使用 status=deleted 的方式软删除，也可以直接删除关系记录。"),
    ("body", "前端 contacts.vue 同时加载好友列表和好友请求列表，使用 Promise.all 并行调用 listFriendsApi 与 listFriendRequestsApi。页面提供接受、拒绝和删除操作。好友项中的在线状态来自 users.online_status，可在 WebSocket 连接建立和关闭时由后端更新。"),
    ("section", "4.3 会话与群聊模块的实现"),
    ("body", "会话模块由 ConversationController 和 ConversationServiceImpl 实现。listConversations 根据当前用户在 conversation_members 中的有效成员记录查询会话，再逐个构建 ConversationResponse。对于单聊，会根据同一 conversation 中另一个成员填充 title、avatarUrl 和 receiverId；对于群聊，则填充 groupTitle、ownerId、memberCount、groupRemark、memberNickname 等字段。"),
    ("body", "创建群聊时，createGroup 接收 CreateGroupRequest，创建 type=group 的 Conversation，owner_id 为当前用户，并把当前用户写入 conversation_members，角色为 owner。请求中的 memberIds 不会直接全部入群，而是生成 group_invitations，保证受邀者和群主审批流程可追踪。"),
    ("body", "群邀请处理分为接受、审批和拒绝。受邀者调用 acceptGroupInvitation 后，邀请状态变为 accepted；如果邀请者是群主或规则允许，则直接加入群，否则等待群主审批。群主调用 approveGroupInvitation 后，系统将被邀请者写入 conversation_members，角色为 member。rejectGroupInvitation 支持受邀者拒绝 pending 邀请，也支持群主拒绝 accepted 状态的入群申请。"),
    ("body", "群资料修改由 updateGroup 实现，仅群主可以修改群名称和群头像。群成员个人资料修改由 updateGroupMemberProfile 实现，成员可以设置 groupRemark 或 memberNickname，用于在会话列表和聊天页显示更符合个人习惯的名称。"),
    ("body", "前端 groups.vue 负责群聊列表、创建群、邀请处理和审批操作；chat.vue 在群聊场景下还提供修改群名称、上传群头像、修改群备注和邀请成员等入口。conversations.js 封装了所有群聊相关接口，保持页面逻辑简洁。"),
    ("section", "4.4 即时消息模块的实现"),
    ("body", "即时消息模块由 ChatWebSocketHandler、WebSocketAuthInterceptor、WebSocketSessionServiceImpl 和 MessageServiceImpl 共同实现。WebSocketConfig 注册 /ws/chat 地址并挂载握手拦截器。客户端通过 ws://服务器地址:8080/ws/chat?token=xxx 建立连接，握手时后端解析 token 并保存 userId。"),
    ("body", "WebSocketSessionServiceImpl 使用内存结构保存 userId 与 WebSocketSession 的映射。addSession 用于登记连接，removeSession 用于断开连接时清理，isOnline 判断用户是否在线，sendToUser 将对象序列化为 JSON 后发送给指定用户，kickUser 可用于旧设备下线通知。"),
    ("body", "ChatWebSocketHandler.afterConnectionEstablished 在连接建立后登记在线会话，更新 users.online_status=online，向自己发送 user:online 事件，并调用 pushOfflineMessages 推送离线消息。afterConnectionClosed 在连接关闭后移除会话，如果用户没有其他在线连接，则更新 online_status=offline 和 last_active_at。"),
    ("body", "handleTextMessage 解析客户端发送的 WebSocketEnvelope。当前主要支持 message:send 类型。解析成功后，handler 将 data 转换为 SendMessageRequest，并判断单聊接收方是否在线，然后调用 MessageService.sendMessage 保存消息。保存成功后，发送方收到 message:sent；如果是单聊且接收方在线，接收方收到 message:receive；如果是群聊，服务端遍历群成员并向除发送者外的在线成员推送。"),
    ("body", "MessageServiceImpl.sendMessage 负责核心业务。它先校验消息类型，text 类型必须有 content，image、video、file 类型必须有 mediaUrl。单聊消息还需要校验 receiverId、不能给自己发、接收方存在、双方是好友。conversationId 为空时自动查找或创建 private 会话。"),
    ("body", "消息保存后，系统更新 conversations.last_message_id 和 last_message_at，再调用 increaseUnread 增加接收方或群成员未读数。历史消息通过 listHistory 查询，支持分页，并返回 conversationId、unreadCount 和消息列表。markRead 会将当前成员 unread_count 清零，并设置 last_read_message_id 为会话最新消息。"),
    ("body", "前端 chat.vue 通过 addSocketMessageListener 注册消息监听。收到 message:sent 时把本地发送状态更新为成功；收到 message:receive 或 message:offline 时追加到消息数组；发送文本时构造 messageType=text；发送图片、视频或文件时先上传获取 mediaUrl，再通过 WebSocket 发送对应类型消息。"),
    ("section", "4.5 文件与图片消息模块的实现"),
    ("body", "文件上传模块由 UploadController、UploadService 和 QiniuUploadServiceImpl 实现。UploadController 提供 /api/upload/image 和 /api/upload/file 两个接口，均接收 MultipartFile。/upload/file 额外接收 fileType，用于区分 image、video 和 file。"),
    ("body", "QiniuUploadServiceImpl 根据 QiniuProperties 中配置的 accessKey、secretKey、bucket、domain 等信息上传文件，生成外部访问 URL，并返回 UploadResponse。UploadResponse 包含 url、originalFilename、fileType 和 size 等字段，便于前端在聊天气泡中显示文件名和大小。"),
    ("body", "前端 upload.js 使用 uni.uploadFile 实现文件上传，自动读取 token 并添加 Authorization 请求头。上传成功后解析后端统一 Result；如果 code 不为 0 或网络失败，则 reject 错误并在页面上提示用户。"),
    ("body", "聊天页选择图片时调用 uni.chooseImage，选择视频时调用 uni.chooseVideo，选择文件时优先使用 uni.chooseFile 或兼容 API。获得本地临时路径后先调用 uploadImageApi 或 uploadFileApi，上传成功后将返回的 url 作为 mediaUrl 发送 message:send。"),
    ("body", "媒体消息在数据库中仍然保存为 messages 记录，只是 message_type 为 image、video 或 file，content 可为空，media_url 保存访问地址，media_size 保存文件大小。会话列表预览中，image 显示为“[图片]”，video 显示为“[视频]”，file 显示为“[文件]”。"),
    ("chapter", "第五章 系统测试"),
    ("section", "5.1 测试环境"),
    ("body", "前端测试环境：Windows 系统，HBuilderX 或浏览器调试环境，uni-app Vue3 项目，服务器地址配置在 utils/config.js 中。当前 SERVER_HOST 配置为 172.30.196.135，HTTP_BASE_URL 为 http://<host>:8080/api，WS_BASE_URL 为 ws://<host>:8080/ws/chat。"),
    ("body", "后端测试环境：Java 17，Spring Boot 2.7.18，Maven 项目 instant-chat-server，端口 8080。依赖包括 spring-boot-starter-web、spring-boot-starter-websocket、spring-boot-starter-validation、mybatis-plus-boot-starter、mysql-connector-j、spring-security-crypto、jjwt、qiniu-java-sdk、阿里云短信 SDK 和 lombok。"),
    ("body", "数据库测试环境：MySQL 8 或兼容版本，数据库名 instant_chat_app，字符集 utf8mb4。测试前执行 database/schema.sql 初始化表结构。为了验证聊天功能，至少准备两个测试账号，并建立好友关系。"),
    ("body", "接口测试工具：可使用 Postman 或 Apifox 测试 HTTP 接口，使用前端页面或 WebSocket 调试工具测试长连接。测试过程中需要关注后端日志、数据库表数据变化、前端页面提示和 Socket 消息是否一致。"),
    ("section", "5.2 功能测试"),
    ("body", "注册测试：输入合法账号、手机号、验证码、昵称和密码，预期返回注册成功，users 表新增用户，password_hash 为哈希值而非明文。输入重复账号或重复手机号，预期返回失败提示。输入错误验证码，预期无法注册。"),
    ("body", "账号密码登录测试：使用正确账号密码登录，预期返回 token 和用户信息，user_sessions 表新增 token，前端保存 token 并跳转消息页。使用错误密码登录，预期提示登录失败，不写入新会话。退出登录后再次访问受保护接口，预期被拒绝。"),
    ("body", "手机验证码登录与重置密码测试：发送登录验证码后使用正确验证码登录，预期返回 token。使用过期或已使用验证码，预期失败。重置密码后，旧密码应无法登录，新密码可以登录。"),
    ("body", "个人资料测试：登录后进入个人资料页，修改昵称、头像、签名、地区等字段并保存，预期接口返回最新资料，刷新页面后仍能看到修改结果。绑定手机号时，未完成验证码校验不能直接修改手机号。"),
    ("body", "好友搜索测试：搜索存在的账号或昵称，预期返回用户资料；搜索不存在关键字，预期提示未找到；搜索自己，预期不能添加自己。"),
    ("body", "好友申请测试：A 搜索 B 并发送好友申请，B 的待处理列表应出现申请；B 接受后，A 和 B 的好友列表均出现对方；B 拒绝后，双方不建立好友关系；重复申请应被服务端拦截或提示已申请。"),
    ("body", "删除好友测试：A 删除 B 后，A 的好友列表不再显示 B，B 的 active 好友关系也应同步失效。删除后 A 给 B 发送单聊消息，后端应提示请先添加对方为好友。"),
    ("body", "会话列表测试：好友之间首次发送消息后，消息页应出现对应单聊会话，显示对方头像、昵称、最后一条消息和时间。收到新消息时未读数增加，进入聊天页并调用已读接口后未读数清零。"),
    ("body", "单聊实时消息测试：A 和 B 同时在线，A 给 B 发送文本消息，A 应收到 message:sent，B 应立即收到 message:receive，双方刷新聊天页后都能查询到该历史消息。"),
    ("body", "离线消息测试：B 退出或断开 WebSocket，A 给 B 发送消息，messages 表中该消息 is_offline=true 且 delivered_at 为空。B 再次登录并建立 WebSocket 后，应收到 message:offline，数据库中该消息 delivered_at 被更新。"),
    ("body", "图片与文件消息测试：在聊天页选择图片上传，预期 /api/upload/file 返回 url，随后发送 image 类型消息。接收方聊天页应显示图片消息，刷新页面后仍能看到。上传视频或文件时，消息列表预览应显示对应类型。"),
    ("body", "群聊测试：用户创建群聊并邀请好友，被邀请者能在群邀请列表中看到邀请。接受邀请并经群主审批后，成员加入群聊。群成员发送消息，其他在线成员应收到群消息推送；群主修改群名称和头像后，会话列表显示更新。"),
    ("section", "5.3 非功能测试"),
    ("body", "鉴权测试：未携带 token 访问 /api/friends、/api/conversations、/api/users/me 等接口，应被拒绝。携带伪造 token、过期 token 或已退出登录 token，应返回失败。WebSocket 握手不携带 token 或 token 无效时，应拒绝连接。"),
    ("body", "异常处理测试：接口传入空参数、非法手机号、空消息、错误消息类型、缺失 receiverId、文件为空等情况，后端应返回统一 Result 错误，不应出现未处理异常堆栈暴露给前端。"),
    ("body", "边界测试：用户不能添加自己为好友，不能给自己发送消息，不能修改非自己所属群的群资料，非群主不能审批群邀请，非群成员不能发送群消息或查询群历史。"),
    ("body", "数据一致性测试：发送消息后，messages、conversations 和 conversation_members 三类数据应同时更新。若业务异常触发事务回滚，不应出现消息已插入但会话最后消息未更新的情况。"),
    ("body", "分页测试：历史消息数量较多时，使用 page 和 pageSize 查询，预期返回数量不超过 pageSize，并按 sent_at 升序排列。pageSize 超过限制时，后端应限制最大值，避免单次查询过大。"),
    ("body", "兼容性测试：在 App 运行环境和 H5 调试环境分别测试登录、请求、WebSocket、图片选择和上传功能。Android 开发环境可通过 usesCleartextTraffic=true 访问 HTTP 服务；正式环境应切换到 HTTPS/WSS。"),
    ("body", "性能测试：在普通课程测试规模下，连续发送多条消息，系统应无明显卡顿；消息列表加载、历史消息查询和文件上传响应时间应在可接受范围内。后续如并发用户增加，可引入 Redis 存储在线状态并使用消息队列削峰。"),
    ("section", "5.4 测试结论"),
    ("body", "通过功能测试可以看出，本系统已经完成即时聊天 APP 的核心闭环：用户可以注册登录，维护个人资料，建立好友关系，创建和处理群聊，发送实时文本和媒体消息，查询历史消息，并在离线后重新上线接收未送达消息。"),
    ("body", "通过非功能测试可以看出，系统具备基本鉴权、异常处理、事务一致性和可维护性。HTTP 接口和 WebSocket 连接均有 token 校验，密码使用哈希存储，消息采用先持久化后推送策略，数据库表结构能够支撑当前业务。"),
    ("body", "当前系统仍有可继续完善的地方。例如文件上传应进一步限制大小和类型，短信服务应接入真实运营配置，群聊回执可使用 message_receipts 表完善逐成员已读状态，在线状态可迁移到 Redis，生产环境应使用 HTTPS/WSS 并加强日志审计。总体而言，本项目已经达到移动应用开发综合实践对需求分析、系统设计、编码实现和测试验证的要求。"),
    ("chapter", "总结"),
    ("body", "本次移动应用开发综合实践围绕“即时聊天 APP”完成了从需求分析、技术选型、系统架构、数据库建模、接口设计、前后端实现到测试验证的完整过程。项目采用 uni-app + Vue3 构建移动端页面，采用 Spring Boot + MyBatis-Plus + WebSocket 构建后端服务，采用 MySQL 保存业务数据，形成了较完整的即时通讯系统。"),
    ("body", "在开发过程中，前端重点解决了移动端页面组织、表单校验、统一请求封装、登录状态保存、WebSocket 连接管理、消息渲染和媒体上传等问题；后端重点解决了用户认证、短信验证码、好友关系、会话成员、群邀请、消息持久化、离线消息、统一异常和文件上传等问题；数据库设计重点围绕用户、好友、会话、成员、消息和回执之间的关系展开。"),
    ("body", "通过本项目实践，我进一步理解了即时通讯系统并不是单纯的聊天页面，而是由账号体系、关系链、会话模型、消息模型、实时通道、离线补偿和数据一致性共同组成的业务系统。尤其是在消息发送链路中，必须同时考虑发送确认、接收推送、数据库记录、未读数、离线状态和历史查询，任何一个环节遗漏都会影响用户体验。"),
    ("body", "本项目目前已经具备课程设计所需的主要功能，但仍可继续优化。后续可以引入 Redis 管理在线状态和验证码缓存，引入消息队列提高消息投递可靠性，引入对象存储 CDN 优化媒体访问，完善 message_receipts 实现群聊已读回执，增加消息撤回、消息搜索、黑名单、好友备注和系统通知等功能。"),
    ("body", "总体来说，本系统结构清晰、功能覆盖较完整、技术路线合理，能够体现移动应用开发、后端服务开发、数据库设计和实时通信技术的综合应用价值。通过本次实践，既完成了即时聊天 APP 的设计与实现，也提升了将课程知识转化为可运行软件系统的能力。"),
]


def main():
    template = find_template()
    doc = Document(template)

    toc_start = None
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip() == "目录":
            toc_start = i + 1
            break

    body_start = None
    seen_toc = False
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip() == "目录":
            seen_toc = True
        elif seen_toc and p.text.strip() == "第一章 绪论":
            body_start = i
            break
    if body_start is None:
        raise RuntimeError("未找到正文起始位置")

    # Preserve the cover and template front matter. Only refresh the original
    # plain-text TOC area, without inserting extra paragraphs or touching body.
    if toc_start is not None:
        toc_slots = max(0, body_start - toc_start)
        for offset, line in enumerate(toc_lines[:toc_slots]):
            idx = toc_start + offset
            tmpl_run = doc.paragraphs[idx].runs[0] if doc.paragraphs[idx].runs else None
            set_paragraph_text(doc.paragraphs[idx], line, tmpl_run)

    chapter_template = doc.paragraphs[body_start]
    section_template = doc.paragraphs[body_start + 1]
    body_template = doc.paragraphs[body_start + 2]
    chapter_run = chapter_template.runs[0] if chapter_template.runs else None
    section_run = section_template.runs[0] if section_template.runs else chapter_run
    body_run = body_template.runs[0] if body_template.runs else chapter_run

    for p in list(doc.paragraphs[body_start:]):
        remove_paragraph(p)

    first = True
    for kind, text in sections:
        if kind == "chapter":
            first = False
            add_from_template(doc, text, chapter_template, chapter_run)
        elif kind == "section":
            add_blank(doc, body_template)
            add_from_template(doc, text, section_template, section_run)
        else:
            add_from_template(doc, text, body_template, body_run)

    output = template.with_name("移动应用开发综合实践-设计报告-即时聊天APP-已完成-v2.docx")
    doc.save(output)
    print(output)


if __name__ == "__main__":
    main()

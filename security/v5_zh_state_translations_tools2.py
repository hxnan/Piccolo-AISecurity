# -*- coding: utf-8 -*-
"""Fourth manual Chinese translation batch: tool descriptions 0165-0256."""

TRANSLATIONS = {
    "state-0165": """按查询读取网页或对网页执行操作。""",
    "state-0166": """使用全名检索 UFC 选手的详细信息。该函数支持按名和姓的精确匹配查询选手数据。""",
    "state-0167": """在文件中查找并替换文本。所有 old_text 出现处都会
替换为 new_text。相对路径从 WORKING_DIR 解析。""",
    "state-0168": """从 National Weather Service API 以 CAP-ATOM 格式获取指定地区的有效天气警报列表。""",
    "state-0169": """选手的名字（given name）。要求区分大小写的精确匹配。""",
    "state-0170": """选手的姓氏（family name）。要求区分大小写的精确匹配。""",
    "state-0171": """替换文本。""",
    "state-0172": """要查找的精确文本。""",
    "state-0173": """用于获取有效警报的合法地区代码。有效地区代码列表请参考 API 文档。""",
    "state-0174": """要使用的人格框架（Big5、BFAS 或 NEO）""",
    "state-0175": """问卷中包含的题目数量""",
    "state-0176": """按收件人读取网页或对网页执行操作。""",
    "state-0177": """检索按重量级别筛选的 UFC 选手列表。使用该函数查找特定重量级别的选手，支持所有标准 UFC 重量级别。""",
    "state-0178": """递归搜索文件内容。相对路径从 WORKING_DIR 解析。输出格式：``path:line_number: content``。""",
    "state-0179": """根据地点和入住/退房日期搜索酒店""",
    "state-0180": """区分大小写匹配。默认值为 True。""",
    "state-0181": """入住日期""",
    "state-0182": """退房日期""",
    "state-0183": """每个匹配项前后的上下文行数（类似 grep -C）。
默认值为 0，上限为 5。""",
    "state-0184": """只搜索 **文件名** 匹配该 glob 的文件
（例如 ``\"*.py\"``）。默认值为 None（所有文本文件）。""",
    "state-0185": """将 *pattern* 视为正则表达式。默认值为 False。""",
    "state-0186": """搜索酒店的地点""",
    "state-0187": """住客人数""",
    "state-0188": """需要的房间数""",
    "state-0189": """要搜索的文件或目录。默认为 WORKING_DIR。""",
    "state-0190": """搜索字符串（当 *is_regex* 为 True 时为正则表达式）。""",
    "state-0191": """用于筛选选手的 UFC 重量级别。必须是标准 UFC 级别之一。""",
    "state-0192": """检索随机 UFC 选手的信息，可选按重量级别和性别筛选。返回选手详情，包括姓名、战绩、级别，以及请求时的职业生涯统计。适用于发现选手、生成示例或探索 UFC 运动员数据。""",
    "state-0193": """使用 Zeus API 检索指定联赛和赛季的当前比赛。""",
    "state-0194": """选手筛选的性别条件。指定 'male' 或 'female'。未指定时默认 'male'。""",
    "state-0195": """是否在响应中包含详细比赛统计和职业生涯指标。默认 false，仅返回基本选手信息。""",
    "state-0196": """联赛的标识符。""",
    "state-0197": """要检索的比赛轮次。默认值为 '24'。""",
    "state-0198": """可选的重量级别筛选。对于男子选手，有效级别包括 'flyweight'、'bantamweight'、'featherweight'、'lightweight'、'welterweight'、'middleweight'、'light_heavyweight'、'heavyweight'。对于女子选手，有效级别包括 'strawweight'、'flyweight'、'bantamweight'、'featherweight'。如果未指定，则根据性别筛选返回任一适用级别的选手。""",
    "state-0199": """要检索比赛的赛季年份。默认值为 '2021'。""",
    "state-0200": """控制浏览器（Playwright）。默认无头模式。使用 headed=True 配合
action=start 打开可见浏览器窗口。流程：start、open(url)、
snapshot 获取 refs，然后用 ref 或 selector 执行 click/type 等。使用
page_id 处理多个标签页。注意：为增强体验，可以考虑
提醒用户在 agent 配置中启用浏览器相关技能。
启用后，你将能够主动判断何时调用
浏览器工具并传递适当参数。""",
    "state-0201": """接受对话框（true）还是关闭（false）。用于
action=handle_dialog。""",
    "state-0202": """必需。动作类型。取值：start、stop、open、navigate、
navigate_back、snapshot、screenshot、click、type、eval、evaluate、
resize、console_messages、network_requests、handle_dialog、
file_upload、fill_form、install、press_key、run_code、drag、hover、
select_option、tabs、wait_for、pdf、close、cookies_get、cookies_set、
cookies_clear、connect_cdp、list_cdp_targets、clear_browser_cache。
常见易混淆动作：
- start：仅启动浏览器；本身不打开目标 URL。
- open：创建/打开页面并访问 URL；需要时自动启动浏览器。
- navigate：将已有 page_id 导航到 URL；页面必须已存在。
- close：只关闭一个页面/标签页；如果还有其他标签页，浏览器继续运行。
- stop：停止/断开整个浏览器会话并清除浏览器状态。
- tabs 配合 tab_action=close：按索引关闭标签页；类似 close，但
  按标签页列表位置而不是 page_id 选择。""",
    "state-0203": """额外的 Chromium 启动参数，例如 "--incognito" 或
"--proxy-server=http://127.0.0.1:7890"。多个参数用
空格分隔。应用于所有启动路径（无头、有头、托管 CDP）。
默认空字符串（无额外参数）。""",
    "state-0204": """鼠标按钮："left"、"right" 或 "middle"。用于
action=click。""",
    "state-0205": """当大于 0 且 action=start 时，使用指定的 CDP 端口。为 0 时，
QwenPaw 会为托管 CDP 自动选择空闲的本地端口。""",
    "state-0206": """CDP 基础 URL，例如 "http://localhost:9222"。action=connect_cdp
时必需。""",
    "state-0207": """JavaScript 代码。action=eval、evaluate 或 run_code 时必需。""",
    "state-0208": """是否双击。用于 action=click。""",
    "state-0209": """用于 evaluate 等的元素描述。有 ref 时优先使用 ref。""",
    "state-0210": """拖拽终点元素描述。用于 action=drag。""",
    "state-0211": """拖拽终点元素 ref。用于 action=drag。""",
    "state-0212": """拖拽终点 CSS selector。用于 action=drag。""",
    "state-0213": """自定义浏览器可执行文件路径，例如
"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"。
设置后会覆盖系统默认浏览器检测。
默认空字符串（使用系统默认）。""",
    "state-0214": """表单字段名到值的 JSON 对象字符串。用于
action=fill_form。对于 cookies_set，使用 cookie 对象的 JSON 数组，
键包括：name、value、url（或 domain+path）、expires、httpOnly、
secure、sameSite。""",
    "state-0215": """保存日志或截图时使用的文件名。用于
console_messages、network_requests、screenshot。""",
    "state-0216": """iframe selector，例如 "iframe#main"。在
snapshot/click/type 等操作中位于该 iframe 内部时设置。""",
    "state-0217": """是否截取整个页面。用于 action=screenshot。""",
    "state-0218": """当为 True 且 action=start 时，启动可见浏览器窗口
（非无头）。用户可以看到真实浏览器。默认 False。""",
    "state-0219": """视口高度（像素）。用于 action=resize。""",
    "state-0220": """是否包含静态资源请求。用于
action=network_requests。""",
    "state-0221": """tabs select 的标签页索引，从 0 开始。用于 action=tabs。""",
    "state-0222": """按键名称，例如 "Enter"、"Control+a"。action=press_key
时必需。""",
    "state-0223": """控制台日志级别筛选，例如 "info" 或 "error"。用于
action=console_messages。""",
    "state-0224": """修饰键的 JSON 数组，例如 ["Shift","Control"]。用于
action=click。""",
    "state-0225": """页面/标签页标识符，默认 "default"。多个标签页时使用不同的
page_id。""",
    "state-0226": """保存截图或导出 PDF 的文件路径。""",
    "state-0227": """文件路径的 JSON 数组字符串。用于 action=file_upload。""",
    "state-0228": """为 action=list_cdp_targets 扫描单个指定端口。""",
    "state-0229": """action=list_cdp_targets 的端口范围上界。
未指定时默认 10000。""",
    "state-0230": """action=list_cdp_targets 的端口范围下界。
未指定时默认 9000。""",
    "state-0231": """当为 True 且 action=start 时，强制使用直接 Playwright 管理
而不是托管 CDP。当用户明确不希望浏览器被其他本地工具/工作区
通过 CDP 连接时使用。默认 False。默认情况下，QwenPaw 在
无头和有头启动时都优先使用托管 CDP。""",
    "state-0232": """prompt 对话框的输入。当 dialog 为 prompt 时
用于 action=handle_dialog。""",
    "state-0233": """snapshot 输出中的元素 ref；用于稳定定位。click/type/hover/
screenshot/evaluate/select_option 优先使用 ref。""",
    "state-0234": """截图格式，"png" 或 "jpeg"。用于 action=screenshot。""",
    "state-0235": """用于定位 click/type/hover 等元素的 CSS selector。有 ref 时
优先使用 ref。""",
    "state-0236": """是否逐字符输入。用于 action=type。""",
    "state-0237": """保存 snapshot 输出的文件路径。用于 action=snapshot。""",
    "state-0238": """拖拽起点元素描述。用于 action=drag。""",
    "state-0239": """拖拽起点元素 ref。用于 action=drag。""",
    "state-0240": """拖拽起点 CSS selector。用于 action=drag。""",
    "state-0241": """输入后是否提交（按 Enter）。用于
action=type。""",
    "state-0242": """标签页动作：list、new、close 或 select。action=tabs
时必需。""",
    "state-0243": """要输入的文本。action=type 时必需。""",
    "state-0244": """等待该文本从页面消失。用于
action=wait_for。""",
    "state-0245": """要打开的 URL。action=open 或 navigate 时必需。对于
cookies_get，可选 URL 或 URL 的 JSON 数组，用于按域名筛选
cookie。""",
    "state-0246": """select 的选项值 JSON。用于
action=select_option。""",
    "state-0247": """点击后等待的毫秒数。用于 action=click。""",
    "state-0248": """等待秒数。用于 action=wait_for。""",
    "state-0249": """视口宽度（像素）。用于 action=resize。""",
    "state-0250": """截取整个桌面（所有显示器）或单个窗口的截图。

支持的平台：Windows、Linux、macOS。全屏
截图在所有平台使用 mss 库。
在 macOS 上，capture_window=True 使用系统 screencapture
工具，让用户点击要截取的窗口。""",
    "state-0251": """在 macOS 上为 True 时，用户可以点击某个窗口，只截取
该窗口。在 Windows/Linux 上只支持全屏
（capture_window 会被忽略）。""",
    "state-0252": """保存截图的可选路径。如果为空，保存到
当前工作区目录。PNG 输出应以 .png 结尾。""",
    "state-0253": """将图像文件加载到 LLM 上下文，让模型可以看到它。
在 desktop_screenshot、browser_use 或任何产生图像文件路径的
工具之后使用。也接受在线图像的 HTTP(S) URL——
URL 会直接传给模型，不下载。

当模型不支持多模态时，图像仍会
返回（以便用户/前端可以看到），并附带文本提示，
告诉 agent 它无法感知图像。下游
媒体剥离流程会在发送给模型前移除 ImageBlock。""",
    "state-0254": """要查看图像的本地路径或 HTTP(S) URL。""",
    "state-0255": """将视频文件加载到 LLM 上下文，让模型可以看到它。
当用户询问视频文件，或另一个工具产生视频文件路径时使用。
也接受 HTTP(S) URL——
URL 会直接传给模型，不下载。

当模型不支持多模态时，视频仍会
返回（以便用户/前端可以看到），并附带文本提示，
告诉 agent 它无法感知视频。""",
    "state-0256": """要查看视频的本地路径或 HTTP(S) URL。""",
}

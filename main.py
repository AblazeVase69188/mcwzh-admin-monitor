import json
import sys
import time
from datetime import datetime, timedelta

import requests
from playsound3 import playsound
from playsound3.playsound3 import PlaysoundException
from win11toast import notify

CONFIG_FILE = "config.json"
SPECIAL_USERS_FILE = "Autopatrolled_user.json"


class Colors:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    CYAN = '\033[96m'
    MAGENTA = '\033[95m'
    RESET = '\033[0m'


LOG_TYPE_MAP = {
    "abusefilter": "滥用过滤器日志",
    "abusefilterblockeddomainhit": "被阻止的域名访问日志",
    "abusefilterprivatedetails": "abusefilterprivatedetails日志",
    "block": "封禁日志",
    "checkuser-temporary-account": "checkuser-temporary-account日志",
    "contentmodel": "内容模型更改日志",
    "create": "页面创建日志",
    "delete": "删除日志",
    "gblblock": "全域封禁日志",
    "gblrights": "全域权限历史记录",
    "gloopcontrol": "gloopcontrol日志",
    "import": "导入日志",
    "managetags": "标签管理日志",
    "merge": "合并日志",
    "move": "移动日志",
    "newusers": "用户创建日志",
    "oath": "oath日志",
    "patrol": "巡查日志",
    "protect": "保护日志",
    "renameuser": "用户更名日志",
    "rights": "用户权限日志",
    "smw": "语义MediaWiki日志",
    "spamblacklist": "spamblacklist日志",
    "suppress": "suppress日志",
    "tag": "标签日志",
    "thanks": "感谢日志",
    "timedmediahandler": "TimedMediaHandler日志",
    "titleblacklist": "titleblacklist日志",
    "upload": "上传日志"
}

LOG_ACTION_MAP = {
    # abusefilter
    "create": "创建",
    "hit": "hit",
    "modify": "修改",
    # abusefilterblockeddomainhit（仅包含*）
    # abusefilterprivatedetails
    "access": "access",
    # block
    "block": "封禁",
    "reblock": "更改封禁设置",
    "unblock": "解封",
    # checkuser-private-event（仅包含*）
    # checkuser-temporary-account（仅包含*）
    # contentmodel
    "change": "内容模型的更改",
    "new": "使用非默认内容模型创建页面",
    # create
    # "create": "",
    # delete
    "delete": "删除",
    "delete_redir": "通过覆盖删除重定向",
    "delete_redir2": "delete_redir2",
    "event": "更改日志事件的可见性",
    "restore": "还原页面",
    "revision": "更改页面版本的可见性",
    # gblblock
    "dwhitelist": "全域封禁白名单移除",
    "gblock": "全域封禁",
    "gblock2": "gblock2",
    "gunblock": "全域解封",
    # "modify": "全域封禁修改",
    "whitelist": "全域封禁白名单添加",
    # gblrights
    # "rights": "",
    # gloopcontrol（仅包含*）
    # import
    "interwiki": "跨wiki导入",
    # "upload": "通过XML上传导入",
    # interwiki（仅包含*）
    # managetags
    "activate": "标签激活",
    # "create": "标签创建",
    "deactivate": "标签取消激活",
    # "delete": "标签删除",
    # merge
    "merge": "合并页面历史",
    # move
    "move": "移动页面",
    "move_redir": "移动页面覆盖重定向",
    # newusers
    "autocreate": "自动创建账号",
    "byemail": "创建账号并且密码已通过电子邮件发送",
    # "create": "匿名用户创建账号",
    "create2": "注册用户创建账号",
    "migrated": "迁移账号",
    "newusers": "newusers",
    # oath（仅包含*）
    # patrol
    "autopatrol": "自动标记页面版本为已巡查",
    "patrol": "标记页面版本为已巡查",
    # protect
    # "modify": "更改保护设定",
    "move_prot": "移动保护设置",
    "protect": "保护",
    "unprotect": "移除保护",
    # renameuser
    "renameuser": "重命名用户",
    # rights
    "autopromote": "autopromote",
    "blockautopromote": "禁止获得自动授权",
    "restoreautopromote": "允许获得自动授权",
    "rights": "更改用户组",
    # spamblacklist（仅包含*）
    # suppress
    # "block": "",
    # "delete": "",
    # "event": "",
    "hide-afl": "hide-afl",
    # "reblock": "",
    # "revision": "",
    "unhide-afl": "unhide-afl",
    # tag
    "update": "向修订版本添加标签",
    # thanks（仅包含*）
    # timedmediahandler
    "resettranscode": "重置转码",
    # titleblacklist（仅包含*）
    # upload
    "overwrite": "覆盖上传",
    "revert": "回退至旧版本",
    "upload": "上传"
}

AF_ACTION_MAP = {
    "autocreateaccount": "自动创建账号",
    "createaccount": "创建账号",
    "delete": "删除",
    "edit": "编辑",
    "move": "移动",
    "stashupload": "stashupload",
    "upload": "上传文件"
}

AF_RESULT_MAP = {
    "": "无",
    "block": "封禁",
    "blockautopromote": "撤销自动确认",
    "blockautopromote,block": "撤销自动确认、封禁",
    "blockautopromote,rangeblock": "撤销自动确认、区段封禁",
    "blockautopromote,rangeblock,block": "撤销自动确认、区段封禁、封禁",
    "degroup": "从用户组移除",
    "disallow": "阻止",
    "rangeblock": "区段封禁",
    "rangeblock,block": "区段封禁、封禁",
    "tag": "标签",
    "throttle": "频率控制",
    "warn": "警告"
}

AF_RESULT_ORDER_MAP = [
    "blockautopromote,rangeblock,block",
    "blockautopromote,rangeblock",
    "blockautopromote,block",
    "blockautopromote",
    "rangeblock,block",
    "rangeblock",
    "block",
    "disallow",
    "warn",
    "tag",
    "throttle",
    "degroup",
    ""
]


def call_api(params):  # 从Mediawiki API获取数据
    tries = 0
    while True:
        try:
            # 向API发送请求
            response = session.get(WIKI_API_URL, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException:
            # 重试
            tries += 1
            if tries > max_retries:
                break

            toast_notification(f"未获取到数据，{retry_delay}秒后重试。", "warn", False)
            current_time = datetime.now().strftime("%H:%M:%S")
            print(f"（{current_time}）{Colors.RED}未获取到数据，{retry_delay}秒后重试。{Colors.RESET}", end='\n\n')
            time.sleep(retry_delay)

    toast_notification("重试失败，请检查网络连接。", "warn", False)
    current_time = datetime.now().strftime("%H:%M:%S")
    print(f"（{current_time}）{Colors.RED}重试失败，请检查网络连接。{Colors.RESET}")
    input("按回车键退出")
    sys.exit(1)


def toast_notification(msg_str, sound_type, add_button=True, url=""):  # 播放音效并产生弹窗通知
    if not sendtoast:
        return

    if doplaysound:
        try:
            if sound_type == "rc":
                playsound(RC_SOUND_FILE, block=False)
            elif sound_type == "afl":
                playsound(AFL_SOUND_FILE, block=False)
            elif sound_type == "warn":
                playsound(WARN_SOUND_FILE, block=False)
        except PlaysoundException:
            pass

    if add_button:
        notify('Minecraft Wiki Admin Monitor', msg_str, button={'activationType': 'protocol', 'arguments': url, 'content': '查看详情'}, audio='None')
    else:
        notify('Minecraft Wiki Admin Monitor', msg_str, audio='None')


def print_hidden(item):  # 输出被删除了可见性的条目：套用正常格式，缺什么就在原位写占位符
    timestamp = adjust_timestamp(item["timestamp"])
    logtype = item.get("logtype")
    logaction = item.get("logaction")
    target = item.get("target")
    # 摘要里可能带换行，压成一行，避免把输出拆散
    comment = item.get("comment")
    if comment is not None:
        comment = " ".join(comment.split())

    # 时间戳是条目本身的发生时间，不是删除可见性的时间——后者不在条目里，查不到
    user_str = format_user(item["user"]) if item.get("user") else "（用户名已移除）"
    # suppressed 为真表示监督删除，否则是管理员按普通删除处理的
    flag = "监督删除" if item.get("suppressed") else "管理员删除"

    if logtype or not item.get("revid"):
        if logtype:
            type_str = f"（{Colors.MAGENTA}{LOG_TYPE_MAP.get(logtype, f'{logtype}日志')}{Colors.RESET}）"
        else:
            type_str = "（日志详情已移除）"
        if target and logaction:
            action_str = LOG_ACTION_MAP.get(logaction, logaction)
            body = (f"{user_str}对{Colors.BLUE}{target}{Colors.RESET}"
                    f"执行了{Colors.MAGENTA}{action_str}{Colors.RESET}操作")
        elif logtype:
            body = f"{user_str}（日志详情已移除）"
        else:
            # 类型本身都不知道时，前缀已经写了「日志详情已移除」，这里不再重复
            body = user_str
        text = f"{type_str}{Colors.CYAN}{timestamp}{Colors.RESET}，{body}"
    else:
        # 被隐藏的修订：没有日志类型，套用编辑的句式
        page_str = f"{Colors.BLUE}{target}{Colors.RESET}上的" if target else ""
        text = (f"（{Colors.MAGENTA}修订已隐藏{Colors.RESET}）{Colors.CYAN}{timestamp}{Colors.RESET}，"
                f"{page_str}修订 {Colors.YELLOW}{item['revid']}{Colors.RESET}")

    # 摘要被移除时只留占位符，不写「，摘要为」
    if comment is None:
        text += "（编辑摘要已移除）"
    else:
        text += f"，摘要为{Colors.CYAN}{adjust_comment(comment)}{Colors.RESET}"
    text += f"。（{flag}）"

    print(text)


def print_rc(item):  # 打印最近更改内容
    # 被监督隐藏的条目单独输出：它缺 title、logtype 等字段，走不了下面的正常流程
    if item.get("type") == "hidden":
        print_hidden(item)
        return

    console_str = ""
    toast_str = ""
    type = item['type']
    title = item['title']
    revid = item['revid']
    user = item['user']
    timestamp = adjust_timestamp(item['timestamp'])
    # 摘要拿不到时（API 没给这个键）直接接在句尾，不再写「摘要为」，和网页上一致
    raw_comment = item.get('comment')
    comment_text = adjust_comment(raw_comment)
    if raw_comment is None:
        comment_suffix = f"{Colors.CYAN}{comment_text}{Colors.RESET}"
        comment_tail = comment_text
    else:
        comment_suffix = f"，摘要为{Colors.CYAN}{comment_text}{Colors.RESET}"
        comment_tail = f"，摘要为{comment_text}"

    if type == 'log':
        logtype = item['logtype']
        logaction = item['logaction']
        logtype_str = LOG_TYPE_MAP.get(logtype, logtype)
        logaction_str = LOG_ACTION_MAP.get(logaction, logaction)
        if logtype == 'move':
            target_title = item['logparams']['target_title']
        elif logtype == 'renameuser':
            olduser = item['logparams']['olduser']
            newuser = item['logparams']['newuser']

    # 合并了滥用日志的最近更改项
    if 'id' in item:
        result = item['result']
        filter = item['filter']
        result_str = AF_RESULT_MAP.get(result, result)

    if revid == 0:
        url = f"{WIKI_LOG_URL}{item['logtype']}"
    else:
        url = f"{WIKI_DIFF_URL}{revid}"

    if user not in special_users or (lang == "zh" and item.get('filter_id') in ("70", "94")):  # 用户的编辑需要巡查，或者这是标记删除或草稿发布请求的编辑
        # 构造弹窗消息并产生弹窗
        if type == 'log':
            if logtype == 'move':
                toast_str += f"（移动日志）{user}移动页面{title}至{target_title}{comment_tail}。"
            elif logtype == 'renameuser':
                toast_str += f"（用户更名日志）{user}重命名用户{olduser}为{newuser}{comment_tail}。"
            else:
                toast_str += f"（{logtype_str}）{user}对{title}执行了{logaction_str}操作{comment_tail}。"
        elif type == 'edit':
            toast_str += f"{user}在{title}做出编辑，{length_clause(item['newlen'], item.get('oldlen'))}{comment_tail}。"
        elif type == 'new':
            toast_str += f"{user}创建{title}，{length_clause(item['newlen'], item.get('oldlen'))}{comment_tail}。"
        if 'id' in item:
            toast_str += f"\n此操作触发了过滤器：{filter}。"

        toast_notification(toast_str, "rc", url=url)

    # 构造控制台消息并输出
    console_user_str = format_user(user)
    if type == 'log':
        if logtype == 'move':
            console_str += (f"（{Colors.MAGENTA}移动日志{Colors.RESET}）"
                            f"{Colors.CYAN}{timestamp}{Colors.RESET}，"
                            f"{console_user_str}"
                            f"移动页面{Colors.BLUE}{title}{Colors.RESET}"
                            f"至{Colors.BLUE}{target_title}{Colors.RESET}"
                            f"{comment_suffix}。\n")
        elif logtype == 'renameuser':
            console_str += (f"{Colors.MAGENTA}（用户更名日志）{Colors.RESET}"
                            f"{Colors.CYAN}{timestamp}{Colors.RESET}，"
                            f"{console_user_str}"
                            f"重命名用户{Colors.BLUE}{olduser}{Colors.RESET}"
                            f"为{Colors.BLUE}{newuser}{Colors.RESET}"
                            f"{comment_suffix}。\n")
        else:
            console_str += (f"（{Colors.MAGENTA}{logtype_str}{Colors.RESET}）"
                            f"{Colors.CYAN}{timestamp}{Colors.RESET}，"
                            f"{console_user_str}"
                            f"对{Colors.BLUE}{title}{Colors.RESET}"
                            f"执行了{Colors.MAGENTA}{logaction_str}{Colors.RESET}操作"
                            f"{comment_suffix}。\n")
    elif type == 'edit':
        console_str += (f"{Colors.CYAN}{timestamp}{Colors.RESET}，"
                        f"{console_user_str}"
                        f"在{Colors.BLUE}{title}{Colors.RESET}做出编辑，"
                        f"{length_clause(item['newlen'], item.get('oldlen'), colored=True)}"
                        f"{comment_suffix}。\n")
    elif type == 'new':
        console_str += (f"{Colors.CYAN}{timestamp}{Colors.RESET}，"
                        f"{console_user_str}"
                        f"创建{Colors.BLUE}{title}{Colors.RESET}，"
                        f"{length_clause(item['newlen'], item.get('oldlen'), colored=True)}"
                        f"{comment_suffix}。\n")
    if 'id' in item:
        console_str += (f"此操作触发了过滤器。"
                        f"采取的行动：{Colors.MAGENTA}{result_str}{Colors.RESET}；"
                        f"过滤器描述：{Colors.CYAN}{filter}{Colors.RESET}。\n")
    console_str += f"{Colors.YELLOW}{url}{Colors.RESET}\n"
    # 无巡查豁免权限的用户上传单个文件的多个版本时，需要此种特殊巡查方式
    # rcid 来自对最近更改的查询（见 poll_revisions），这条日志没进最近更改时就没有这个链接
    if type == 'log' and logtype == 'upload' and user not in special_users and 'rcid' in item:
        console_str += f"特殊巡查：{Colors.YELLOW}{WIKI_BASE_URL}?curid={item['pageid']}&action=markpatrolled&rcid={item['rcid']}{Colors.RESET}\n"

    print(console_str)


def print_afl(item):  # 打印滥用日志内容
    console_str = ""
    toast_str = ""
    id = item['id']
    filter = item['filter']
    user = item['user']
    title = item['title']
    action = item['action']
    result = item['result']
    timestamp = adjust_timestamp(item['timestamp'])
    action_str = AF_ACTION_MAP.get(action, action)
    result_str = AF_RESULT_MAP.get(result, result)
    url = f"{WIKI_AFL_URL}{id}"

    if user not in special_users:
        toast_str += f"{user}在{title}执行操作“{action_str}”时触发了过滤器。采取的行动：{result_str}；过滤器描述：{filter}。"
        toast_notification(toast_str, "afl", url=url)

    console_user_str = format_user(user)
    console_str += (f"{Colors.CYAN}{timestamp}{Colors.RESET}，"
                    f"{console_user_str}"
                    f"在{Colors.BLUE}{title}{Colors.RESET}"
                    f"执行操作“{Colors.MAGENTA}{action_str}{Colors.RESET}”时触发了过滤器。"
                    f"采取的行动：{Colors.MAGENTA}{result_str}{Colors.RESET}；"
                    f"过滤器描述：{Colors.CYAN}{filter}{Colors.RESET}。\n")
    console_str += f"{Colors.YELLOW}{url}{Colors.RESET}\n"
    print(console_str)


def adjust_timestamp(timestamp_str):  # 移除日期部分、调整时间戳至UTC+8
    time_part = timestamp_str[11:19]
    hour = int(time_part[0:2])
    hour = (hour + 8) % 24
    return f"{hour:02d}{time_part[2:]}"


def adjust_comment(comment):  # 摘要为空时输出（空）；拿不到时输出（编辑摘要已移除）
    if comment is None:
        return f"（编辑摘要已移除）"
    return f"（空）" if comment == "" else comment


def adjust_length_diff(newlen, oldlen):  # 字节数变化输出和MediaWiki一致
    diff = newlen - oldlen
    return f"+{diff}" if diff > 0 else diff


def length_clause(newlen, oldlen, colored=False):  # 字节变化描述，旧字节数未知时只给出当前字节数
    if oldlen is None:
        return f"现为{Colors.MAGENTA}{newlen}字节{Colors.RESET}" if colored else f"现为{newlen}字节"
    diff = adjust_length_diff(newlen, oldlen)
    return f"字节更改为{Colors.MAGENTA}{diff}{Colors.RESET}" if colored else f"字节更改为{diff}"


def format_user(user):  # 拥有巡查豁免权限的用户名标记为绿色，而不是蓝色
    if user in special_users:
        return f"{Colors.GREEN}{user}{Colors.RESET}"
    else:
        return f"{Colors.BLUE}{user}{Colors.RESET}"


# 加载配置
with open(CONFIG_FILE, "r", encoding="utf-8") as config_file:
    config = json.load(config_file)
    user_agent = config["user_agent"]
    username = config["username"]
    password = config["password"]
    lang = config["lang"]
    interval = int(config["interval"])
    sendtoast = config["sendtoast"]
    doplaysound = config["playsound"]
    max_retries = int(config["max_retries"])
    retry_delay = int(config["retry_delay"])
    RC_SOUND_FILE = config["RC_SOUND_FILE"]
    AFL_SOUND_FILE = config["AFL_SOUND_FILE"]
    WARN_SOUND_FILE = config["WARN_SOUND_FILE"]
    source = config.get("source", "rc")

# 监视方式：rc = 最近更改（常规）；allrevisions = 修订 + 日志（更稳，字节差值和特殊巡查链接借最近更改补齐）
if source not in ("rc", "allrevisions"):
    toast_notification("配置中的监视方式无效！", "warn", False)
    print(f'{Colors.RED}配置中的监视方式（source）无效，只能是 "rc" 或 "allrevisions"！{Colors.RESET}')
    input("按回车键退出")
    sys.exit(1)

# 如果选择不发送弹窗通知，那么也不会播放音效
if not sendtoast:
    doplaysound = False

# 检查指定的语言是否存在
lang_list = ['de', 'en', 'es', 'fr', 'it', 'ja', 'ko', 'lzh', 'nl', 'pt', 'ru', 'th', 'uk', 'zh', 'meta']

if lang not in lang_list:
    toast_notification("不存在此语言的Minecraft Wiki！", "warn", False)
    print(f"{Colors.RED}不存在此语言的Minecraft Wiki！{Colors.RESET}")
    input("按回车键退出")
    sys.exit(1)

elif lang == 'en':
    WIKI_BASE_URL = "https://minecraft.wiki/"

else:
    WIKI_BASE_URL = f"https://{lang}.minecraft.wiki/"

WIKI_API_URL = WIKI_BASE_URL + "api.php"
WIKI_DIFF_URL = WIKI_BASE_URL + "?diff="
WIKI_LOG_URL = WIKI_BASE_URL + "Special:Log/"
WIKI_AFL_URL = WIKI_BASE_URL + "Special:AbuseLog/"

# 预览部分配置
print("配置预览：")
print(f"用户代理：{Colors.CYAN}{user_agent}{Colors.RESET}")
print(f"使用的机器人密码名称：{Colors.CYAN}{username}{Colors.RESET}")
print(f"监视的Wiki：{Colors.CYAN}{lang}{Colors.RESET}")
print(f"监视方式：{Colors.CYAN}{'最近更改' if source == 'rc' else '修订 + 日志'}{Colors.RESET}")
print(f"更新间隔：{Colors.CYAN}{interval}秒{Colors.RESET}")
print(f"发送弹窗通知：{Colors.CYAN}{"是" if sendtoast else "否"}{Colors.RESET}")
print(f"发送弹窗通知时播放声音：{Colors.CYAN}{"是" if sendtoast else "否"}{Colors.RESET}")
print(f"网络异常时最大重试次数：{Colors.CYAN}{max_retries}{Colors.RESET}")
print(f"网络异常时重试间隔：{Colors.CYAN}{retry_delay}秒{Colors.RESET}")
if lang not in ("zh", "lzh"):
    print(f"{Colors.RED}警告：尝试监视的Wiki不是中文或文言Wiki。出现的漏洞可能不会修复。{Colors.RESET}")
print()

# 获取巡查豁免权限用户列表
try:
    with open(SPECIAL_USERS_FILE, 'r', encoding='utf-8') as special_users_file:
        special_users = set(json.load(special_users_file))
except FileNotFoundError:
    print("巡查豁免权限用户列表获取失败", end='\n\n')
    special_users = set()

# 创建会话
session = requests.Session()
session.headers.update({"User-Agent": user_agent})

# 获取登录令牌
try:
    login_token_response = session.get(WIKI_API_URL, params={
        "action": "query",
        "meta": "tokens",
        "type": "login",
        "format": "json"
    })
    login_token_response.raise_for_status()
    login_token_data = login_token_response.json()
    print("登录令牌获取成功")
except Exception as e:
    toast_notification(f"登录令牌获取异常：{e}", "warn", False)
    print(f"{Colors.RED}登录令牌获取异常：{Colors.RESET}", e)
    input("按回车键退出")
    sys.exit(1)

login_token = login_token_data['query']['tokens']['logintoken']

# 登录
try:
    login_response = session.post(WIKI_API_URL, data={
        "action": "login",
        "lgname": username,
        "lgpassword": password,
        "lgtoken": login_token,
        "format": "json"
    })
    login_response.raise_for_status()
    login_data = login_response.json()
except Exception as e:
    toast_notification(f"登录请求异常：{e}", "warn", False)
    print(f"{Colors.RED}登录请求异常：{Colors.RESET}", e)
    input("按回车键退出")
    sys.exit(1)

if login_data['login']['result'] == 'Success':
    print("登录成功", end='\n\n')
else:
    toast_notification(f"登录失败：{login_data['login']}", "warn", False)
    print(f"{Colors.RED}登录失败：{Colors.RESET}", login_data['login'])
    input("按回车键退出")
    sys.exit(1)

# ==================== 数据源 ====================

# 这几种日志不会进入最近更改，监视修订和日志时直接跳过
LOG_ACTIONS_NOT_IN_RC = {
    ("patrol", "patrol"),
    ("patrol", "autopatrol"),
    ("create", "create"),
    ("thanks", "thank"),
    ("newusers", "autocreate"),
    ("interwiki", "iw_add"),
    ("interwiki", "iw_edit"),
    ("interwiki", "iw_delete"),
    ("timedmediahandler", "resettranscode"),
}

# 按时间戳取数据时向前回退的秒数：时间戳只精确到秒，回退一点可以避免同秒的条目被漏掉
TIMESTAMP_OVERLAP = 1

# 上传日志 / 用户创建日志和对应滥用日志之间允许的最大时间差（秒）。
# 滥用日志在操作开始时写入、日志在操作结束时写入，90 天 257 对实测只有 0 秒和 1 秒两种。
# 时间戳只精确到秒，写入慢到 1.2 秒时会显示成 2 秒，真遇到再把这个数调大。
LOG_MERGE_WINDOW = 1

# 机器人名单的刷新间隔（秒）
BOT_USERS_REFRESH_INTERVAL = 1800

# 单次轮询最多翻多少页，避免参数写错时无限翻页
MAX_PAGES = 200

bot_users = set()
bot_users_time = 0.0


def shift_timestamp(timestamp, seconds):  # 把 ISO 时间戳前后移动若干秒
    moment = datetime.strptime(timestamp, "%Y-%m-%dT%H:%M:%SZ") + timedelta(seconds=seconds)
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def hidden_item(item, logtype=None, logaction=None):  # 把字段不全的条目压成可输出的精简结构
    return {
        "type": "hidden",
        "timestamp": item["timestamp"],
        "revid": item.get("revid") or 0,
        "user": item.get("user"),          # 被 userhidden 时没有
        "comment": item.get("comment"),    # 被 commenthidden 时没有
        "target": item.get("title"),       # 被 actionhidden 时没有
        "logtype": logtype,
        "logaction": logaction,
        "suppressed": bool(item.get("suppressed")),  # 真 = 监督删除，假 = 管理员普通删除
    }


def log_merge_key(item):  # 日志行的键：上传看文件名和上传者，建号看账号名
    if item.get("logtype") == "upload" and item.get("title") and item.get("user"):
        return "upload", item["title"], item["user"]
    if (item.get("logtype") == "newusers" and item.get("logaction") == "create"
            and item.get("title")):
        return "newusers", item["title"]
    return None


def abuse_merge_key(item):  # 滥用日志的键，要和 log_merge_key 对得上
    if item.get("action") == "upload" and item.get("title") and item.get("user"):
        return "upload", item["title"], item["user"]
    if item.get("action") == "createaccount" and item.get("user"):
        return "newusers", "User:" + item["user"]
    return None


def find_log_for(afl_item, log_rows):  # 在日志行里找这条滥用日志对应的那一条
    """上传和建号的滥用日志没有 revid，只能靠时间反查。

    滥用日志写在操作开始时、日志写在操作结束时，所以日志只会出现在同一秒或下一秒
    （90 天 257 对里只有 0 秒和 1 秒两种）。有多个候选说明同一文件在这一秒里出现了
    多条日志，分不清是哪一条，宁可分开输出也不猜。
    """
    moment = datetime.strptime(afl_item["timestamp"], "%Y-%m-%dT%H:%M:%SZ")
    hits = []
    for row in log_rows:
        gap = (datetime.strptime(row["timestamp"], "%Y-%m-%dT%H:%M:%SZ") - moment).total_seconds()
        if 0 <= gap <= LOG_MERGE_WINDOW:
            hits.append(row)
    return hits[0] if len(hits) == 1 else None


def merge_abuse_log(rc_items, afl_items):  # 把滥用日志并进对应的最近更改项
    """返回合并后按时间排序的列表。

    对应关系有三种来源：
      revid 相等 —— 同一次编辑，硬关联；
      上传日志 / 用户创建日志 —— 这两种操作不产生修订、滥用日志里永远没有 revid，
          只能按「同键 + 结果为空或标签 + 时间相同或晚 1 秒」反查；
      其余 —— 对不上，单独输出。

    被拦下的操作（disallow、block、warn）不会留下日志，不应该合并：warn 是「暂停本次
    请求、弹警告等用户确认」，用户确认后发的是新请求，那一次的结果才是空或标签。
    """
    items = [dict(item) for item in rc_items]  # 不改调用方的数据
    by_revid = {}
    by_log_key = {}
    for item in items:
        if item.get("revid"):
            by_revid.setdefault(item["revid"], item)
        key = log_merge_key(item)
        if key is not None:
            by_log_key.setdefault(key, []).append(item)

    claimed = {}
    leftovers = []
    for afl_item in afl_items:
        target = None
        if afl_item.get("revid"):
            target = by_revid.get(afl_item["revid"])
        elif afl_item.get("result") in ("", "tag"):  # 只有这两种代表这次操作真的写下去了
            key = abuse_merge_key(afl_item)
            if key is not None:
                target = find_log_for(afl_item, by_log_key.get(key, []))
        if target is None:
            leftovers.append(afl_item)
        else:
            claimed.setdefault(id(target), []).append(afl_item)

    for item in items:
        hits = claimed.get(id(item))
        if not hits:
            continue
        # 只取过滤器信息，标题和时间戳保留最近更改的（滥用日志的 title 在 createaccount
        # 时是 Special:UserLogin，timestamp 是过滤器命中的时间）
        item["id"] = hits[0]["id"]
        item["filter"] = "、".join(hit["filter"] for hit in hits)
        results = [hit["result"] for hit in hits]
        for result in AF_RESULT_ORDER_MAP:
            if result in results:
                item["result"] = result
                break
        else:
            item["result"] = results[0]
        if "filter_id" in hits[0]:
            item["filter_id"] = hits[0]["filter_id"]

    merged = items + leftovers
    merged.sort(key=lambda entry: entry["timestamp"])
    return merged


def call_api_paged(params):  # 按 continue 分页取全，返回 {列表名: [条目]}
    collected = {}
    continue_params = {}
    pages = 0
    while True:
        request_params = dict(params)
        request_params.update(continue_params)
        data = call_api(request_params)
        for key, value in data.get("query", {}).items():
            if isinstance(value, list):
                collected.setdefault(key, []).extend(value)
        if "continue" not in data:
            return collected
        continue_params = data["continue"]
        pages += 1
        if pages >= MAX_PAGES:
            print(f"{Colors.RED}单次请求的分页数量过多，已停止翻页。{Colors.RESET}")
            return collected


def fetch_bot_users():  # 刷新机器人名单
    global bot_users, bot_users_time
    pages = call_api_paged({
        "action": "query",
        "format": "json",
        "formatversion": 2,
        "list": "allusers",
        "augroup": "bot",
        "aulimit": "max",
    })
    bot_users = {user["name"] for user in pages.get("allusers", [])}
    bot_users_time = time.monotonic()


def initial_state():  # 记录当前进度，作为第一次比较的基准
    if source == "rc":
        data = call_api({
            "action": "query",
            "format": "json",
            "formatversion": 2,
            "list": "recentchanges|abuselog",
            "rcprop": "timestamp|ids",
            "rclimit": 1,
            "rcshow": "!bot",
            "rctype": "edit|new|log",
            "afllimit": 1,
            "aflprop": "ids|timestamp",
        })
        newest_rc = data["query"]["recentchanges"][0]
        newest_afl = data["query"]["abuselog"][0]
        return {
            "rcid": newest_rc["rcid"],
            "rc_ts": newest_rc["timestamp"],
            "aflid": newest_afl["id"],
            "afl_ts": newest_afl["timestamp"],
        }

    data = call_api({
        "action": "query",
        "format": "json",
        "formatversion": 2,
        "list": "allrevisions|logevents|abuselog",
        "arvprop": "ids|timestamp",
        "arvlimit": 1,
        "arvdir": "older",
        "leprop": "ids|timestamp",
        "lelimit": 1,
        "afllimit": 1,
        "aflprop": "ids|timestamp",
    })
    newest_rev = data["query"]["allrevisions"][0]["revisions"][0]
    newest_log = data["query"]["logevents"][0]
    newest_afl = data["query"]["abuselog"][0]
    return {
        "revid": newest_rev["revid"],
        "rev_ts": newest_rev["timestamp"],
        "logid": newest_log["logid"],
        "log_ts": newest_log["timestamp"],
        "aflid": newest_afl["id"],
        "afl_ts": newest_afl["timestamp"],
    }


def poll_recent_changes(state):  # 最近更改方式：取新的最近更改和滥用日志
    params = {
        "action": "query",
        "format": "json",
        "formatversion": 2,
        "list": "recentchanges|abuselog",
        "rcprop": "title|timestamp|ids|comment|user|loginfo|sizes",
        "rcshow": "!bot",
        "rctype": "edit|new|log",
        "rclimit": "max",
        "afllimit": "max",
        "aflprop": "ids|user|title|action|result|timestamp|revid|filter",
        "rcend": state["rc_ts"],
        "aflend": state["afl_ts"],
    }
    pages = call_api_paged(params)

    # API默认返回的顺序是新的在前，旧的在后，所以需要反转
    new_rc_items = [item for item in reversed(pages.get("recentchanges", []))
                    if item["rcid"] > state["rcid"]]
    new_afl_items = [item for item in reversed(pages.get("abuselog", []))
                     if item["id"] > state["aflid"]]

    if new_rc_items:
        state["rcid"] = new_rc_items[-1]["rcid"]
        state["rc_ts"] = new_rc_items[-1]["timestamp"]

    if new_afl_items:
        state["aflid"] = new_afl_items[-1]["id"]
        state["afl_ts"] = new_afl_items[-1]["timestamp"]

    # 被监督隐藏的条目字段不全，换成精简结构后照常输出，位置保持在原来的顺序
    # （进度已经在上面更新过，不会因为它卡住而不前进）
    new_rc_items = [
        item if ("title" in item and "user" in item)
        else hidden_item(item, item.get("logtype"), item.get("logaction"))
        for item in new_rc_items
    ]

    return new_rc_items, new_afl_items


def poll_revisions(state):  # 修订 + 日志方式：取新的修订、日志和滥用日志
    if time.monotonic() - bot_users_time > BOT_USERS_REFRESH_INTERVAL:
        fetch_bot_users()

    params = {
        "action": "query",
        "format": "json",
        "formatversion": 2,
        "list": "allrevisions|logevents|abuselog|recentchanges",
        "arvprop": "ids|timestamp|user|userid|comment|size|flags",
        "arvdir": "older",
        "arvend": shift_timestamp(state["rev_ts"], -TIMESTAMP_OVERLAP),
        "arvlimit": "max",
        "leprop": "ids|title|type|user|userid|timestamp|comment|details|tags",
        "leend": shift_timestamp(state["log_ts"], -TIMESTAMP_OVERLAP),
        "lelimit": "max",
        "afllimit": "max",
        "aflprop": "ids|user|title|action|result|timestamp|revid|filter",
        "aflend": state["afl_ts"],
        # 最近更改在这里只当查询表用：补上修订的 oldlen，以及上传日志的 rcid。
        # 不用它决定输出什么，也不拿它更新进度，所以它漏条目时只会退化成“现为N字节”，不影响输出的完整性。
        # 只要 ids|sizes，不要 title|comment|user 这些文本，单条目体积约为纯最近更改模式的 1/2.5。
        # 机器人编辑本来就不输出，categorize/external 之类又没有能用的 oldlen 和 revid，都可以直接排除。
        "rcprop": "ids|sizes",
        "rcshow": "!bot",
        "rctype": "edit|new|log",
        "rclimit": "max",
        "rcend": shift_timestamp(state["rev_ts"], -TIMESTAMP_OVERLAP),
    }
    pages = call_api_paged(params)

    # 把最近更改整理成两张查询表
    # 注意：日志行也会带 revid，且 oldlen/newlen 都是 0，所以字节数只能取 edit/new 行，不能混用
    # rcid 则相反，日志行才有用（上传日志的特殊巡查链接），所以只要带 revid 就记
    # pageid 也要从最近更改取：logevents 的 log_page 在目标页被删除后会归零，
    # 页面删了又建时还会和 rc_cur_id 分叉，特殊巡查链接会拼出 curid=0 或指到别的页面
    rc_oldlen_by_revid = {}
    rcid_by_revid = {}
    rc_pageid_by_revid = {}
    for entry in pages.get("recentchanges", []):
        if not entry.get("revid"):
            continue
        if entry["type"] in ("edit", "new"):
            rc_oldlen_by_revid[entry["revid"]] = entry.get("oldlen")
        rcid_by_revid[entry["revid"]] = entry["rcid"]
        rc_pageid_by_revid[entry["revid"]] = entry.get("pageid", 0)

    # allrevisions 按页面分组返回，先展开成一条条修订
    revisions = []
    for group in pages.get("allrevisions", []):
        for revision in group.get("revisions", []):
            revisions.append({
                "revid": revision["revid"],
                "parentid": revision.get("parentid", 0),
                "user": revision["user"],
                "timestamp": revision["timestamp"],
                "comment": revision.get("comment"),
                "size": revision.get("size", 0),
                "title": group["title"],
                "ns": group["ns"],
                "pageid": group.get("pageid", 0),
            })

    new_logs = pages.get("logevents", [])
    new_afl_items = [item for item in reversed(pages.get("abuselog", []))
                     if item["id"] > state["aflid"]]

    # 只保留比上次更新的条目
    new_revisions = [item for item in revisions if item["revid"] > state["revid"]]
    new_logs = [item for item in new_logs if item["logid"] > state["logid"]]

    # 更新进度（包括后面会被过滤掉的条目，避免每轮重复获取）
    if new_revisions:
        state["revid"] = max(item["revid"] for item in new_revisions)
        state["rev_ts"] = max(item["timestamp"] for item in new_revisions)

    if new_logs:
        state["logid"] = max(item["logid"] for item in new_logs)
        state["log_ts"] = max(item["timestamp"] for item in new_logs)

    if new_afl_items:
        state["aflid"] = new_afl_items[-1]["id"]
        state["afl_ts"] = new_afl_items[-1]["timestamp"]

    # 被监督隐藏的条目字段不全（缺 title / user / logparams 等），挑出来单独输出，
    # 能拿到的只有时间戳，有时还有执行者和摘要；日志类型在修订+日志方式下也能拿到
    # （进度已经在上面更新过，不会因为它卡住而不前进）
    hidden_items = []
    kept_revisions = []
    for item in new_revisions:
        if "user" in item:
            kept_revisions.append(item)
        else:
            hidden_items.append(hidden_item(item))
    new_revisions = kept_revisions

    kept_logs = []
    for item in new_logs:
        if "title" in item and "user" in item:
            kept_logs.append(item)
        elif (item.get("type"), item.get("action")) in LOG_ACTIONS_NOT_IN_RC:
            continue  # 这类日志本来就不进最近更改，隐藏与否都不显示
        else:
            hidden_items.append(hidden_item(item, item.get("type"), item.get("action")))
    new_logs = kept_logs

    # 机器人编辑不在监视范围内（对应最近更改的 rcshow=!bot）
    new_revisions = [item for item in new_revisions if item["user"] not in bot_users]
    new_logs = [item for item in new_logs if item["user"] not in bot_users]

    # 最近更改不显示的日志直接跳过
    reported_logs = [item for item in new_logs
                     if (item["type"], item["action"]) not in LOG_ACTIONS_NOT_IN_RC]

    # 日志会附带产生一条内容未变的修订，这条修订由日志代表，不再单独输出
    claimed_revids = {item["revid"] for item in reported_logs if item.get("revid")}

    # 保留重定向的移动（含覆盖重定向）会在旧标题上自动建立一条重定向，
    # 它的 revid 紧跟在移动产生的空修订之后（90 天 429 例无一例外，另有 144 例重定向页事后被删、已无修订）。
    # 不能用 mw-new-redirect 标签判：这批 429 例里有 78 例没有标签。
    # 也不能拿标题判：allrevisions 报的是页面当前标题，重定向页之后自己再被移动时，
    # 这里就和旧标题对不上了，会被误输出成新建页面（90 天 31 例）。
    # 「抑制了重定向、随后又在该标题新建页面」的情况全部 suppressredirect=true，上面已经排除；
    # 未抑制移动的 revid+1 只会是这条重定向，所以校验页面创建和用户就够了。
    redirect_after_move = {}
    for item in reported_logs:
        if item["type"] != "move" or item["action"] not in ("move", "move_redir"):
            continue
        if not item.get("revid") or item.get("params", {}).get("suppressredirect"):
            continue
        redirect_after_move[item["revid"] + 1] = item

    new_rc_items = []
    for revision in new_revisions:
        if revision["revid"] in claimed_revids:
            continue

        moved = redirect_after_move.get(revision["revid"])
        if (moved is not None and revision["parentid"] == 0
                and revision["user"] == moved["user"]):
            continue

        # 新建页面在最近更改里 oldlen 就是 0，这一条不需要依赖最近更改；其余从查询表里取
        oldlen = 0 if revision["parentid"] == 0 else rc_oldlen_by_revid.get(revision["revid"])

        new_rc_items.append({
            "type": "new" if revision["parentid"] == 0 else "edit",
            "ns": revision["ns"],
            "title": revision["title"],
            "pageid": revision["pageid"],
            "revid": revision["revid"],
            "old_revid": revision["parentid"],
            "user": revision["user"],
            "timestamp": revision["timestamp"],
            "comment": revision["comment"],
            "newlen": revision["size"],
            "oldlen": oldlen,  # 最近更改漏掉这条修订时为 None，只显示当前字节数
        })

    for item in reported_logs:
        log_item = {
            "type": "log",
            "ns": item["ns"],
            "title": item["title"],
            # 优先用最近更改那一行的 pageid（rc_cur_id）；logevents 的 log_page 可能为 0，
            # 也可能因为页面删了又建而和 rc_cur_id 对不上
            "pageid": rc_pageid_by_revid.get(item.get("revid", 0)) or item.get("pageid", 0),
            "revid": item.get("revid", 0),
            "old_revid": 0,
            "user": item["user"],
            "timestamp": item["timestamp"],
            "comment": item.get("comment"),
            "newlen": 0,
            "oldlen": 0,
            "logtype": item["type"],
            "logaction": item["action"],
            "logparams": item.get("params", {}),
        }
        # 从最近更改补回 rcid，用于上传日志的特殊巡查链接；查不到就不加这个键，免得输出 rcid=None
        rcid = rcid_by_revid.get(item.get("revid", 0))
        if rcid:
            log_item["rcid"] = rcid
        new_rc_items.append(log_item)

    # 被监督隐藏的条目也参与排序，让它们出现在原本的时间位置上
    new_rc_items.extend(hidden_items)

    # 修订和日志分别按各自顺序取回，这里统一按时间排序
    new_rc_items.sort(key=lambda item: item["timestamp"])

    return new_rc_items, new_afl_items


state = initial_state()

if source == "allrevisions":
    fetch_bot_users()

print("启动成功", end='\n\n')

time.sleep(interval)

# 主循环
while True:
    loop_start_time = time.monotonic()  # 记录循环开始时间

    if source == "rc":
        new_rc_items, new_afl_items = poll_recent_changes(state)
    else:
        new_rc_items, new_afl_items = poll_revisions(state)

    is_new_rc = 1 if new_rc_items else 0
    is_new_afl = 1 if new_afl_items else 0

    if new_afl_items:
        # 合并单次操作产生的多个滥用日志项
        if len(new_afl_items) > 1:
            merged_afl_items = []
            # 仅检测用户、页面标题、时间戳是否一致
            groups = {}
            for afl_item in new_afl_items:
                key = (afl_item["user"], afl_item["title"], afl_item["timestamp"])
                if key not in groups:
                    groups[key] = []
                groups[key].append(afl_item)

            for key, items in groups.items():
                if len(items) == 1:
                    merged_afl_items.append(items[0])
                else:
                    # 若有revid，代表这个编辑成功做出，那么其对应的滥用日志项一定都有相同的revid，因此不合并revid
                    filters = [item["filter"] for item in items]
                    results = [item["result"] for item in items]

                    selected_result = ",".join(results)
                    for result in AF_RESULT_ORDER_MAP:
                        if result in results:
                            selected_result = result
                            break

                    # 包含全部过滤器名称和最高级别的操作名称
                    merged_item = items[0].copy()
                    merged_item["filter"] = "、".join(filters)
                    merged_item["result"] = selected_result
                    merged_afl_items.append(merged_item)

            new_afl_items = merged_afl_items

    # 输出内容
    if is_new_rc == 1 and is_new_afl == 0:  # 仅最近更改
        for rc_item in new_rc_items:
            print_rc(rc_item)

    elif is_new_rc == 0 and is_new_afl == 1:  # 仅滥用日志
        for afl_item in new_afl_items:
            print_afl(afl_item)

    elif is_new_rc == 1 and is_new_afl == 1:  # 同时存在最近更改和滥用日志
        for merged_item in merge_abuse_log(new_rc_items, new_afl_items):  # 最终输出
            if 'type' in merged_item:
                print_rc(merged_item)
            else:
                print_afl(merged_item)

    # 确保每次循环之间有固定的间隔
    loop_time = time.monotonic() - loop_start_time
    if loop_time < interval:
        time.sleep(interval - loop_time)

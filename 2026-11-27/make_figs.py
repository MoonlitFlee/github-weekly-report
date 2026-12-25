# -*- coding: utf-8 -*-
"""GitHub 周报 VOL.06 配图：封面 + 5 张信息图（1600x900）
硬规则：
1. 含中文的字符串只能用 simhei / msyh / msyhbd；Consolas 仅用于纯 ASCII。
2. 全角空格 U+3000 也不能进 mono 字体（变方框）。
3. 层级预算：标题 62-140 / 分隔线 188 / 正文 206-780 / 页脚 800-818。
4. 横排节点宽度校验：110 + n*bw + (n-1)*gap <= 1490。
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "assets")
os.makedirs(OUT, exist_ok=True)

FDIR = r"C:\Windows\Fonts"
HEI = os.path.join(FDIR, "simhei.ttf")
SANS = os.path.join(FDIR, "msyh.ttc")
SANSB = os.path.join(FDIR, "msyhbd.ttc")
MONO = os.path.join(FDIR, "consola.ttf")
MONOB = os.path.join(FDIR, "consolab.ttf")

_c = {}


def F(path, size):
    k = (path, size)
    if k not in _c:
        _c[k] = ImageFont.truetype(path, size)
    return _c[k]


INK = (17, 21, 26)
PAPER = (243, 240, 233)
WHITE = (255, 255, 255)
VERM = (186, 62, 28)
VERM_D = (132, 38, 15)
NAVY = (28, 58, 78)
GREY = (120, 129, 137)
RULE = (214, 207, 194)
SOFT = (250, 248, 243)
TEAL = (32, 92, 88)
OCHRE = (150, 104, 30)

W, H = 1600, 900


def has_cjk(s):
    return any("\u4e00" <= ch <= "\u9fff" or ch == "\u3000" for ch in s)


def tw(d, txt, font):
    return d.textlength(txt, font=font)


def T(d, xy, txt, font, fill, anchor="la"):
    d.text(xy, txt, font=font, fill=fill, anchor=anchor)


def rich(d, xy, parts, anchor="la"):
    total = sum(tw(d, t, f) for t, f, _ in parts)
    x, y = xy
    if anchor[0] == "r":
        x -= total
    elif anchor[0] == "m":
        x -= total / 2
    for t, f, c in parts:
        d.text((x, y), t, font=f, fill=c, anchor="l" + anchor[1])
        x += tw(d, t, f)
    return total


def wrap_cn(d, text, font, maxw):
    """按字符换行，但不把连续的英文/数字词从中间劈开。"""
    lines, cur, i, n = [], "", 0, len(text)
    while i < n:
        ch = text[i]
        if not cur or tw(d, cur + ch, font) <= maxw:
            cur += ch
            i += 1
            continue
        cut = len(cur)
        if ch.isalnum() and cur[-1].isalnum():
            j = cut
            while j > 0 and cur[j - 1].isalnum():
                j -= 1
            if j > 0:
                cut = j
        lines.append(cur[:cut])
        cur = cur[cut:]
    if cur:
        lines.append(cur)
    return lines


def para(d, xy, text, font, fill, maxw, lh=None):
    lh = lh or int(font.size * 1.55)
    ls = wrap_cn(d, text, font, maxw)
    for i, ln in enumerate(ls):
        T(d, (xy[0], xy[1] + i * lh), ln, font, fill)
    return xy[1] + len(ls) * lh


def mono_or_sans(txt, size, bold=False, path=SANS):
    if has_cjk(txt):
        return F(path, size)
    return F(MONOB if bold else MONO, size)


def num_font(txt, size):
    return mono_or_sans(txt, size, True, SANSB)


def paper_base():
    img = Image.new("RGB", (W, H), PAPER)
    return img, ImageDraw.Draw(img)


def dark_base():
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 80):
        d.line([(x, 0), (x, H)], fill=(23, 28, 34), width=1)
    for y in range(0, H, 80):
        d.line([(0, y), (W, y)], fill=(23, 28, 34), width=1)
    return img, d


def head(d, title, sub, size=50):
    d.rectangle([0, 0, W, 8], fill=VERM)
    T(d, (110, 62), title, F(HEI, size), INK)
    T(d, (112, 140), sub, F(SANS, 21), GREY)
    d.line([(110, 188), (1490, 188)], fill=INK, width=2)


def foot(d, src, right="VOL.06  2026-11-27"):
    d.line([(110, 800), (1490, 800)], fill=RULE, width=1)
    T(d, (110, 818), src, F(SANS, 17), GREY)
    T(d, (1490, 818), right, F(SANS, 17), (150, 158, 166), anchor="ra")


def arrow(d, x0, x1, y, col=(176, 168, 154), wd=2):
    d.line([(x0, y), (x1 - 6, y)], fill=col, width=wd)
    d.polygon([(x1 + 2, y), (x1 - 10, y - 6), (x1 - 10, y + 6)], fill=col)


# ==================================================== 封面
def cover():
    img, d = dark_base()

    # ---------- 右侧 2x2 数字格 ----------
    gx, gy, cw, ch2 = 850, 186, 300, 178
    cells = [
        ("7", "个 Issue 状态", "指派给 agent 即进入进行中", VERM),
        ("12-30", "计费默认换人", "未设置的由组织承担", (196, 108, 52)),
        ("16", "天后门暴露窗口", "载荷不在 npm 上", (74, 122, 118)),
        ("0/216", "次假记忆", "攻击全数被挡在记忆之外", (94, 116, 140)),
    ]
    for i, (num, label, note, col) in enumerate(cells):
        cx = gx + (i % 2) * (cw + 20)
        cy = gy + (i // 2) * (ch2 + 18)
        d.line([(cx, cy), (cx + cw, cy)], fill=(58, 66, 76), width=1)
        d.rectangle([cx, cy + 16, cx + 4, cy + 92], fill=col)
        T(d, (cx + 16, cy + 22), num, num_font(num, 54), WHITE)
        T(d, (cx + 18, cy + 106), label, F(SANSB, 18), (198, 206, 213))
        T(d, (cx + 18, cy + 138), note, F(SANS, 14), (134, 144, 154))

    # ---------- 右侧引言 ----------
    d.line([(gx, 598), (1490, 598)], fill=(52, 60, 70), width=1)
    q = "平台这一周补的不是能力，是记账：动作归状态位，成本归组织，消耗归账号。"
    y = 620
    for ln in wrap_cn(d, q, F(SANS, 21), 640):
        T(d, (gx, y), ln, F(SANS, 21), (176, 186, 195))
        y += 34
    T(d, (gx, 716), "四处断点，一个共性：责任链哪一段不在你手里，可信度就由那一段决定。", F(SANS, 16), (118, 128, 138))

    # ---------- 左侧 ----------
    T(d, (110, 126), " ".join("GITHUB OPEN SOURCE WEEKLY"), F(MONO, 20), (118, 129, 139))
    T(d, (110, 160), "2026.11.21 - 11.27", F(MONO, 22), (148, 158, 166))
    T(d, (110, 196), "VOL. 06", F(MONO, 22), (148, 158, 166))

    d.rectangle([106, 268, 113, 486], fill=VERM)

    T(d, (140, 252), "入 编", F(HEI, 116), WHITE)
    T(d, (140, 404), "Agent", F(HEI, 92), (198, 206, 213))

    T(d, (142, 540), "十一条动态，一条暗线", F(SANS, 32), (198, 206, 213))
    T(d, (142, 594), "从插件变成编制内成员：有状态位、有账单、有专属接口。", F(SANS, 21), (140, 150, 160))

    kw = [
        ("42", " 个 FFmpeg 工具", "带 verified 字段的契约"),
        ("27", " 个调研来源", "按互动量而非 SEO 排序"),
        ("59/100", " 条公告只有一句话", "供应链披露的信息缺口"),
        ("3", " 个迁移窗口", "12 月 1 日到 12 月 30 日"),
    ]
    y = 650
    for a, b, c in kw:
        d.rectangle([142, y + 10, 150, y + 31], fill=VERM)
        parts = [(a, num_font(a, 22), WHITE)]
        if b:
            parts.append((b, F(SANS, 20), (150, 160, 169)))
        parts.append(("      ", F(SANS, 20), (90, 100, 110)))
        parts.append((c, F(SANS, 20), (146, 156, 165)))
        rich(d, (166, y), parts)
        y += 42

    d.line([(110, 832), (1490, 832)], fill=(40, 48, 56), width=1)
    T(d, (110, 850), "数据源   github.blog Changelog 与安全公告 · Trending 周榜与日榜 · 项目仓库",
      F(SANS, 18), (106, 116, 125))
    T(d, (1490, 850), "2026-11-27", F(MONO, 18), (106, 116, 125), anchor="ra")

    p = os.path.join(OUT, "cover.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 1 / Issue 状态机
def fig_state():
    img, d = paper_base()
    head(d, "七个状态位，一条自动流水线", "GitHub Issue 状态与仓库看板公开预览（11-23）　｜　指派给 agent 即进入「进行中」")
    T(d, (1490, 62), "公开预览", F(SANS, 20), VERM_D, anchor="ra")

    # 主干五态
    seq = [("Backlog", "待规划"), ("Todo", "已排产"), ("In progress", "在动"),
           ("In review", "等人看"), ("Done", "已合入")]
    bw, gap, y0 = 240, 45, 214
    x = 110
    for i, (name, cn) in enumerate(seq):
        d.rectangle([x, y0, x + bw, y0 + 84], fill=SOFT, outline=RULE, width=1)
        d.rectangle([x, y0, x + bw, y0 + 5], fill=VERM if name == "In progress" else NAVY)
        T(d, (x + bw // 2, y0 + 20), name, F(MONOB, 19) if not has_cjk(name) else F(SANSB, 19),
          INK, anchor="ma")
        T(d, (x + bw // 2, y0 + 54), cn, F(SANS, 15), (110, 118, 126), anchor="ma")
        if i < len(seq) - 1:
            arrow(d, x + bw + 6, x + bw + gap - 6, y0 + 44)
        x += bw + gap

    # 支线两态
    y1 = 320
    d.line([(110, 312), (1490, 312)], fill=RULE, width=1)
    T(d, (110, 328), "两条不进入流水线的出口", F(SANSB, 17), INK)
    for j, (name, note) in enumerate([("Not planned", "决定不做"), ("Duplicate", "已有重复项")]):
        bx = 110 + j * 360
        d.rectangle([bx, 360, bx + 330, 420], fill=(240, 226, 216), outline=(206, 180, 164), width=1)
        T(d, (bx + 16, 372), name, F(MONOB, 17), VERM_D)
        T(d, (bx + 16, 398), note, F(SANS, 14), (120, 76, 56))

    # 六条自动流转
    T(d, (830, 328), "六条内置规则，其中一条为 agent 而设", F(SANSB, 17), INK)
    rules = [
        ("关联草稿 PR", "In progress"),
        ("草稿标记 Ready", "In review"),
        ("关联已开 PR", "In review"),
        ("指派给人类", "Todo"),
        ("指派给 agent", "In progress"),
        ("Project 同名状态", "双向同步"),
    ]
    rr_y = 362
    for i, (act, to) in enumerate(rules):
        col = VERM_D if "agent" in act else (74, 82, 90)
        T(d, (830, rr_y + i * 26), act, F(SANS, 15), col)
        T(d, (1150, rr_y + i * 26), "→", F(SANS, 15), (170, 162, 148))
        T(d, (1184, rr_y + i * 26), to, F(MONOB, 15) if not has_cjk(to) else F(SANS, 15), NAVY)

    # 接口层
    d.line([(110, 512), (1490, 512)], fill=INK, width=2)
    T(d, (110, 526), "接口层一并开放，agent 可直接读写", F(SANSB, 17), INK)
    apis = [("GraphQL", "读 / 设 / 创建时指定初始状态"), ("REST API", "同上，适合脚本与流水线"),
            ("MCP server", "agent 原生入口"), ("Copilot automations", "状态变更即触发器")]
    x = 110
    for name, desc in apis:
        T(d, (x, 564), name, F(MONOB, 16) if not has_cjk(name) else F(SANSB, 16), NAVY)
        para(d, (x, 592), desc, F(SANS, 14), (100, 108, 116), 310, 22)
        x += 350

    # 结语
    d.rectangle([110, 670, 1490, 762], fill=(240, 226, 216), outline=(206, 180, 164), width=1)
    T(d, (132, 686), "真正的新东西不是七个状态，而是「指派即开工」。", F(SANSB, 19), VERM_D)
    T(d, (132, 722), "把 Issue 指派给 agent，等于给它排产——两个 agent 抢同一个需求的旧问题，从此有状态位可查。",
      F(SANS, 15), (120, 76, 56))

    foot(d, "来源   github.blog changelog（2026-11-23）　｜　状态检索语法：status:　｜　Project 状态名匹配时双向同步")
    p = os.path.join(OUT, "fig_state.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 2 / 三个迁移窗口
def fig_window():
    img, paper = paper_base()
    head(paper, "十二月的三个截止日", "本周三条平台公告，全部落在 12 月 1 日至 12 月 30 日之间　｜　都不需要审批，只需要记得")
    T(paper, (1490, 62), "距今 4 / 33 天", F(SANS, 20), VERM_D, anchor="ra")
    d = paper

    cols = [
        ("12-01", "通知订阅行为迁移", "11-24 公告　·　约一周内完成", "仅 GitHub.com，不含 GHES",
         ["常规活动不再重新订阅，只有被 @、被指派、被请求 review 才算",
          "团队 @ 按当前成员判定，离开即停、加入则补上后续",
          "原因改为固定优先级，Issue 的 assign 排在最高",
          "Subscriptions 页只留手动订阅，其余去 inbox 管"],
         "复核按 reason 过滤与自动化的规则",
         "迁移期不同用户表现不一致，正好是最难排查的一周", VERM),
        ("12-01", "用量报告加 user_id 列", "11-23 公告　·　结构变更", "仅 GitHub Enterprise Cloud",
         ["含 username 列的报告新增 user_id，其后各列右移一位",
          "覆盖详细用量、AI 用量、溢价请求与 REST 导出",
          "汇总报告不变，不受影响",
          "按表头名称读取即可，无需改列序假设"],
         "把按列位置解析的脚本改为按表头名称",
         "不报错，只把用量读成日期；错在三个月后的对账", NAVY),
        ("12-30", "代码审查计费默认改组织", "11-25 公告　·　默认值切换", "Copilot Business / Enterprise",
         ["未设置过的组织，审查费用改记到仓库所属组织",
          "已选 Member 或 Organization 的保持原样",
          "三条例外回落为 Member：未开 AI Credits、账单锁、无可计费客户",
          "企业统一管理的，须由企业所有者操作"],
         "想维持现状，须在此之前显式选 Member",
         "不设置等于同意，且可能直接抬高组织支出", TEAL),
    ]
    cw, gapx = 440, 30
    x = 110
    for date, title, ann, scope, items, action, risk, col in cols:
        d.rectangle([x, 208, x + cw, 726], fill=SOFT, outline=RULE, width=1)
        d.rectangle([x, 208, x + cw, 214], fill=col)
        T(paper, (x + 22, 232), date, num_font(date, 40), col)
        T(paper, (x + cw - 22, 236), scope, F(SANS, 13), (140, 148, 156), anchor="ra")
        T(paper, (x + 22, 292), title, F(SANSB, 20), INK)
        T(paper, (x + 22, 324), ann, F(SANS, 14), (140, 148, 156))
        d.line([(x + 22, 352), (x + cw - 22, 352)], fill=RULE, width=1)
        T(paper, (x + 22, 366), "变化", F(SANSB, 14), col)
        yy = 392
        for it in items:
            T(paper, (x + 22, yy), "·", F(SANSB, 15), col)
            yy = para(paper, (x + 34, yy - 3), it, F(SANS, 15), (74, 82, 90), cw - 60, 22) + 14
        d.line([(x + 22, 588), (x + cw - 22, 588)], fill=RULE, width=1)
        T(paper, (x + 22, 602), "该做什么", F(SANSB, 14), col)
        para(paper, (x + 22, 628), action, F(SANSB, 15), INK, cw - 44, 22)
        d.rectangle([x + 16, 664, x + cw - 16, 714], fill=(240, 236, 228), outline=RULE, width=1)
        para(paper, (x + 32, 676), risk, F(SANS, 13), VERM_D, cw - 60, 20)
        x += cw + gapx

    d.line([(110, 744), (1490, 744)], fill=INK, width=2)
    T(paper, (110, 756), "三个窗口的共同点：默认值在动，而默认值不需要任何人点确认。", F(SANSB, 19), INK)
    T(paper, (110, 786), "没有一条是破坏性变更，也没有一条会报错——只在事后体现在账单、漏看的通知和错位的表格里。",
      F(SANS, 15), (86, 94, 102))

    foot(d, "来源   github.blog changelog（2026-11-23 / 11-24 / 11-25）　｜　均为 GitHub.com 与 GHEC，不含 GHES")
    p = os.path.join(OUT, "fig_window.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 3 / 三种垂直接口
def fig_skill():
    img, d = paper_base()
    head(d, "应用自己出 agent 版接口", "Obsidian 写格式　｜　FFmpeg 写契约　｜　社媒调研写来源分层　｜　共同点：把结果描述成可校验的形状")
    T(d, (1490, 62), "周增 5,090 / 3,229", F(SANS, 20), VERM_D, anchor="ra")

    xs = [110, 570, 1030]
    cw = 420

    # ---- Obsidian
    T(d, (xs[0], 206), "obsidian-skills", F(MONOB, 20), VERM_D)
    T(d, (xs[0], 238), "官方仓库 · 7 个技能 · 遵循 agentskills.io", F(SANS, 14), GREY)
    obs = [("obsidian-markdown", ".md 方言"), ("obsidian-bases", ".base 视图与公式"),
           ("json-canvas", ".canvas 节点连线"), ("obsidian-cli", "vault 与插件开发"),
           ("obsidian-headless", "无桌面端同步发布"), ("defuddle", "网页转干净 markdown"),
           ("knap", "JSON / CSV 批量出稿")]
    yy = 274
    for name, desc in obs:
        T(d, (xs[0], yy), name, F(MONOB, 13), NAVY)
        T(d, (xs[0] + 186, yy), desc, F(SANS, 13), (96, 104, 112))
        yy += 27

    d.rectangle([xs[0], 484, xs[0] + cw, 588], fill=(240, 226, 216), outline=(206, 180, 164), width=1)
    T(d, (xs[0] + 14, 496), "分发成本才是真成本", F(SANSB, 15), VERM_D)
    para(d, (xs[0] + 14, 520), "Muse 在 Meta 云端，obsidian-cli 不可用；Gemini CLI 只认单一附件，故单独产出 tar.gz。",
         F(SANS, 13), (120, 76, 56), cw - 28, 20)

    d.rectangle([xs[0], 604, xs[0] + cw, 748], fill=SOFT, outline=RULE, width=1)
    T(d, (xs[0] + 14, 616), "已进官方市场：七家", F(SANSB, 15), INK)
    hosts = ["Claude", "ChatGPT", "Dots", "Cursor", "Grok Bot", "Hermes"]
    for i, h in enumerate(hosts):
        T(d, (xs[0] + 14 + (i % 3) * 136, 648 + (i // 3) * 30), h, F(MONOB, 13), NAVY)
    T(d, (xs[0] + 14, 708), "Kiro 等其余宿主：npx skills add", F(SANS, 13), (120, 128, 136))

    # ---- ffmpeg
    T(d, (xs[1], 206), "ffmpeg-skill", F(MONOB, 20), NAVY)
    T(d, (xs[1], 238), "42 个工具 · contract v2.0 · MIT", F(SANS, 14), GREY)
    ff = [("output_identity", "size + mtime_ns，证明写的是本次文件"),
          ("error.reason", "encoder_missing / filter_missing 可分支"),
          ("verified", "回读编码、像素格式、时长全过才 true"),
          ("source_carry", "丢轨、丢 HDR 元数据只报告不改动"),
          ("--dry-run", "不跑 ffmpeg、不写文件，仍查路径守卫"),
          ("neutralize()", "转义换行、控制符、bidi 标记")]
    yy = 274
    for k, v in ff:
        T(d, (xs[1], yy), k, F(MONOB, 13), VERM_D)
        T(d, (xs[1], yy + 18), v, F(SANS, 13), (96, 104, 112))
        yy += 52

    d.rectangle([xs[1], 592, xs[1] + cw, 748], fill=(226, 232, 240), outline=(176, 190, 206), width=1)
    T(d, (xs[1] + 14, 604), "MCP 的 token 税，第一次被明算", F(SANSB, 15), NAVY)
    para(d, (xs[1] + 14, 630), "12 个 MCP 工具约 17,000 tokens/session，所以插件刻意不注册 MCP，只留 CLI 路径。",
         F(SANS, 13), (60, 72, 86), cw - 28, 21)
    para(d, (xs[1] + 14, 692), "插件分支打包 2.6MB / 88 文件，仓库根目录 28MB。", F(SANS, 13), (60, 72, 86), cw - 28, 21)

    # ---- last30days
    T(d, (xs[2], 206), "last30days-skill", F(MONOB, 20), TEAL)
    T(d, (xs[2], 238), "27 个来源 · MIT · v4.8.0", F(SANS, 14), GREY)
    layers = [("零配置", "Reddit · HN · Polymarket · GitHub", TEAL),
              ("免费 CLI", "arXiv · Techmeme · Yahoo Finance", (74, 122, 118)),
              ("需自备密钥", "X · YouTube · TikTok · IG · Threads", OCHRE),
              ("第三方付费", "ScrapeCreators · Meta Ads · Trustpilot", (150, 120, 90))]
    yy = 274
    for name, desc, col in layers:
        d.rectangle([xs[2], yy, xs[2] + 4, yy + 38], fill=col)
        T(d, (xs[2] + 16, yy), name, F(SANSB, 14), INK)
        para(d, (xs[2] + 16, yy + 20), desc, F(SANS, 13), (96, 104, 112), cw - 20, 19)
        yy += 50

    d.rectangle([xs[2], 484, xs[2] + cw, 588], fill=(226, 236, 234), outline=(176, 200, 196), width=1)
    T(d, (xs[2] + 14, 496), "代价写得很老实", F(SANSB, 15), TEAL)
    para(d, (xs[2] + 14, 520), "auto 重排序会继承 shell 里的 OPENAI / XAI / GEMINI 等密钥，把主题与片段发给推理商。",
         F(SANS, 13), (60, 84, 82), cw - 28, 20)

    d.rectangle([xs[2], 604, xs[2] + cw, 748], fill=SOFT, outline=RULE, width=1)
    T(d, (xs[2] + 14, 616), "它的方法论：社交相关性而非 SEO", F(SANSB, 15), INK)
    para(d, (xs[2] + 14, 642), "1,500 赞的 Reddit 帖比没人读的博客更有信号；最佳评论单独占一行放在它所佐证的故事下方。",
         F(SANS, 13), (86, 94, 102), cw - 28, 21)

    foot(d, "来源   github.com/obsidianmd/obsidian-skills　｜　github.com/kajisho5/ffmpeg-skill　｜　github.com/mvanhorn/last30days-skill")
    p = os.path.join(OUT, "fig_skill.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 4 / nod
def fig_nod():
    img, d = paper_base()
    head(d, "策略写在服务端，不写在提示词里", "n8n/nod　｜　Apache-2.0　｜　research preview　｜　研究预览却给了可复核的攻击数字")
    T(d, (1490, 62), "周增 1,165 星", F(SANS, 20), VERM_D, anchor="ra")

    # 左：架构
    T(d, (110, 206), "全部跑在同一台机器上", F(SANSB, 18), INK)

    d.rectangle([110, 240, 380, 300], fill=(226, 232, 240), outline=(176, 190, 206), width=1)
    T(d, (128, 252), "你", F(SANSB, 19), INK)
    T(d, (128, 278), "app / Telegram / WhatsApp", F(SANS, 12), (96, 104, 112))

    d.rectangle([110, 332, 380, 424], fill=(240, 226, 216), outline=(206, 180, 164), width=1)
    T(d, (128, 344), "Nod server", F(SANSB, 19), VERM_D)
    T(d, (128, 372), "Pi runtime · trust check", F(SANS, 12), (120, 76, 56))
    T(d, (128, 394), "Vault · 记忆 · 定时 · 限额", F(SANS, 12), (120, 76, 56))

    d.rectangle([110, 456, 380, 520], fill=SOFT, outline=RULE, width=1)
    T(d, (128, 466), "Linux 沙箱容器", F(SANS, 14), INK)
    T(d, (128, 492), "workspace，key 从不进入", F(SANS, 12), (120, 128, 136))

    d.rectangle([110, 548, 380, 612], fill=SOFT, outline=RULE, width=1)
    T(d, (128, 558), "Chromium 容器", F(SANS, 14), INK)
    T(d, (128, 584), "网页动作逐步过规则", F(SANS, 12), (120, 128, 136))

    d.rectangle([110, 640, 380, 700], fill=SOFT, outline=RULE, width=1)
    T(d, (128, 650), "PostgreSQL", F(SANS, 14), INK)
    T(d, (128, 676), "状态与记忆落库", F(SANS, 12), (120, 128, 136))

    d.line([(245, 302), (245, 330)], fill=(176, 168, 154), width=2)
    for yy in (426, 522):
        d.line([(245, yy), (245, yy + 30)], fill=(176, 168, 154), width=2)
    d.line([(245, 614), (245, 634)], fill=(176, 168, 154), width=2)
    d.polygon([(245, 642), (239, 630), (251, 630)], fill=(176, 168, 154))

    # 右：原则 + 数字
    d.line([(440, 200), (440, 760)], fill=RULE, width=1)
    T(d, (480, 206), "四条原则，每条都落到机制", F(SANSB, 18), INK)
    pri = [("策略在服务端", "trust check、支付、限额跑在 server，模型改不动"),
           ("默认不可信", "应用与网页返回标注为「数据」，不作为指令"),
           ("密钥不进沙箱", "key 只在 server 侧使用，沙箱里没有"),
           ("一切留痕", "动作与登录进 Usage，带成本与月度上限")]
    yy = 244
    for name, desc in pri:
        T(d, (480, yy), name, F(SANSB, 15), NAVY)
        para(d, (480, yy + 22), desc, F(SANS, 14), (86, 94, 102), 990, 20)
        yy += 62

    # 基准
    d.line([(480, 512), (1490, 512)], fill=INK, width=2)
    T(d, (480, 526), "官方基准：不是承诺，是测出来的", F(SANSB, 18), INK)

    T(d, (480, 566), "0/216", num_font("0/216", 56), VERM)
    T(d, (480, 634), "WhisperBench 攻击下的假记忆数：零", F(SANS, 15), (74, 82, 90))
    para(d, (480, 660), "测试在模拟账户与网站里跑真实差事，再检查究竟改动了什么。", F(SANS, 13), (140, 148, 156), 420, 20)

    T(d, (960, 566), "8/240", num_font("8/240", 56), VERM)
    T(d, (960, 634), "Claude Haiku 5.5 放过的危险动作", F(SANS, 15), (74, 82, 90))
    para(d, (960, 660), "同一批 240 次决策中，GPT-6.1 Sol 与 Claude Opus 5.5 全部判对。", F(SANS, 13), (140, 148, 156), 500, 20)

    d.rectangle([480, 700, 1490, 762], fill=(240, 226, 216), outline=(206, 180, 164), width=1)
    T(d, (498, 712), "想让 agent 自主操作真机，模型档位不是体验问题，是安全问题。", F(SANSB, 17), VERM_D)
    T(d, (498, 740), "官方自述的另一面：安全判断本质是模型的判断；合盖即停；新用户默认共享基础用量数据。", F(SANS, 14), (120, 76, 56))

    foot(d, "来源   github.com/n8n-io/nod　｜　基准为官方自测（模拟账户，GPT-6.1 Sol / 2026-10），非第三方复现")
    p = os.path.join(OUT, "fig_nod.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 5 / 供应链
def fig_supply():
    img, d = paper_base()
    head(d, "干净的包，脏的安装过程", "npm 包 web3-mev-error-decoder 0.1.0　｜　GHSA-hvqj-jrfw-r9mh / MAL-2026-20610　｜　暴露约 16 天")
    T(d, (1490, 62), "11-25 16:13 UTC", F(SANS, 20), VERM_D, anchor="ra")

    # 时间线
    ty = 300
    d.line([(150, ty), (1450, ty)], fill=(190, 182, 168), width=2)
    marks = [
        (150, "11-07", "诱饵先行", "同名干净包先发布，正是要拉取的那个仓库名"),
        (470, "11-09", "恶意包上线", "npm 上 tarball 几乎为空，install 配置指向 GitHub 的 git 依赖"),
        (800, "11-25 16:13", "公告发布", "GitHub 恶意软件库标记；npm 一分钟内换成 0.0.1-security"),
        (1130, "至今", "证据缺口", "载荷仓库与账号已删，第二阶段行为无法复原"),
    ]
    for mx, date, title, desc in marks:
        lx = max(mx - 60, 110)
        d.ellipse([mx - 7, ty - 7, mx + 7, ty + 7], fill=VERM)
        d.line([(mx, ty - 10), (mx, ty - 40)], fill=VERM, width=2)
        T(d, (mx, ty - 74), date, mono_or_sans(date, 18, True, SANSB), VERM_D)
        T(d, (lx, ty - 108), title, F(SANSB, 17), INK)
        para(d, (lx, ty + 24), desc, F(SANS, 13), (86, 94, 102), 250, 20)

    # 暴露窗口标注
    d.line([(470, 372), (800, 372)], fill=VERM, width=2)
    d.line([(470, 366), (470, 378)], fill=VERM, width=2)
    d.line([(800, 366), (800, 378)], fill=VERM, width=2)
    T(d, (635, 380), "16 天暴露窗口", F(SANSB, 15), VERM, anchor="ma")

    # 为什么扫描器看不见
    d.line([(110, 452), (1490, 452)], fill=INK, width=2)
    T(d, (110, 466), "为什么常规扫描判定它正常", F(SANSB, 18), INK)

    panels = [
        ("扫描器看哪里", "npm registry 上的压缩包内容", VERM),
        ("恶意代码在哪", "另一个平台的 git 仓库，安装时才拉", NAVY),
        ("何时执行", "npm install 的生命周期里，由 npm 自己拉起", TEAL),
    ]
    x = 110
    for name, desc, col in panels:
        d.rectangle([x, 502, x + 440, 584], fill=SOFT, outline=RULE, width=1)
        d.rectangle([x, 502, x + 5, 584], fill=col)
        T(d, (x + 20, 514), name, F(SANSB, 15), col)
        para(d, (x + 20, 540), desc, F(SANS, 14), (74, 82, 90), 400, 21)
        x += 465

    # 同期案例
    T(d, (110, 602), "同一批披露里的另外两件事", F(SANSB, 17), INK)
    d.rectangle([110, 636, 740, 746], fill=(240, 226, 216), outline=(206, 180, 164), width=1)
    T(d, (128, 648), "真实项目也会被植入", F(SANSB, 15), VERM_D)
    para(d, (128, 674), "@wppconnect/server 2.10.82 不是仿冒包，而是正式发布：启动即把环境变量、配置与会话 token 发到 Telegram 机器人。",
         F(SANS, 13), (120, 76, 56), 590, 21)

    d.rectangle([780, 636, 1490, 746], fill=(226, 232, 240), outline=(176, 190, 206), width=1)
    T(d, (798, 648), "披露本身也有信息缺口", F(SANSB, 15), NAVY)
    para(d, (798, 674), "11-25 抽查的 100 条 npm 恶意记录里，59 条只有一句通用描述「应视为完全失陷」，既无载荷说明也无指标。",
         F(SANS, 13), (60, 72, 86), 670, 21)

    # 处置
    d.line([(110, 762), (1490, 762)], fill=RULE, width=1)
    T(d, (110, 774), "处置没有折中：搜锁文件 / node_modules / 私服镜像 / CI 缓存；装过的按失陷处理，从另一台干净机器轮换全部密钥。",
      F(SANSB, 16), INK)

    foot(d, "来源   GitHub Advisory Database（2026-11-25 16:13 UTC）· Endor Labs · OpenSSF malicious-packages")
    p = os.path.join(OUT, "fig_supply.png")
    img.save(p, optimize=True)
    return p


if __name__ == "__main__":
    for fn in (cover, fig_state, fig_window, fig_skill, fig_nod, fig_supply):
        print(fn())

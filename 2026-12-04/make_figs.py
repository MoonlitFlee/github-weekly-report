# -*- coding: utf-8 -*-
"""GitHub 周报 VOL.07 配图：封面 + 5 张信息图（1600x900）
硬规则：
1. 含中文的字符串只能用 simhei / msyh / msyhbd；Consolas 仅用于纯 ASCII。
2. 全角空格 U+3000、≥、× 等符号也不能进 mono 字体（变方框）。
3. 层级预算：标题 62-140 / 分隔线 188 / 正文 206-780 / 页脚 800-818。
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


def foot(d, src, right="VOL.07  2026-12-04"):
    d.line([(110, 800), (1490, 800)], fill=RULE, width=1)
    T(d, (110, 818), src, F(SANS, 17), GREY)
    T(d, (1490, 818), right, F(SANS, 17), (150, 158, 166), anchor="ra")


def band(d, y0, y1, title, lines, fill=(240, 226, 216), stroke=(206, 180, 164),
         size=15, lh=26):
    d.rectangle([110, y0, 1490, y1], fill=fill, outline=stroke, width=1)
    T(d, (132, y0 + 16), title, F(SANSB, 19), VERM_D)
    y = y0 + 52
    for ln in lines:
        para(d, (132, y), ln, F(SANS, size), (120, 76, 56), 1320, lh)
        y += lh * len(wrap_cn(d, ln, F(SANS, size), 1320))


# ==================================================== 封面
def cover():
    img, d = dark_base()

    # ---------- 右侧 2x2 数字格 ----------
    gx, gy, cw, chh = 880, 186, 292, 176
    cells = [
        ("8 个", "reviewer 同时看一个 PR", "Max 档：4 Sol + 2 Opus + 2 Astra", VERM),
        ("64 位", "十六进制，原来 40 位", "同一段内容长度 +60%", (196, 108, 52)),
        ("59.9%", "漏洞报告分诊覆盖率", "2024–25 年均值为 73.4%", (74, 122, 118)),
        ("4 / 2", "个恶意包", "npm 四个、PyPI 两对", (94, 116, 140)),
    ]
    for i, (num, label, note, col) in enumerate(cells):
        cx = gx + (i % 2) * (cw + 20)
        cy = gy + (i // 2) * (chh + 18)
        d.line([(cx, cy), (cx + cw, cy)], fill=(58, 66, 76), width=1)
        d.rectangle([cx, cy + 16, cx + 4, cy + 84], fill=col)
        T(d, (cx + 16, cy + 20), num, num_font(num, 46), WHITE)
        T(d, (cx + 18, cy + 96), label, F(SANSB, 16), (198, 206, 213))
        T(d, (cx + 18, cy + 128), note, F(SANS, 13), (134, 144, 154))

    # ---------- 右侧引言 ----------
    d.line([(gx, 596), (1490, 596)], fill=(52, 60, 70), width=1)
    q = "检查点往前挪，代价没有消失，只是从延迟换成了账单，和新的绕过手法。"
    y = 618
    for ln in wrap_cn(d, q, F(SANS, 21), 610):
        T(d, (gx, y), ln, F(SANS, 21), (176, 186, 195))
        y += 34
    T(d, (gx, 700), "四条主线，一个共性：判定越早，越像流程，越容易被流程骗过去。",
      F(SANS, 15), (118, 128, 138))

    # ---------- 左侧 ----------
    T(d, (110, 122), " ".join("GITHUB OPEN SOURCE WEEKLY"), F(MONO, 20), (118, 129, 139))
    T(d, (110, 156), "2026.11.28 - 12.04", F(MONO, 22), (148, 158, 166))
    T(d, (110, 192), "VOL. 07", F(MONO, 22), (148, 158, 166))

    d.rectangle([106, 262, 113, 470], fill=VERM)

    T(d, (140, 246), "闸 门 前 移", F(HEI, 116), WHITE)
    T(d, (140, 392), "Shift Left", F(HEI, 80), (198, 206, 213))

    T(d, (142, 524), "十一条动态，一条暗线", F(SANS, 32), (198, 206, 213))
    T(d, (142, 578), "把判定点搬到合并前、安装前、发布前。", F(SANS, 21), (140, 150, 160))

    kw = [
        ("4.9", " 个百分点", "同价位混模型的召回增益"),
        ("93.6%", " 命中概率", "三个独立 reviewer 各 60%"),
        ("40,440", " 份待分诊", "占全部报告的 37.6%"),
        ("1", " 条 .pth", "卸载之后仍在执行"),
    ]
    y = 646
    for a, b, c in kw:
        d.rectangle([142, y + 8, 150, y + 29], fill=VERM)
        parts = [(a, num_font(a, 21), WHITE), (b, F(SANS, 19), (150, 160, 169))]
        parts.append(("    ", F(SANS, 19), (90, 100, 110)))
        parts.append((c, F(SANS, 18), (146, 156, 165)))
        rich(d, (166, y), parts)
        y += 40

    d.line([(110, 832), (1490, 832)], fill=(40, 48, 56), width=1)
    T(d, (110, 850), "数据源   github.blog Changelog 与工程博客 · 趋势周榜与日榜 · GitHub Advisory Database",
      F(SANS, 18), (106, 116, 125))
    T(d, (1490, 850), "2026-12-04", F(MONO, 18), (106, 116, 125), anchor="ra")

    p = os.path.join(OUT, "cover.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 1 / SHA-256
def fig_hash():
    img, d = paper_base()
    head(d, "对象 ID 从 40 位变成 64 位", "SHA-256 Git 仓库公开预览（12-03）　｜　新建时二选一，建完不可改")
    T(d, (1490, 62), "公开预览", F(SANS, 20), VERM_D, anchor="ra")

    # ---- 左：长度对比 ----
    T(d, (110, 206), "SHA-1", F(SANSB, 21), NAVY)
    T(d, (196, 210), "现有仓库继续使用", F(SANS, 14), GREY)
    bx, by, bs, gap = 110, 240, 9, 1
    for i in range(40):
        d.rectangle([bx + i * (bs + gap), by, bx + i * (bs + gap) + bs, by + 30], fill=NAVY)
    T(d, (110, 282), "40 位十六进制", F(SANS, 14), (110, 118, 126))
    T(d, (250, 282), "3b18e512dba79e4c8300dd08aeb37f8e728b8dad", F(MONO, 13), (156, 164, 172))

    T(d, (110, 322), "SHA-256", F(SANSB, 21), INK)
    T(d, (238, 326), "新建仓库可选", F(SANS, 14), VERM)
    by2 = 356
    for i in range(64):
        d.rectangle([bx + i * (bs + gap), by2, bx + i * (bs + gap) + bs, by2 + 30], fill=VERM)
    T(d, (110, 398), "64 位十六进制", F(SANS, 14), (110, 118, 126))
    T(d, (250, 398), "同一段内容的 ID 长度增加 60%", F(SANS, 14), (110, 118, 126))

    # ---- 右：三项检查 ----
    T(d, (860, 206), "动手之前的三项检查", F(SANSB, 17), INK)
    checks = [
        ("Git 版本", "Git 2.30 及以上，并确认 libgit2 等实现同样支持"),
        ("两种长度", "读 API / webhook 对象 ID 的脚本要能处理两种长度"),
        ("查端点", "新建前用 REST 端点确认仓库实际使用的算法"),
    ]
    y = 244
    for tag, desc in checks:
        T(d, (860, y), tag, F(SANSB, 16), VERM_D)
        para(d, (860, y + 28), desc, F(SANS, 15), (74, 82, 90), 600, 24)
        y += 66

    # ---- 时间线 ----
    d.line([(110, 434), (1490, 434)], fill=RULE, width=1)
    T(d, (110, 446), "一条拖了六年的迁移", F(SANSB, 16), INK)
    tl = [("2020-12", "Git 2.30", "首次支持 SHA-256 仓库"),
          ("2026-12-03", "GitHub 给开关", "github.com 与 GHEC 数据驻留版"),
          ("Git 3.0", "默认 SHA-256", "新建仓库将默认使用")]
    x, ly = 110, 528
    for i, (when, what, note) in enumerate(tl):
        d.ellipse([x + 3, ly + 4, x + 13, ly + 14], fill=VERM if i == 1 else (176, 168, 154))
        T(d, (x, ly - 32), when, num_font(when, 15), INK)
        T(d, (x + 26, ly), what, F(SANSB, 15), INK)
        T(d, (x + 26, ly + 28), note, F(SANS, 13), (110, 118, 126))
        x += 470

    T(d, (110, 592), "现有仓库不会被迁移；github.com、GHEC 与 ghe.com 数据驻留版可用，GHES 不在范围内。",
      F(SANS, 14), (110, 118, 126))

    # ---- 结语 ----
    band(d, 630, 762, "真正的成本在第二项检查，而不是第一项。",
         ["SHA-1 的碰撞早就不只是理论问题，SHAttered 之后 Git 就给了 SHA-256，GitHub 到今年 12 月才给开关。",
          "但把 40 位当常量写死的脚本不会报错——它会把 64 位截成 40 位，然后安静地指向一个不存在的对象。"])

    foot(d, "来源   github.blog changelog（2026-12-03）　｜　现有仓库不迁移，仅新建时可选择　｜　需要 Git 2.30 及以上")
    p = os.path.join(OUT, "fig_hash.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 2 / 多 reviewer
def fig_review():
    img, d = paper_base()
    head(d, "一个人 60%，四个就是 97%", "Copilot code review 的新架构（11-30）　｜　同价位下，多个小模型胜过一个大模型", 46)
    T(d, (1490, 62), "工程博客", F(SANS, 20), VERM_D, anchor="ra")

    # ---- 左：概率阶梯 ----
    T(d, (110, 206), "独立重复的命中概率", F(SANSB, 16), INK)
    T(d, (110, 232), "p = 0.6，1 - (1 - p)^n", F(MONO, 15), GREY)
    rows = [("1 个", 0.600), ("2 个", 0.840), ("3 个", 0.936), ("4 个", 0.974)]
    maxw = 330
    y = 272
    for label, v in rows:
        T(d, (110, y + 4), label, F(SANS, 15), (74, 82, 90))
        d.rectangle([168, y, 168 + maxw, y + 26], fill=(232, 226, 215))
        d.rectangle([168, y, 168 + maxw * v, y + 26], fill=NAVY if v < 0.9 else VERM)
        T(d, (168 + maxw * v + 12, y + 4), "%.1f%%" % (v * 100), num_font("%.1f%%" % (v * 100), 16), INK)
        y += 44

    # ---- 左：混模型实测 ----
    d.line([(110, 462), (620, 462)], fill=RULE, width=1)
    T(d, (110, 474), "同价位的一次对照", F(SANSB, 15), INK)
    T(d, (110, 502), "4.9 pt", num_font("4.9 pt", 36), VERM_D)
    para(d, (110, 556), "ReviewBench 上，把预算压在 3 美元一次评审，改用两个模型混跑，关键缺陷召回从 61.3% 升到 66.2%。",
         F(SANS, 14), (74, 82, 90), 500, 23)
    para(d, (110, 606), "同模型重复到第四次，边际收益已经很小。", F(SANS, 14), (110, 118, 126), 500, 23)

    # ---- 右：三档 ----
    T(d, (700, 206), "三档配置（模型 × 聚合方式）", F(SANSB, 16), INK)
    tiers = [
        ("Lite", "4 × GPT-5.6 Luna", "投票", "约 4 分钟　·　1.1–1.2 条/评审", (74, 122, 118)),
        ("Balanced", "3 × GPT-6.1 Sol", "GPT-6 Astra 复核", "约 4 分钟　·　1.1–1.2 条/评审", NAVY),
        ("Max", "4 × Sol，2 × Opus 5.5，2 × Astra", "GPT-6.1 Sol 复核", "中位 12 分钟　·　p90 20 分钟", VERM),
    ]
    y = 240
    for name, models, agg, meta, col in tiers:
        d.rectangle([700, y, 1490, y + 132], fill=SOFT, outline=RULE, width=1)
        d.rectangle([700, y, 705, y + 132], fill=col)
        T(d, (724, y + 12), name, F(SANSB, 20), col)
        T(d, (724, y + 44), models, F(SANS, 15), INK)
        T(d, (724, y + 72), "聚合　" + agg, F(SANS, 14), (74, 82, 90))
        T(d, (724, y + 100), meta, F(SANS, 13), (110, 118, 126))
        y += 144

    # ---- 结语 ----
    band(d, 676, 762, "代价写在两处：钱和等待。",
         ["档间成本约 6 倍；Max 每评审留约 2 条 finding，Lite 与 Balanced 约 1.1–1.2 条——最后一档更适合合并前那一次。"])

    foot(d, "来源   github.blog 工程博客（2026-11-30）　｜　1.4M 个 PR 参与在线实验（9-16 至 10-7），Max 档另用 3 万条内部评审")
    p = os.path.join(OUT, "fig_review.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 3 / 投票阈值
def fig_vote():
    img, d = paper_base()
    head(d, "投票把噪声换成漏报", "同样的三条 finding，阈值一动，precision 与 recall 直接互换", 48)
    T(d, (1490, 62), "阈值实验", F(SANS, 20), VERM_D, anchor="ra")

    # ---- 表 ----
    T(d, (110, 206), "阈值 = 至少几个 reviewer 报同一问题才展示", F(SANSB, 16), INK)
    cols = [(110, "阈值"), (250, "真阳性"), (390, "误报"), (520, "Precision"), (700, "Recall")]
    for x, name in cols:
        T(d, (x, 240), name, F(SANSB, 14), (74, 82, 90))
    d.line([(110, 266), (1390, 266)], fill=INK, width=2)
    rows = [("1", "2", "1", "67%", "100%", (74, 82, 90)),
            ("2", "2", "0", "100%", "100%", VERM_D),
            ("3", "1", "0", "100%", "50%", (74, 82, 90))]
    y = 280
    for r in rows:
        for (x, _), v in zip(cols, r[:5]):
            T(d, (x, y), v, num_font(v, 20), r[5])
        d.line([(110, y + 40), (1390, y + 40)], fill=RULE, width=1)
        y += 54
    T(d, (110, y + 2), "阈值 2 是这张表里的最优解：误报清零，两条真缺陷都保住。", F(SANS, 14), (110, 118, 126))

    # ---- 两种聚合 ----
    T(d, (110, 476), "两种把多条 finding 收成一条的路子", F(SANSB, 16), INK)
    cards = [
        ("投票 voting", "去重后数票，低于阈值即抑制", "一次 LLM 调用，快、便宜", "奖励共识，噪声可控", (74, 122, 118), 110),
        ("Agentic 聚合", "由一个 agent 逐条复核", "能读 PR 未改动的文件", "慢、贵，但质量更高", VERM, 760),
    ]
    for name, how, gain, cost, col, x in cards:
        d.rectangle([x, 510, x + 630, 636], fill=SOFT, outline=RULE, width=1)
        d.rectangle([x, 510, x + 630, 514], fill=col)
        T(d, (x + 18, 524), name, F(SANSB, 17), col)
        T(d, (x + 18, 558), how, F(SANS, 14), (74, 82, 90))
        T(d, (x + 18, 586), gain, F(SANS, 14), (110, 118, 126))
        T(d, (x + 18, 612), cost, F(SANSB, 14), (74, 82, 90))

    # ---- 结语 ----
    band(d, 660, 762, "例子里的第三条 finding 值得记住。",
         ["「缺失商品会崩」——PR 没动 src/api/products.py，但那个文件里早就有 404 守卫。阈值 1 时它被报出来，阈值 2 时被投掉。"])

    foot(d, "来源   github.blog 工程博客（2026-11-30）　｜　示例 PR 改的是 src/catalog/service.py")
    p = os.path.join(OUT, "fig_vote.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 4 / PVR
def fig_pvr():
    img, d = paper_base()
    head(d, "报告涨了 8.4 倍，分诊只涨了 6 倍", "私有漏洞报告四年数据（2022-10 至 2026-08）　｜　通道先建起来，处理能力没跟上", 46)
    T(d, (1490, 62), "安全数据", F(SANS, 20), VERM_D, anchor="ra")

    # ---- 左：报告量 ----
    T(d, (110, 206), "收到的私有漏洞报告（按提交时间）", F(SANSB, 16), INK)
    bars = [("2023", 4140), ("2024", 7382), ("2025", 10147), ("2026 1-8", 85520)]
    maxv, maxw = 85520, 400
    y = 252
    for label, v in bars:
        w = max(6, maxw * v / maxv)
        T(d, (110, y + 2), label, F(SANS, 14), (74, 82, 90))
        d.rectangle([230, y, 230 + w, y + 22], fill=VERM if v > 50000 else (168, 160, 146))
        T(d, (230 + w + 12, y + 4), "{:,}".format(v), num_font("{:,}".format(v), 15), INK)
        y += 42
    T(d, (110, y + 6), "2026 年前八个月是 2025 全年的 8.4 倍。", F(SANS, 14), (110, 118, 126))

    # ---- 左：启用率卡片 ----
    T(d, (110, 470), "启用率随仓库体量上升", F(SANSB, 16), INK)
    pairs = [("0–9 星", "0.8%"), ("10–99", "8.6%"), ("100–999", "13.0%"),
             ("1k–9.9k", "21.2%"), ("10k+", "36.8%")]
    x = 110
    for label, v in pairs:
        d.rectangle([x, 504, x + 118, 582], fill=SOFT, outline=RULE, width=1)
        T(d, (x + 59, 514), label, F(SANS, 13), (110, 118, 126), anchor="ma")
        T(d, (x + 59, 542), v, num_font(v, 23), VERM_D if v == "36.8%" else NAVY, anchor="ma")
        x += 130

    # ---- 右：三个比率 ----
    T(d, (790, 206), "分诊端的三条曲线", F(SANSB, 16), INK)
    stats = [
        ("59.9%", "分诊覆盖率", "2024–25 年均值 73.4%", VERM_D),
        ("37.6%", "积压占比", "40,440 份待分诊，2025 年末为 28.5%", OCHRE),
        ("5,959", "超 180 天的报告", "2025 年末为 3,832 份", NAVY),
    ]
    y = 240
    for num, label, note, col in stats:
        T(d, (790, y), num, num_font(num, 32), col)
        T(d, (930, y + 6), label, F(SANSB, 16), INK)
        T(d, (790, y + 46), note, F(SANS, 13), (110, 118, 126))
        y += 84

    T(d, (790, 502), "全部合格公开仓库的启用率只有 0.9%——分母里", F(SANS, 13), (110, 118, 126))
    T(d, (790, 524), "躺着两亿个长尾仓库，万星以上的则开了三分之一。", F(SANS, 13), (110, 118, 126))

    # ---- 结语 ----
    band(d, 626, 762, "通道建起来，不等于漏洞会被发现。",
         ["2026 年 1 月启用 PVR 的仓库里，只有 0.55% 在 180 天内收到过报告；收到的报告里，前 1% 的报告者贡献了 29.8%。",
          "另一个数字更值得注意：PVR 来源的公告有 78.1% 带 CVSS 评估，比其他来源高 15.1 个百分点。"])

    foot(d, "来源   github.blog 安全博客（2026-11-30）　｜　统计区间 2022-10 至 2026-08，不含报告正文与报告者身份")
    p = os.path.join(OUT, "fig_pvr.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 5 / 供应链
def fig_chain():
    img, d = paper_base()
    head(d, "四个包、两对包、一条 .pth", "本周两起供应链事件（12-02 / 12-03）　｜　都不靠漏洞，靠「装的时候会跑」", 46)
    T(d, (1490, 62), "供应链", F(SANS, 20), VERM_D, anchor="ra")

    cx = [(110, 320, "包"), (440, 700, "手法"), (1150, 340, "拿走什么")]
    for x, w, name in cx:
        T(d, (x, 214), name, F(SANSB, 14), (74, 82, 90))
    d.line([(110, 240), (1490, 240)], fill=INK, width=2)

    rows = [
        ("gate-local-mcp 1.19.1 / 1.19.2", VERM_D,
         "冒充 Gate.io SDK，返回伪造的空响应，import 与每次调用都回连 pingback.zsdsh.xyz",
         "交易与账务被污染"),
        ("nocuhel 1.0.0", VERM_D,
         "嵌套包的 prepare 脚本执行 prep.js", "install 期任意命令执行"),
        ("oceanx-diagnostics-tool 0.0.1 / 0.0.2", VERM_D,
         "obfuscated tester.sh 窃 K8s service account token，跳过 TLS 校验登录", "攻击者的 OpenShift 集群"),
        ("provenix-suspect 1.0.2", VERM_D,
         "只在 CI 与生产触发，把凭据打包外发", "npm / GitHub / AWS 凭据与 ~/.npmrc"),
        ("mailreader 2.7.1 / 2.7.2 ＋ confext 0.7.2", NAVY,
         "载荷 XOR 加密，密钥取自 requests 子模块名的哈希",
         "只在已 import requests 的进程里解密"),
        ("colook 1.1.3 ＋ basic-crypt 1.5.2–1.5.4", NAVY,
         "同源原生扩展，11-30 补上 macOS arm64 构建", "macOS 开发者机；12-02 仍在架"),
    ]
    y = 252
    for i, (pkg, col, how, take) in enumerate(rows):
        if i == 4:
            d.line([(110, y - 6), (1490, y - 6)], fill=(196, 190, 178), width=1)
            y += 6
        T(d, (110, y + 2), pkg, F(SANSB if i == 0 else SANS, 13), col)
        T(d, (440, y + 2), how, F(SANS, 13), (58, 66, 74))
        T(d, (1150, y + 2), take, F(SANS, 13), (110, 118, 126))
        d.line([(110, y + 34), (1490, y + 34)], fill=RULE, width=1)
        y += 40

    # ---- 处置顺序 ----
    T(d, (110, 520), "处置顺序不能颠倒", F(SANSB, 16), INK)
    steps = [
        ("停", "查 lockfile、node_modules、site-packages、CI 缓存与镜像层，命中即移除"),
        ("验", "确认 py_abi2-log.pth、py_log2/ 与伪造的 _distutils_hack 不在机器上"),
        ("换", "轮换 npm token、GitHub token、AWS 密钥与 K8s service account token"),
    ]
    x = 110
    for i, (tag, desc) in enumerate(steps):
        d.rectangle([x, 552, x + 400, 648], fill=SOFT, outline=RULE, width=1)
        T(d, (x + 18, 564), tag, F(HEI, 30), VERM)
        para(d, (x + 66, 566), desc, F(SANS, 13), (74, 82, 90), 316, 21)
        if i < 2:
            d.line([(x + 412, 600), (x + 444, 600)], fill=(176, 168, 154), width=2)
            d.polygon([(x + 452, 600), (x + 440, 594), (x + 440, 606)], fill=(176, 168, 154))
        x += 460

    # ---- 结语 ----
    band(d, 668, 762, "两起事件的共性：攻击面是生命周期脚本，不是代码缺陷。",
         ["四个 npm 包都没有补丁版本，唯一处置是移除并轮换凭据；但删包在前、查 .pth 在后，等于只擦了门把手。"])

    foot(d, "来源   GitHub Advisory Database（2026-12-03）　｜　Island 研究（2026-12-02）　｜　均无已修复版本")
    p = os.path.join(OUT, "fig_chain.png")
    img.save(p, optimize=True)
    return p


if __name__ == "__main__":
    for fn in (cover, fig_hash, fig_review, fig_vote, fig_pvr, fig_chain):
        print("saved", fn())

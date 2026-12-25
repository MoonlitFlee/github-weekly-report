# -*- coding: utf-8 -*-
"""GitHub 周报 VOL.04 配图：封面 + 6 张信息图（1600x900）
硬规则：含中文的字符串只能用 simhei / msyh / msyhbd；Consolas 仅用于纯 ASCII。"""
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
PAPER = (247, 244, 238)
WHITE = (255, 255, 255)
VERM = (192, 66, 28)
VERM_D = (138, 40, 16)
NAVY = (28, 58, 78)
GREY = (122, 131, 139)
RULE = (216, 209, 196)
DARK = (31, 38, 45)
SOFT = (252, 250, 246)
TEAL = (34, 92, 88)

W, H = 1600, 900


def has_cjk(s):
    return any("\u4e00" <= ch <= "\u9fff" for ch in s)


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
    lines, cur = [], ""
    for ch in text:
        if tw(d, cur + ch, font) <= maxw:
            cur += ch
        else:
            lines.append(cur)
            cur = ch
    if cur:
        lines.append(cur)
    return lines


def para(d, xy, text, font, fill, maxw, lh=None):
    lh = lh or int(font.size * 1.55)
    for i, ln in enumerate(wrap_cn(d, text, font, maxw)):
        T(d, (xy[0], xy[1] + i * lh), ln, font, fill)
    return xy[1] + len(wrap_cn(d, text, font, maxw)) * lh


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
    T(d, (112, 140), sub, F(SANS, 22), GREY)
    d.line([(110, 188), (1490, 188)], fill=INK, width=2)


def foot(d, src, right="VOL.04　2026-11-13"):
    d.line([(110, 800), (1490, 800)], fill=RULE, width=1)
    T(d, (110, 818), src, F(SANS, 17), GREY)
    T(d, (1490, 818), right, F(SANS, 17), (150, 158, 166), anchor="ra")


# ==================================================== 封面
def cover():
    img, d = dark_base()

    # 右侧：账本卡
    bx0, bx1 = 856, 1490
    T(d, (bx0, 150), "本周被重算的三笔账", F(SANSB, 20), (150, 160, 169))

    rows = [
        ("密钥检测成本", "-98%", "换掉 LLM 管线，速度还快 86%", "对 LLM 管线", (196, 88, 48)),
        ("星标历史请求", "-99%", "2,511 次 → 24 次，数据库同步减负", "25.1 万星仓库", (172, 74, 40)),
        ("告警接受率", "+11.5%", "误报退场，同一个模型更小更准", "owner 加权", (74, 122, 118)),
    ]
    y = 196
    for name, val, note, tag, col in rows:
        d.rectangle([bx0, y, bx1, y + 132], fill=(38, 45, 54))
        d.rectangle([bx0, y, bx0 + 3, y + 132], fill=col)
        T(d, (bx0 + 24, y + 16), name, F(SANS, 19), (168, 177, 185))
        T(d, (bx0 + 24, y + 42), val, num_font(val, 44), WHITE)
        T(d, (bx1 - 24, y + 24), tag, F(SANS, 14), (120, 130, 140), anchor="ra")
        d.line([(bx0 + 24, y + 98), (bx1 - 24, y + 98)], fill=(58, 66, 76), width=1)
        T(d, (bx0 + 24, y + 106), note, F(SANS, 16), (146, 156, 165))
        y += 146

    d.line([(bx0, 642), (bx1, 642)], fill=(52, 60, 70), width=1)
    T(d, (bx0, 660), "同期还修了 6 个 Git CVE　｜　其中 1 个可让 clone 执行代码", F(SANS, 18), (150, 160, 169))
    T(d, (bx0, 694), "起于 2005 年的地基，正承受每小时上万次自动克隆。", F(SANS, 18), (120, 130, 140))

    # 左侧
    T(d, (110, 126), " ".join("GITHUB OPEN SOURCE WEEKLY"), F(MONO, 20), (118, 129, 139))
    T(d, (110, 160), "2026.11.07 — 11.13", F(MONO, 22), (148, 158, 166))
    T(d, (110, 196), "VOL. 04", F(MONO, 22), (148, 158, 166))

    d.rectangle([106, 252, 113, 470], fill=VERM)

    T(d, (140, 236), "先算账", F(HEI, 116), WHITE)
    T(d, (140, 372), "再动手", F(HEI, 116), WHITE)

    T(d, (142, 522), "十条动态，同一种克制", F(SANS, 34), (198, 206, 213))
    T(d, (142, 574), "成本、噪声、权限——这一周开源界在做减法。", F(SANS, 21), (140, 150, 160))

    kw = [
        ("250 / 203", " 特性与用例", "浏览器四家联署给 agent 补课"),
        ("13,000", " 个应用", "Meta 设计系统开源，带 agent 评测"),
        ("30", " 周", "单请求拿全星标曲线"),
        ("$5", " / 次", "安全扫描的成本闸门"),
    ]
    y = 636
    for a, b, c in kw:
        d.rectangle([142, y + 10, 150, y + 31], fill=VERM)
        parts = [(a, num_font(a, 22), WHITE)]
        if b:
            parts.append((b, F(SANS, 20), (150, 160, 169)))
        parts.append(("　", F(SANS, 20), (90, 100, 110)))
        parts.append((c, F(SANS, 20), (146, 156, 165)))
        rich(d, (166, y), parts)
        y += 42

    d.line([(110, 832), (1490, 832)], fill=(40, 48, 56), width=1)
    T(d, (110, 850), "数据源　github.blog 工程博客与 Changelog · Trending 周榜 · 项目仓库", F(SANS, 18), (106, 116, 125))
    T(d, (1490, 850), "2026-11-13", F(MONO, 18), (106, 116, 125), anchor="ra")

    p = os.path.join(OUT, "cover.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 1 / Git CVE
def fig_git():
    img, d = paper_base()
    head(d, "一次递归克隆，就能执行攻击者的代码", "Git 2.56.1　｜　六个 CVE　｜　回补至 2.50.2　｜　GitHub 全站已部署")

    T(d, (1490, 62), "11-13 发布", F(SANS, 20), VERM_D, anchor="ra")

    cards = [
        ("CVE-2026-111760", "递归克隆", "索引路径整数截断：超长路径先以一名通过校验、再以短名写入；借此把子模块元数据换成指向恶意配置目录的符号链接", VERM),
        ("CVE-2026-113408", "协议 v2 引用", "服务端可广告指向 unborn branch 的 symref，Git 未校验目标；带路径穿越的名字可写到引用目录之外", NAVY),
        ("CVE-2026-114467", "签名剥离", "假设最多两个 GPG 签名，超过即写越固定栈数组；合并带多签名的 tag 触发内存破坏", NAVY),
        ("CVE-2026-114469", "二进制补丁", "只查声明大小（约 1 GiB），不查解压后大小；构造补丁绕过检查造成越界读", NAVY),
        ("CVE-2026-105437", "大型合并", "合并结果内存需求计算溢出，分配过小缓冲区后越界写，破坏堆内存", NAVY),
        ("CVE-2026-114466", "fast-import", "三个特性缺同级限制，可读任意文件、创建或追加文件；现须调用方显式开启", NAVY),
    ]
    x0, y0 = 110, 206
    cw, ch, gap = 676, 144, 18
    for i, (cid, area, desc, col) in enumerate(cards):
        col_i, row_i = i % 2, i // 2
        x = x0 + col_i * (cw + gap)
        y = y0 + row_i * (ch + 18)
        d.rectangle([x, y, x + cw, y + ch], fill=SOFT, outline=RULE, width=1)
        d.rectangle([x, y, x + 4, y + ch], fill=col)
        T(d, (x + 20, y + 12), cid, F(MONOB, 15), col)
        T(d, (x + 20, y + 36), area, F(SANSB, 21), INK)
        para(d, (x + 20, y + 70), desc, F(SANS, 15), (78, 86, 94), cw - 44, 23)

    # 版本矩阵
    my = 700
    d.line([(110, my), (1490, my)], fill=INK, width=2)
    rich(d, (110, my + 16), [("升级路径　", F(SANSB, 17), INK),
                             ("Git 2.56.1 或对应维护分支补丁", mono_or_sans("Git 2.56.1 或对应维护分支补丁", 16, True, SANSB), VERM_D),
                             ("     GHES 3.19.15 / 3.20.11 / 3.21.9 / 3.22.4", F(MONOB, 16), NAVY)])
    T(d, (110, my + 50), "桌面端、Copilot app、Codespaces 与 Actions 将随包更新；不能立即升级时，只从可信服务器克隆，且不要递归克隆不可信仓库。",
      F(SANS, 16), (86, 94, 102))

    foot(d, "来源　github.blog/open-source/git　Git security vulnerabilities announced（2026-11-13）")
    p = os.path.join(OUT, "fig_git.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 2 / 密钥检测
def fig_secret():
    img, d = paper_base()
    head(d, "把 LLM 从密钥检测里拿掉", "两级管线：正则负责找候选，ModernBERT 负责判真假　｜　11-09 起覆盖 Actions 日志")

    stats = [("-86%", "检测执行时间", VERM), ("-98%", "对 LLM 管线成本", VERM),
             ("+13%", "精确率", TEAL), ("+19%", "召回率", TEAL), ("+11.5%", "告警接受率", TEAL)]
    x = 110
    for num, cap, col in stats:
        T(d, (x, 208), num, num_font(num, 52), col)
        T(d, (x, 280), cap, F(SANS, 18), (86, 94, 102))
        x += 280

    # 管线
    py = 336
    boxes = [
        (110, 250, "① 正则筛选", ["高召回为唯一目标", "快速、确定性"], (237, 233, 225), INK),
        (410, 300, "② ModernBERT", ["候选值 + 文件路径", "变量名 + 邻近代码"], (240, 222, 212), VERM_D),
    ]
    for bx, bw, title, lines, bg, fg in boxes:
        d.rectangle([bx, py, bx + bw, py + 118], fill=bg, outline=(206, 199, 186), width=1)
        T(d, (bx + 18, py + 14), title, F(SANSB, 21), fg)
        for i, ln in enumerate(lines):
            T(d, (bx + 18, py + 52 + i * 26), ln, F(SANS, 16), (86, 94, 102))
    for ax in (360, 710):
        d.line([(ax, py + 59), (ax + 40, py + 59)], fill=(176, 168, 154), width=2)
        d.polygon([(ax + 48, py + 59), (ax + 36, py + 53), (ax + 36, py + 65)], fill=(176, 168, 154))

    outs = [
        (770, "高置信 → 告警", "进入开发者视野", (246, 232, 224), VERM_D),
        (1075, "难负例 → 抑制", "占位符 / 测试夹具 / 校验和", (231, 235, 239), NAVY),
    ]
    for bx, title, sub, bg, fg in outs:
        d.rectangle([bx, py, bx + 285, py + 118], fill=bg, outline=(206, 199, 186), width=1)
        T(d, (bx + 18, py + 20), title, F(SANSB, 20), fg)
        for i, ln in enumerate(wrap_cn(d, sub, F(SANS, 15), 249)):
            T(d, (bx + 18, py + 54 + i * 23), ln, F(SANS, 15), (86, 94, 102))

    T(d, (770, py + 130), "阈值由离线评估选定，再在类生产流量上验证后才放量", F(SANS, 15), GREY)

    # 难例对照
    ny = 500
    d.rectangle([110, ny, 1490, ny + 206], fill=DARK)
    T(d, (134, ny + 14), "难点不在认出密钥，而在抑制“长得像密钥”的东西", F(SANSB, 23), WHITE)
    left = [("生产库 URL 旁边写着的口令", "高风险"), ("部署配置里的连接串", "高风险"),
            ("赋给环境变量的高熵值", "高风险")]
    right = [("测试夹具里的同形字符串", "安全"), ("文档中的 example / dummy", "安全"),
             ("构建 ID、校验和、资源哈希", "安全")]
    T(d, (134, ny + 54), "看起来就是密钥", F(SANS, 15), (196, 130, 104))
    T(d, (846, ny + 54), "但用不了", F(SANS, 15), (128, 176, 172))
    for i in range(3):
        T(d, (134, ny + 82 + i * 32), "· " + left[i][0], F(SANS, 17), (232, 232, 232))
        T(d, (846, ny + 82 + i * 32), "· " + right[i][0], F(SANS, 17), (198, 214, 212))
    d.line([(810, ny + 52), (810, ny + 156)], fill=(58, 66, 76), width=1)
    T(d, (134, ny + 180), "分类器读的是上下文：example / dummy / replace-me 附近风险低，部署文件里的环境变量风险高。",
      F(SANS, 15), (150, 160, 169))

    # 结论
    cy = 736
    rich(d, (110, cy), [("模型不替代确定性扫描。", F(SANSB, 21), INK),
                        ("　正则继续找候选，模型只判真假；正则仍是这件事的正确工具。", F(SANS, 18), (86, 94, 102))])
    T(d, (110, cy + 34), "反过来说：凡是用大模型做“分类”而不是“生成”的场景，都值得重新算一次账。", F(SANS, 18), (110, 92, 82))

    foot(d, "来源　github.blog/ai-and-ml　GitHub’s model for secret detection（2026-11）· Changelog 2026-11-09")
    p = os.path.join(OUT, "fig_secret.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 3 / 星标 API
def fig_star():
    img, d = paper_base()
    head(d, "少返回数据，并不等于少做工作", "仓库星标历史新端点　｜　单请求最多 30 周的每日计数　｜　不含任何身份")

    # 左：请求量对比
    T(d, (110, 210), "拼一条曲线要付多少请求", F(SANSB, 23), INK)
    bars = [("旧接口 /stargazers", 2511, "每页 100 人，25.1 万星的仓库", VERM),
            ("新端点 /star-history", 24, "一次请求 30 周", TEAL)]
    bx, maxw = 110, 520
    y = 262
    for name, val, note, col in bars:
        T(d, (bx, y), name, mono_or_sans(name, 17, True), (70, 78, 86))
        T(d, (bx, y + 26), note, F(SANS, 15), GREY)
        bw = max(6, int(maxw * (val / 2511.0) ** 0.5))
        d.rectangle([bx, y + 54, bx + maxw, y + 84], fill=(236, 232, 224))
        d.rectangle([bx, y + 54, bx + bw, y + 84], fill=col)
        T(d, (bx + bw + 14, y + 58), str(val), num_font(str(val), 22), col)
        y += 128

    T(d, (110, 500), "旧分页实现有个 bug：每次请求都要数一遍全部星标来算总页数，", F(SANS, 17), (78, 86, 94))
    T(d, (110, 528), "尽管调用方只拿走一页。限制访问前一周，近 37,000 次这样的查询", F(SANS, 17), (78, 86, 94))
    T(d, (110, 556), "慢到被记录，平均近 3 秒，数据库保护杀掉 1,000 多次。", F(SANS, 17), (78, 86, 94))

    d.rectangle([110, 590, 630, 678], fill=(246, 232, 224))
    T(d, (128, 602), "去身份还不够", F(SANSB, 19), VERM_D)
    T(d, (128, 634), "天真聚合仍要全表分组排序：24 次请求各自重扫", F(SANS, 16), (118, 60, 42))
    T(d, (128, 656), "全部星标，合计约 600 万行。", F(SANS, 16), (118, 60, 42))

    # 右：查询改写
    T(d, (700, 210), "把“缩减行数”挪到“聚合之前”", F(SANSB, 23), INK)
    steps = [
        ("旧写法", ["取全部星标", "按天/周分桶", "排序全部桶", "OFFSET / LIMIT", "返回几行"], VERM),
        ("新写法", ["按日历周定位区间", "先过滤到目标周", "再分组计数", "最多 30 周", "返回趋势"], TEAL),
    ]
    for i, (title, lines, col) in enumerate(steps):
        x = 700 + i * 400
        T(d, (x, 254), title, F(SANSB, 19), col)
        y = 288
        for j, ln in enumerate(lines):
            d.rectangle([x, y, x + 356, y + 50], fill=SOFT if i == 0 else (238, 243, 241), outline=RULE, width=1)
            T(d, (x + 16, y + 14), ln, F(SANS, 17), (60, 68, 76))
            if j < 4:
                d.line([(x + 178, y + 50), (x + 178, y + 60)], fill=(176, 168, 154), width=2)
            y += 60

    T(d, (700, 600), "改写后：stargazer 请求量 −60%，count 查询总耗时 −80%", F(SANSB, 19), INK)
    T(d, (700, 634), "隐私只是起点。真正的问题是旧接口把“身份”写进了契约——", F(SANS, 17), (78, 86, 94))
    T(d, (700, 662), "工具要的从来只是曲线，不是用户名。", F(SANS, 17), (78, 86, 94))

    # 底部：三个数字
    ky = 700
    d.line([(110, ky), (1490, ky)], fill=INK, width=2)
    kpis = [("37,000", "次慢查询（限制前一周）"), ("约 600 万", "行被重复处理"), ("2,511 → 24", "请求数（25.1 万星仓库）")]
    x = 110
    for a, b in kpis:
        T(d, (x, ky + 20), a, num_font(a, 34), NAVY)
        T(d, (x, ky + 62), b, F(SANS, 16), GREY)
        x += 460

    foot(d, "来源　github.blog/engineering　From 2,500 requests to 24（2026-11）")
    p = os.path.join(OUT, "fig_star.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 4 / 模型分工
def fig_split():
    img, d = paper_base()
    head(d, "让贵模型只做判断，让便宜模型去做工", "shadcn/improve　｜　一个只写计划的 skill　｜　计划就是产品")

    # 两条泳道
    T(d, (110, 208), "贵模型：判断在哪里发生", F(SANSB, 19), VERM_D)
    T(d, (110, 236), "它从不改代码。唯一的写入是 plans/。", F(SANS, 15), GREY)

    stages = [("Recon", "摸栈、约定、真实可跑的\nbuild/test/lint 命令"),
              ("Audit", "九类并行子 agent\n每条带 file:line 与置信度"),
              ("Vet", "advisor 自己重读每个引用位置\n丢误报、留拒收理由"),
              ("Plan", "一条发现一个文件\n索引 + 优先级 + 依赖图")]
    x = 110
    for i, (name, desc) in enumerate(stages):
        d.rectangle([x, 272, x + 300, 396], fill=SOFT, outline=RULE, width=1)
        T(d, (x + 18, 286), "%d  %s" % (i + 1, name), F(MONOB, 18), VERM_D)
        yy = 318
        for ln in desc.split("\n"):
            T(d, (x + 18, yy), ln, F(SANS, 15), (78, 86, 94))
            yy += 24
        if i < 3:
            d.line([(x + 306, 334), (x + 326, 334)], fill=(176, 168, 154), width=2)
            d.polygon([(x + 334, 334), (x + 322, 328), (x + 322, 340)], fill=(176, 168, 154))
        x += 344

    # 交付物
    T(d, (110, 424), "交付物：为“最弱的可能执行者”写的规格", F(SANSB, 18), INK)
    specs = [("自包含", "精确路径、当前代码摘录、约定加范例文件"),
             ("验证门", "每步以命令与预期输出收尾，done 可机器判"),
             ("硬边界", "越界清单 + STOP 条件，而非让弱模型即兴"),
             ("漂移校验", "计划盖上撰写时的 git commit")]
    x = 110
    for idx, (name, desc) in enumerate(specs):
        x = 110 + idx * 344
        d.rectangle([x, 456, x + 300, 542], fill=(237, 233, 225))
        T(d, (x + 16, 468), name, F(SANSB, 18), INK)
        para(d, (x + 16, 496), desc, F(SANS, 15), (78, 86, 94), 268, 23)

    # 便宜模型泳道
    d.rectangle([110, 570, 1490, 636], fill=DARK)
    T(d, (134, 584), "便宜模型：只做执行", F(SANSB, 19), (250, 200, 176))
    T(d, (134, 612), "在隔离 worktree 里改，只改计划允许的范围；不判断自己是否成功。", F(SANS, 16), (166, 176, 185))
    T(d, (1466, 596), "execute", F(MONOB, 20), WHITE, anchor="ra")

    # 三道闸
    T(d, (110, 660), "advisor 随后像 tech lead 一样收尾", F(SANSB, 18), INK)
    gates = [("复跑每条 done 标准", "机器可判，不靠模型自述"),
             ("检查是否越界", "对着计划的 out-of-scope 清单"),
             ("对着意图读 diff", "通过 / 退回（最多两轮）/ 阻断修计划")]
    x = 110
    for name, desc in gates:
        d.rectangle([x, 686, x + 440, 750], fill=SOFT, outline=RULE, width=1)
        T(d, (x + 16, 696), name, F(SANSB, 17), NAVY)
        T(d, (x + 16, 724), desc, F(SANS, 15), (86, 94, 102))
        x += 460

    rich(d, (110, 764), [("硬规则　", F(SANSB, 16), VERM_D),
                         ("不改源码　·　不跑会改动工作树的命令　·　不复现密钥值（只给位置与类型）　·　被要求直接实现时拒绝并指向计划", F(SANS, 16), (78, 86, 94))])

    foot(d, "来源　github.com/shadcn/improve　MIT　｜　单日新增约 333 星（11-11 日榜）")
    p = os.path.join(OUT, "fig_split.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 5 / 词表供给
def fig_supply():
    img, d = paper_base()
    head(d, "agent 的产出，取决于它拿到的词表", "现代 Web 指南　｜　Meta 设计系统　｜　两条都在解决“模型默认用旧办法”")

    # 左：modern web guidance
    lx, lw = 110, 660
    d.rectangle([lx, 208, lx + lw, 216], fill=VERM)
    T(d, (lx, 228), "① 浏览器四家联署的内容供给", F(SANSB, 23), INK)
    T(d, (lx, 264), "Chrome · Edge · Firefox · MDN 共同治理，Apache-2.0", F(SANS, 16), GREY)

    T(d, (lx, 302), "目标：对抗训练语料里的遗留代码倾向", F(SANSB, 17), VERM_D)
    for i, ln in enumerate(["· 对已有原生方案的任务，仍生成臃肿的 JS",
                            "· 知道 API 存在，但缺生产级模式，容易误用"]):
        T(d, (lx, 330 + i * 26), ln, F(SANS, 16), (78, 86, 94))

    # 特性堆叠条
    by = 422
    T(d, (lx, by - 30), "250 个现代特性　+　203 个真实用例", F(SANSB, 17), INK)
    segs = [("CSS & Layout", 140, VERM), ("HTML & DOM", 36, NAVY), ("JS & APIs", 74, TEAL)]
    x = lx
    for name, n, col in segs:
        w = int(560 * n / 250.0)
        d.rectangle([x, by, x + w, by + 34], fill=col)
        if w > 60:
            T(d, (x + 10, by + 8), str(n), F(MONOB, 15), WHITE)
        x += w
    x = lx
    for name, n, col in segs:
        d.rectangle([x, by + 46, x + 12, by + 56], fill=col)
        T(d, (x + 20, by + 42), name, F(SANS, 15), (86, 94, 102))
        x += 200

    T(d, (lx, by + 92), "剪枝比堆料更关键", F(SANSB, 17), INK)
    T(d, (lx, by + 120), "nightly 评估自动剔除“模型已经知道”的最低公分母内容，", F(SANS, 16), (78, 86, 94))
    T(d, (lx, by + 146), "以保持 token 效率；兼容性数据随 web-features 定期同步。", F(SANS, 16), (78, 86, 94))

    T(d, (lx, by + 190), "$ npx modern-web-guidance search \"animate a dialog\"", F(MONOB, 14), NAVY)
    T(d, (lx, by + 214), "$ npx modern-web-guidance legacy-scan .", F(MONOB, 14), NAVY)

    # 右：astryx
    rx, rw = 820, 670
    d.rectangle([rx, 208, rx + rw, 216], fill=NAVY)
    T(d, (rx, 228), "② 设计系统把 agent 纳入验收", F(SANSB, 23), INK)
    T(d, (rx, 264), "meta/astryx　·　MIT　·　React 19+ / StyleX　·　v0.7.16 Beta", F(SANS, 16), GREY)

    nums = [("8", "年内部打磨"), ("13,000", "个应用"), ("150+", "无障碍组件"), ("7", "套主题")]
    x = rx
    for a, b in nums:
        T(d, (x, 300), a, num_font(a, 38), NAVY)
        T(d, (x, 350), b, F(SANS, 15), GREY)
        x += 168

    T(d, (rx, 396), "三个可抄的取舍", F(SANSB, 17), INK)
    rows = [("结构开放", "组件可任意层级组合，swizzle 可弹出源码"),
            ("无样式锁定", "内部 StyleX 对外不可见，可配 Tailwind / CSS Modules"),
            ("主题即变量", "一组 CSS 自定义属性覆盖，不必 fork 组件")]
    y = 424
    for k, v in rows:
        d.rectangle([rx, y + 6, rx + 6, y + 26], fill=NAVY)
        T(d, (rx + 16, y), k, F(SANSB, 16), INK)
        T(d, (rx + 120, y + 2), v, F(SANS, 15), (78, 86, 94))
        y += 34

    d.rectangle([rx, 538, rx + rw, 704], fill=(237, 233, 225))
    T(d, (rx + 18, 552), "少见：自建 agent 评测", F(SANSB, 18), INK)
    for i, ln in enumerate(["internal/vibe-tests/eval 用 Playwright 给 agent 的浏览器产出打分，",
                            "含 Astryx 与 shadcn/ui 两套对照起点、15 个 v1 任务与参考解。",
                            "CLI 全局安装后“每个 agent 都认识 Astryx”，并自带 Claude Code /",
                            "Codex 插件市场与漂移检测 check:agent-plugin-skill。"]):
        T(d, (rx + 18, 584 + i * 26), ln, F(SANS, 15), (70, 78, 86))

    # 结论
    d.rectangle([110, 728, 1490, 792], fill=DARK)
    rich(d, (134, 740), [("两件事合起来的方向：", F(SANSB, 19), WHITE),
                         ("竞争指标从“组件多少 / 文档多少”，变成“agent 的一次通过率”。", F(SANS, 18), (226, 158, 128))])
    T(d, (134, 768), "内容要准、要新、要能被评估剪枝——而不是更长。", F(SANS, 16), (166, 176, 185))

    foot(d, "来源　github.com/GoogleChrome/modern-web-guidance-src　·　github.com/meta/astryx")
    p = os.path.join(OUT, "fig_supply.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 6 / 执行面契约
def fig_exec():
    img, d = paper_base()
    head(d, "执行面的三份契约：ref、批准、闭环", "agent-browser　｜　OpenBot　｜　codex-security")

    # 上：ref 循环
    T(d, (110, 208), "① agent-browser：ref 描述的是“快照那一刻”", F(SANSB, 22), INK)
    T(d, (110, 240), "Rust 原生 CLI，daemon 经 CDP 控浏览器，每个 --session 一套独立浏览器", F(SANS, 16), GREY)

    steps = [("open", "打开页面", NAVY), ("snapshot -i", "返回压缩文本 + @e1", VERM),
             ("click @e1", "对 ref 操作", NAVY), ("get url", "再读一次校验", NAVY)]
    x = 110
    for i, (cmd, desc, col) in enumerate(steps):
        d.rectangle([x, 276, x + 300, 350], fill=SOFT, outline=RULE, width=1)
        T(d, (x + 16, 288), "$ " + cmd, F(MONOB, 16), col)
        T(d, (x + 16, 318), desc, F(SANS, 15), (78, 86, 94))
        if i < 3:
            d.line([(x + 306, 313), (x + 326, 313)], fill=(176, 168, 154), width=2)
            d.polygon([(x + 334, 313), (x + 322, 307), (x + 322, 319)], fill=(176, 168, 154))
        x += 344

    d.rectangle([110, 366, 1490, 430], fill=(240, 222, 212))
    rich(d, (128, 378), [("导航或 DOM 变化后必须重新快照。", F(SANSB, 18), VERM_D),
                         ("　点击在目标隐藏 / 禁用 / 视口外 / 被同意横幅遮挡时直接失败——而不是报成功。", F(SANS, 16), (118, 60, 42))])
    T(d, (128, 406), "技能分发用薄桩：安装的 skill 只写“去跑 agent-browser skills get core”，指令因此永远与已装 CLI 一致，版本漂移被结构性消除。",
      F(SANS, 15), (118, 60, 42))

    # 下左：OpenBot
    ly, lw = 450, 676
    T(d, (110, ly), "② OpenBot：先决定，后记录", F(SANSB, 22), INK)
    T(d, (110, ly + 32), "每个 AI 同事一台自己的电脑：浏览器、文件、工具", F(SANS, 16), GREY)

    d.rectangle([110, ly + 62, 110 + lw, ly + 250], fill=SOFT, outline=RULE, width=1)
    T(d, (128, ly + 74), "事前", F(SANSB, 17), VERM_D)
    pre = ["写 / 发 / 共享一律先批；敏感场景禁用 Always allow",
           "只有经审核的读取清单可免批，且限自己账号连接的应用",
           "每次运行以 standing-role: 与 granted-tools: 开头"]
    for i, ln in enumerate(pre):
        T(d, (128, ly + 102 + i * 26), "· " + ln, F(SANS, 15), (70, 78, 86))
    d.line([(128, ly + 186), (110 + lw - 18, ly + 186)], fill=RULE, width=1)
    T(d, (128, ly + 194), "事后", F(SANSB, 17), NAVY)
    T(d, (190, ly + 196), "Activity 逐行带时间戳，写人话步骤名（54 个工具都有标签）", F(SANS, 15), (70, 78, 86))

    T(d, (110, ly + 268), "沙箱：Docker 里的 folder sandbox，卷 / 只读目录 / 离线环境，", F(SANS, 15), GREY)
    T(d, (110, ly + 292), "命令超时、内存上限、输出长度上限都有处理。", F(SANS, 15), GREY)
    T(d, (110, ly + 322), "接入面：AG-UI 1.0，13 种以上 harness，各有契约测试", F(SANSB, 15), INK)

    # 下右：codex-security
    rx = 820
    T(d, (rx, ly), "③ codex-security：闭环而不是一次性扫描", F(SANSB, 22), INK)
    T(d, (rx, ly + 32), "npm @openai/codex-security　·　命令 cs　·　CLI / SDK / Action / Docker", F(SANS, 16), GREY)

    loop = [("扫描", ["全仓 / 路径 / diff", "deep 重复并去重"]), ("验证", ["确认候选发现", "确实成立"]),
            ("补丁", ["生成", "修复补丁"]), ("复核", ["校验修复", "是否真生效"])]
    x = rx
    for i, (k, lines) in enumerate(loop):
        d.rectangle([x, ly + 62, x + 152, ly + 176], fill=(238, 243, 241), outline=RULE, width=1)
        T(d, (x + 14, ly + 74), k, F(SANSB, 18), TEAL)
        for j, ln in enumerate(lines):
            T(d, (x + 14, ly + 108 + j * 23), ln, F(SANS, 14), (70, 78, 86))
        if i < 3:
            d.line([(x + 156, ly + 119), (x + 164, ly + 119)], fill=(176, 168, 154), width=2)
        x += 168

    T(d, (rx, ly + 198), "克制之处：导入第三方发现按文件 SHA-256 校验，文件一变就中止；", F(SANS, 15), (78, 86, 94))
    T(d, (rx, ly + 222), "--source-repository-url 必须与 fetch remote 匹配；越出 checkout 的路径排除。", F(SANS, 15), (78, 86, 94))
    T(d, (rx, ly + 252), "成本有闸门：Action 示例默认每次 $5 上限　·　模型可走 Bedrock / OpenRouter", F(SANS, 15), (78, 86, 94))
    T(d, (rx, ly + 282), "两周前是“审计 skill”，两周后是带成本上限与 SARIF 的产品链。", F(SANSB, 15), VERM_D)

    foot(d, "来源　github.com/vercel-labs/agent-browser　·　github.com/CopilotKit/OpenBot　·　github.com/openai/codex-security")
    p = os.path.join(OUT, "fig_exec.png")
    img.save(p, optimize=True)
    return p


if __name__ == "__main__":
    for fn in (cover, fig_git, fig_secret, fig_star, fig_split, fig_supply, fig_exec):
        print("saved", fn())

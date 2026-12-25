# -*- coding: utf-8 -*-
"""自绘 GitHub 周报配图 v2：封面 + 4 张信息图（1600x900，无第三方水印）
字体策略：中文一律用 simhei / msyh（已验证标点与符号全覆盖），拉丁数字用 Consolas，
         不使用任何子集化字体，避免缺字变方框。"""
import os, random, math
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
os.makedirs(OUT, exist_ok=True)

FDIR = r"C:\Windows\Fonts"
HEI   = os.path.join(FDIR, "simhei.ttf")
SANS  = os.path.join(FDIR, "msyh.ttc")
SANSB = os.path.join(FDIR, "msyhbd.ttc")
MONO  = os.path.join(FDIR, "consola.ttf")
MONOB = os.path.join(FDIR, "consolab.ttf")

_c = {}
def F(path, size):
    k = (path, size)
    if k not in _c:
        _c[k] = ImageFont.truetype(path, size)
    return _c[k]

INK    = (17, 21, 26)
PAPER  = (247, 244, 238)
WHITE  = (255, 255, 255)
VERM   = (192, 66, 28)
VERM_D = (138, 40, 16)
NAVY   = (28, 58, 78)
GREY   = (122, 131, 139)
RULE   = (216, 209, 196)
DARK   = (31, 38, 45)

W, H = 1600, 900


def tw(d, txt, font):
    return d.textlength(txt, font=font)


def T(d, xy, txt, font, fill, anchor="la"):
    d.text(xy, txt, font=font, fill=fill, anchor=anchor)


def rich(d, xy, parts, anchor="la"):
    """parts = [(text, font, color), ...] 依次绘制，支持只对整组做按宽对齐"""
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
    """按实际宽度对中文断行（逐字累加）"""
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


def paper_base():
    img = Image.new("RGB", (W, H), PAPER)
    return img, ImageDraw.Draw(img)


def dark_base():
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 80):
        d.line([(x, 0), (x, H)], fill=(24, 30, 36), width=1)
    for y in range(0, H, 80):
        d.line([(0, y), (W, y)], fill=(24, 30, 36), width=1)
    return img, d


# ============================================================ 封面
def cover():
    img, d = dark_base()
    random.seed(44)

    cx, cy = 1258, 428
    for r, wd in [(330, 2), (250, 2), (170, 2)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(30, 37, 44), width=wd)

    nodes = []
    for i, r in enumerate([330, 250, 170]):
        n = [7, 6, 5][i]
        for k in range(n):
            a = 2 * math.pi * k / n + i * 0.52
            nodes.append((cx + r * math.cos(a), cy + r * math.sin(a), i))

    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            x1, y1, r1 = nodes[i]
            x2, y2, r2 = nodes[j]
            if math.hypot(x1 - x2, y1 - y2) < 300 and r1 != r2:
                d.line([(x1, y1), (x2, y2)], fill=(34, 42, 50), width=1)
    for x, y, i in nodes:
        rad = 7 if i < 2 else 6
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=(58, 68, 78))

    hl = [n for n in nodes if n[0] > cx and n[1] < cy][:4]
    for a, b in zip(hl, hl[1:]):
        d.line([(a[0], a[1]), (b[0], b[1])], fill=VERM, width=3)
    for x, y, _ in hl:
        d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=VERM)

    # 左侧排版
    T(d, (110, 128), " ".join("GITHUB OPEN SOURCE WEEKLY"), F(MONO, 21), (120, 131, 141))
    T(d, (110, 164), "2026.10.24 — 10.30        VOL.02", F(MONO, 23), (150, 160, 168))

    d.rectangle([106, 250, 113, 452], fill=VERM)

    T(d, (140, 236), "技能，", F(HEI, 108), WHITE)
    T(d, (140, 352), "开始被审计", F(HEI, 108), WHITE)

    T(d, (142, 500), "10 条值得关注的开源动态", F(SANS, 33), (200, 208, 215))

    kw = [
        ("Universe 26", "Copilot 改按 credits 计费"),
        ("PHP2Shell", "CVSS 9.2 未认证 RCE"),
        ("26.1%", "技能含漏洞的真实比例"),
        ("Graphify", "0 向量库的上下文方案"),
    ]
    y = 588
    for a, b in kw:
        d.rectangle([142, y + 13, 150, y + 34], fill=VERM)
        rich(d, (170, y), [(a, F(SANSB, 25), WHITE), ("  ｜  ", F(SANS, 25), (92, 102, 111)),
                           (b, F(SANS, 24), (150, 160, 169))])
        y += 52

    d.line([(110, 832), (1490, 832)], fill=(40, 48, 56), width=1)
    T(d, (110, 850), "数据源  GitHub Trending · Octoverse 2026 · 各项目仓库", F(SANS, 19), (108, 118, 127))
    T(d, (1490, 850), "2026-10-30", F(MONO, 19), (108, 118, 127), anchor="ra")

    p = os.path.join(OUT, "cover.png")
    img.save(p, optimize=True)
    return p


# ============================================================ Octoverse
def fig_octoverse():
    img, d = paper_base()
    d.rectangle([0, 0, W, 8], fill=VERM)

    T(d, (110, 72), "过去 12 个月，GitHub 上发生了什么", F(HEI, 50), INK)
    T(d, (112, 150), "Octoverse 2026 ｜ 统计窗口 2025-10-01 至 2026-09-30 ｜ 含公有与私有仓库",
      F(SANS, 23), GREY)
    d.line([(110, 198), (1490, 198)], fill=INK, width=2)

    rows = [
        ("提交数  Commits", 129, 343, "×2.66"),
        ("推送数  Pushes", 67, 179, "×2.67"),
        ("Actions 作业", 140, 454, "×3.24"),
        ("合并 PR", 5.38, 13, "×2.42"),
    ]
    X0, XMAX = 540, 1240
    y = 240
    for label, prev, curr, mult in rows:
        T(d, (110, y + 4), label, F(SANSB, 27), INK)
        # 2026（满刻度）
        d.rectangle([X0, y + 38, XMAX, y + 66], fill=VERM)
        rich(d, (XMAX + 14, y + 38), [(f"{curr:g}", F(MONOB, 22), VERM_D),
                                      ("亿", F(SANS, 20), VERM_D)])
        # 2025
        wp = (prev / curr) * (XMAX - X0)
        d.rectangle([X0, y + 4, X0 + wp, y + 30], fill=(206, 199, 185))
        rich(d, (X0 + wp + 14, y + 6), [(f"{prev:g}", F(MONO, 21), (120, 112, 100)),
                                        ("亿", F(SANS, 19), (120, 112, 100))])
        T(d, (1490, y + 14), mult, F(MONOB, 26), VERM, anchor="ra")
        y += 118

    T(d, (1490, 214), "各行以 2026 年值为满刻度，跨行长度不可比较", F(SANS, 18), (150, 143, 132), anchor="ra")

    # 底部两个关键数字（分列，避免碰撞）
    yb = 736
    d.line([(110, yb - 26), (1490, yb - 26)], fill=RULE, width=1)
    T(d, (110, yb), "40%", F(MONOB, 62), VERM)
    for i, ln in enumerate(["2026 年 9 月由 agent 起草或发起的 PR 占比", "同年 3 月为 17%"]):
        T(d, (110, yb + 76 + i * 30), ln, F(SANS, 21), (86, 94, 102))

    T(d, (830, yb), "8×", F(MONOB, 62), NAVY)
    for i, ln in enumerate(["带 agent 配置文件的仓库，平均提交量", "是不带配置仓库的 8 倍"]):
        T(d, (830, yb + 76 + i * 30), ln, F(SANS, 21), (86, 94, 102))

    p = os.path.join(OUT, "fig_octoverse.png")
    img.save(p, optimize=True)
    return p


# ============================================================ 技能安全
def fig_skills():
    img, d = paper_base()
    d.rectangle([0, 0, W, 8], fill=VERM)

    T(d, (110, 72), "装之前，先看一眼这三个数字", F(HEI, 50), INK)
    T(d, (112, 150), "NVIDIA SkillSpector 引用的 42,447 个 agent 技能扫描结果，其中 31,132 个完成分析",
      F(SANS, 23), GREY)
    d.line([(110, 198), (1490, 198)], fill=INK, width=2)

    cards = [
        ("26.1%", "含至少一个安全漏洞", "每 4 个技能就有 1 个", VERM),
        ("5.2%", "表现出可能的恶意意图", "每 20 个就有 1 个", (34, 40, 46)),
        ("2.12×", "含可执行脚本时\n出现漏洞的概率倍数", "脚本是主要风险来源", NAVY),
    ]
    x, cw = 110, 452
    for num, cap, note, col in cards:
        d.line([(x, 262), (x + cw - 46, 262)], fill=col, width=3)
        T(d, (x, 288), num, F(MONOB, 124), col)
        cy = 492
        for line in cap.split("\n"):
            T(d, (x, cy), line, F(SANSB, 26), (44, 50, 56))
            cy += 38
        T(d, (x, cy + 14), note, F(SANS, 22), GREY)
        x += cw + 18

    # 比例条
    by = 668
    T(d, (110, by - 44), "换算成 1000 个技能：问题技能的分布", F(SANS, 23), (70, 78, 86))
    BW = 1180
    d.rectangle([110, by, 110 + BW, by + 34], fill=(228, 222, 210))
    d.rectangle([110, by, 110 + BW * 0.261, by + 34], fill=(228, 162, 132))
    d.rectangle([110, by, 110 + BW * 0.052, by + 34], fill=VERM)
    rich(d, (110 + BW * 0.261 + 14, by + 3),
         [("261", F(MONOB, 22), VERM_D), (" 个含漏洞", F(SANS, 21), VERM_D)])
    T(d, (110, by + 44), "深红区为 52 个疑似恶意", F(SANS, 21), GREY)
    T(d, (110 + BW, by + 44), "来源  Liu et al., 2026《Agent Skills in the Wild》",
      F(SANS, 20), GREY, anchor="ra")

    d.line([(110, 790), (1490, 790)], fill=RULE, width=1)
    T(d, (110, 810), "三个数字合起来只有一句：技能已经是一条需要准入审查的软件供应链。",
      F(SANSB, 24), NAVY)

    p = os.path.join(OUT, "fig_skills.png")
    img.save(p, optimize=True)
    return p


# ============================================================ PHP 时间线
def fig_php():
    img, d = paper_base()
    d.rectangle([0, 0, W, 8], fill=VERM)

    T(d, (110, 66), "72 小时：一次补丁前泄露的应急", F(HEI, 50), INK)
    T(d, (112, 144), "PHP2Shell ｜ CVE-2026-109618 / CVE-2026-109619 ｜ CVSS v4.0 9.2 ｜ 未认证远程代码执行",
      F(SANS, 23), GREY)

    d.rectangle([110, 206, 1490, 292], fill=DARK)
    rich(d, (134, 224), [
        ("漏洞位于 PHP 解释器内核，在应用代码执行之前即被触发 ", F(SANSB, 26), WHITE),
        ("— WAF 与业务层防护均无效", F(SANS, 26), (226, 158, 128)),
    ])

    ty = 424
    d.line([(160, ty), (1440, ty)], fill=(206, 199, 185), width=3)
    ev = [
        (200,  "10-17", "已观测到\n利用尝试", "Amazon TI 在补丁发布前\n记录到攻击行为", GREY),
        (560,  "10-20", "细节提前泄露", "技术细节在官方补丁前流出\n响应窗口被压缩", VERM),
        (920,  "10-21", "四分支同时发版", "8.5.12 / 8.4.27\n8.3.36 / 8.2.35", VERM),
        (1330, "此后", "PoC 扩散中", "公开利用多依赖特定配置\n但门槛在快速下降", DARK),
    ]
    for x, date, title, desc, col in ev:
        d.ellipse([x - 21, ty - 21, x + 21, ty + 21], outline=col, width=2)
        d.ellipse([x - 12, ty - 12, x + 12, ty + 12], fill=col)
        T(d, (x, ty - 86), date, F(MONOB, 32) if date.isascii() else F(SANSB, 30), col, anchor="ma")
        yy = ty + 44
        for line in title.split("\n"):
            T(d, (x, yy), line, F(SANSB, 27), INK, anchor="ma")
            yy += 40
        yy += 8
        for line in desc.split("\n"):
            T(d, (x, yy), line, F(SANS, 20), GREY, anchor="ma")
            yy += 30

    yb = 690
    d.line([(110, yb), (1490, yb)], fill=RULE, width=1)
    items = [
        ("攻击面", "默认开启的 session.upload_progress，构造 multipart 请求即可触发"),
        ("最高危", "Apache mod_php，公开利用可在应用代码执行前拿到权限"),
        ("注意", "PHP 8.1 及更早版本已无官方补丁，仅提供最小源码回补"),
    ]
    y = yb + 24
    for k, v in items:
        d.rectangle([110, y + 11, 116, y + 33], fill=VERM)
        T(d, (136, y), k, F(SANSB, 24), INK)
        T(d, (252, y + 2), v, F(SANS, 23), (70, 78, 86))
        y += 44

    p = os.path.join(OUT, "fig_php.png")
    img.save(p, optimize=True)
    return p


# ============================================================ RAG vs 图
def fig_context():
    img, d = paper_base()
    d.rectangle([0, 0, W, 8], fill=VERM)

    T(d, (110, 66), "两种上下文：找相似的，还是找相连的", F(HEI, 50), INK)
    T(d, (112, 144), "Graphify 的做法是把代码库建成可遍历的图，而不是一堆语义相近的文本块",
      F(SANS, 23), GREY)

    py, ph, pw = 194, 468, 660
    for px, title, cap in [(110, "向量检索  RAG", "回答：哪些片段与问题语义相近"),
                           (830, "图遍历  Graph", "回答：这两处代码在结构上怎么连")]:
        d.rectangle([px, py, px + pw, py + ph], fill=(252, 250, 246), outline=RULE, width=1)
        T(d, (px + 26, py + 18), title, F(SANSB, 25), INK)
        T(d, (px + pw - 26, py + 24), cap, F(SANS, 17), GREY, anchor="ra")

    # 左：散点 + 相似度
    random.seed(7)
    pts = [(110 + 55 + random.random() * 570, py + 105 + random.random() * 300) for _ in range(44)]
    qx, qy = 110 + 300, py + 258
    for x, y in pts:
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(190, 184, 172))
    for r in (66, 114, 162):
        d.ellipse([qx - r, qy - r, qx + r, qy + r], outline=(216, 192, 182), width=2)
    for x, y in sorted(pts, key=lambda p: math.hypot(p[0] - qx, p[1] - qy))[:6]:
        d.line([(qx, qy), (x, y)], fill=(228, 162, 132), width=2)
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=(228, 162, 132))
    d.ellipse([qx - 12, qy - 12, qx + 12, qy + 12], fill=INK)
    T(d, (qx, qy + 24), "query", F(MONO, 17), INK, anchor="ma")

    # 右：图结构
    rx = 830
    nodes = {"A": (rx + 150, py + 150), "B": (rx + 330, py + 108), "C": (rx + 500, py + 182),
             "D": (rx + 212, py + 300), "E": (rx + 400, py + 318), "F": (rx + 548, py + 388),
             "G": (rx + 118, py + 258), "H": (rx + 300, py + 228)}
    edges = [("A", "B", "ext"), ("B", "C", "ext"), ("A", "D", "ext"), ("D", "E", "ext"),
             ("E", "F", "ext"), ("B", "H", "inf"), ("H", "E", "inf"), ("G", "D", "inf"),
             ("A", "G", "inf"), ("C", "F", "inf")]
    path = {"A", "B", "H", "E"}
    for a, b, kind in edges:
        x1, y1 = nodes[a]
        x2, y2 = nodes[b]
        on = a in path and b in path
        col = VERM if on else (172, 180, 188)
        wd = 5 if on else 2
        if kind == "inf" and not on:
            for i in range(0, 12, 2):
                t1, t2 = i / 12, (i + 1) / 12
                d.line([(x1 + (x2 - x1) * t1, y1 + (y2 - y1) * t1),
                        (x1 + (x2 - x1) * t2, y1 + (y2 - y1) * t2)], fill=col, width=wd)
        else:
            d.line([(x1, y1), (x2, y2)], fill=col, width=wd)
    for k, (x, y) in nodes.items():
        on = k in path
        r = 19 if on else 14
        d.ellipse([x - r, y - r, x + r, y + r], fill=VERM if on else (250, 248, 244),
                  outline=VERM if on else (152, 160, 168), width=2)

    ly = py + ph - 62
    d.line([(rx + 36, ly), (rx + 84, ly)], fill=(172, 180, 188), width=2)
    T(d, (rx + 96, ly - 11), "EXTRACTED 源码中明确存在", F(SANS, 18), GREY)
    for i in range(0, 48, 12):
        d.line([(rx + 36 + i, ly + 22), (rx + 36 + i + 6, ly + 22)], fill=(172, 180, 188), width=2)
    T(d, (rx + 96, ly + 11), "INFERRED 由解析推断", F(SANS, 18), GREY)
    d.line([(rx + 380, ly), (rx + 428, ly)], fill=VERM, width=5)
    T(d, (rx + 440, ly - 11), "高亮：一条可解释的路径", F(SANS, 18), VERM_D)

    d.line([(110, 700), (1490, 700)], fill=RULE, width=1)
    rich(d, (110, 722), [("LOCOMO recall@10  ", F(SANSB, 22), INK), ("0.497", F(MONOB, 24), VERM),
                         ("   vs  mem0 0.048 ／ supermemory 0.149", F(SANS, 20), GREY)])
    T(d, (1490, 726), "代码建图 0 LLM credits ｜ 约 40 种语言 ｜ 每条边标注置信度",
      F(SANS, 19), GREY, anchor="ra")
    for i, ln in enumerate(["代价要说清：LongMemEval-S 问答 76%，与 dense RAG 持平；LOCOMO 问答 45.3%，低于 supermemory 的 49.7%。",
                            "它赢在召回与可解释，不在纯问答能力。"]):
        T(d, (110, 774 + i * 30), ln, F(SANS, 20), (110, 92, 82))

    p = os.path.join(OUT, "fig_context.png")
    img.save(p, optimize=True)
    return p


def fig_plugins():
    img, d = paper_base()
    d.rectangle([0, 0, W, 8], fill=VERM)

    T(d, (110, 66), "11 个插件，把技能从写代码搬到职能部门", F(HEI, 50), INK)
    T(d, (112, 144), "anthropics/knowledge-work-plugins ｜ 纯 markdown 与 JSON，无代码、无构建步骤 ｜ 面向 Claude Cowork",
      F(SANS, 23), GREY)
    d.line([(110, 192), (1490, 192)], fill=INK, width=2)

    roles = [
        ("效率", "productivity"), ("销售", "sales"), ("客服", "customer-support"),
        ("产品", "product-management"), ("市场", "marketing"), ("法务", "legal"),
        ("财务", "finance"), ("数据", "data"), ("企业检索", "enterprise-search"),
        ("生物科研", "bio-research"), ("插件管理", "plugin-management"),
    ]
    x0, y0, tw_, th_, gap = 110, 226, 322, 108, 18
    highlight = {"销售", "数据", "法务"}
    for i, (cn, slug) in enumerate(roles):
        c, r = i % 4, i // 4
        x = x0 + c * (tw_ + gap)
        y = y0 + r * (th_ + gap)
        hot = cn in highlight
        d.rectangle([x, y, x + tw_, y + th_], fill=(252, 250, 246),
                    outline=VERM if hot else RULE, width=2 if hot else 1)
        if hot:
            d.rectangle([x, y, x + 5, y + th_], fill=VERM)
        T(d, (x + 22, y + 18), cn, F(SANSB, 26), VERM_D if hot else INK)
        T(d, (x + 22, y + 60), slug, F(MONO, 15), GREY)

    # 第 12 格：说明
    x = x0 + 3 * (tw_ + gap)
    y = y0 + 2 * (th_ + gap)
    d.rectangle([x, y, x + tw_, y + th_], fill=(31, 38, 45))
    T(d, (x + 22, y + 22), "+ 自定义", F(SANSB, 24), WHITE)
    T(d, (x + 22, y + 62), "换连接器 · 灌公司上下文", F(SANS, 18), (170, 178, 186))

    yb = 634
    d.line([(110, yb), (1490, yb)], fill=RULE, width=1)
    T(d, (110, yb + 24), "一个细节最能说明方向：", F(SANSB, 23), INK)
    T(d, (110 + 250, yb + 26), "销售插件 2.1.0 给全部 36 个 skill 加了同一条规则 —— 每一行产出都要附可点击的来源链接。",
      F(SANS, 22), (70, 78, 86))
    T(d, (110, yb + 68), "与之配套的是治理动作：仓库本周引入 CI，非组织成员 PR 一律关闭并重定向，此前积压约 87 个外部 PR。",
      F(SANS, 21), (120, 104, 92))

    p = os.path.join(OUT, "fig_plugins.png")
    img.save(p, optimize=True)
    return p


if __name__ == "__main__":
    for fn in (cover, fig_octoverse, fig_skills, fig_php, fig_context, fig_plugins):
        print(fn.__name__, "->", fn())

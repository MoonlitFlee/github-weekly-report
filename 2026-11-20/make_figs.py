# -*- coding: utf-8 -*-
"""GitHub 周报 VOL.05 配图：封面 + 6 张信息图（1600x900）
硬规则：
1. 含中文的字符串只能用 simhei / msyh / msyhbd；Consolas 仅用于纯 ASCII。
2. 全角空格 U+3000 也不能进 mono 字体（同样变方框）。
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
DARK = (31, 38, 45)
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
    T(d, (112, 140), sub, F(SANS, 22), GREY)
    d.line([(110, 188), (1490, 188)], fill=INK, width=2)


def foot(d, src, right="VOL.05  2026-11-20"):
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
    gx, gy, cw, ch2 = 840, 196, 310, 176
    cells = [
        ("1/9", "审查 token 消耗", "确定性管道先筛，模型只做判断", VERM),
        ("85", "技能评分门槛", "低于阈值不许进仓库", (196, 108, 52)),
        ("83", "攻击方技能包", "681 份已披露报告提炼", (74, 122, 118)),
        ("8", "平台本月事故", "先可用性，再容量，再特性", (94, 116, 140)),
    ]
    for i, (num, label, note, col) in enumerate(cells):
        cx = gx + (i % 2) * (cw + 20)
        cy = gy + (i // 2) * (ch2 + 18)
        d.line([(cx, cy), (cx + cw, cy)], fill=(58, 66, 76), width=1)
        d.rectangle([cx, cy + 16, cx + 4, cy + 92], fill=col)
        T(d, (cx + 16, cy + 22), num, num_font(num, 58), WHITE)
        T(d, (cx + 18, cy + 108), label, F(SANSB, 19), (198, 206, 213))
        T(d, (cx + 18, cy + 140), note, F(SANS, 15), (134, 144, 154))

    # ---------- 右侧引言 ----------
    d.line([(gx, 596), (1490, 596)], fill=(52, 60, 70), width=1)
    q = "这一周，开源界交付的不是更强的模型，而是让模型可以被信任的那一层。"
    y = 618
    for ln in wrap_cn(d, q, F(SANS, 21), 650):
        T(d, (gx, y), ln, F(SANS, 21), (176, 186, 195))
        y += 34
    T(d, (gx, 700), "管道约束、评分门、人工签字——三条线同时落地。", F(SANS, 17), (118, 128, 138))

    # ---------- 左侧 ----------
    T(d, (110, 126), " ".join("GITHUB OPEN SOURCE WEEKLY"), F(MONO, 20), (118, 129, 139))
    T(d, (110, 160), "2026.11.14 — 11.20", F(MONO, 22), (148, 158, 166))
    T(d, (110, 196), "VOL. 05", F(MONO, 22), (148, 158, 166))

    d.rectangle([106, 268, 113, 486], fill=VERM)

    T(d, (140, 252), "给 Agent", F(HEI, 116), WHITE)
    T(d, (140, 388), "装刹车", F(HEI, 116), WHITE)

    T(d, (142, 538), "十条动态，一条暗线", F(SANS, 34), (198, 206, 213))
    T(d, (142, 590), "能力早已溢出，约束、度量与签字才刚开始补。", F(SANS, 21), (140, 150, 160))

    kw = [
        ("10", " 种编码 CLI", "被同一套 SOP 串起来"),
        ("500+", " 种密钥", "边写边查，不等合并"),
        ("1505", " 条标注缺陷", "公开基准才能比高下"),
        ("3", " 层评分", "把技能当依赖来管"),
    ]
    y = 650
    for a, b, c in kw:
        d.rectangle([142, y + 10, 150, y + 31], fill=VERM)
        parts = [(a, num_font(a, 22), WHITE)]
        if b:
            parts.append((b, F(SANS, 20), (150, 160, 169)))
        parts.append(("   ", F(SANS, 20), (90, 100, 110)))
        parts.append((c, F(SANS, 20), (146, 156, 165)))
        rich(d, (166, y), parts)
        y += 42

    d.line([(110, 832), (1490, 832)], fill=(40, 48, 56), width=1)
    T(d, (110, 850), "数据源   github.blog Changelog 与可用性报告 · Trending 周榜 · 项目仓库",
      F(SANS, 18), (106, 116, 125))
    T(d, (1490, 850), "2026-11-20", F(MONO, 18), (106, 116, 125), anchor="ra")

    p = os.path.join(OUT, "cover.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 1 / 审查管道
def fig_pipeline():
    img, d = paper_base()
    head(d, "把确定性放回管道里", "阿里 open-code-review　｜　确定性四步 + LLM 判断　｜　50 个仓库 / 200 个真实 PR / 1,505 条标注缺陷")
    T(d, (1490, 62), "54.4k stars", F(SANS, 20), VERM_D, anchor="ra")

    # 确定性四步
    T(d, (110, 206), "确定性部分：不许出错的环节交给代码", F(SANSB, 18), INK)
    steps = [
        ("①", "文件选择", "判定哪些改动要审、哪些过滤"),
        ("②", "文件打包", "关联文件合成审查单元，可并发"),
        ("③", "规则匹配", "按文件特征套模板，减少噪声"),
        ("④", "定位与反思", "独立模块校准行号与措辞"),
    ]
    y = 240
    for no, name, desc in steps:
        d.rectangle([110, y, 620, y + 76], fill=SOFT, outline=RULE, width=1)
        T(d, (128, y + 16), no, F(SANSB, 24), VERM)
        T(d, (168, y + 12), name, F(SANSB, 21), INK)
        T(d, (168, y + 46), desc, F(SANS, 15), (88, 96, 104))
        y += 84

    arrow(d, 630, 700, 240 + 4 * 84 - 46)

    # LLM 盒
    d.rectangle([706, 240, 1490, 240 + 4 * 84 - 8], fill=(240, 226, 216), outline=(206, 180, 164), width=1)
    T(d, (730, 262), "LLM Agent：只做判断", F(SANSB, 24), VERM_D)
    T(d, (730, 300), "情景化提示词", F(SANS, 17), (110, 64, 44))
    para(d, (730, 328), "按审查任务深度调优，而不是通用对话模板。", F(SANS, 15), (120, 76, 56), 740, 24)
    T(d, (730, 372), "情景化工具集", F(SANS, 17), (110, 64, 44))
    para(d, (730, 400), "用生产数据里的工具调用轨迹反推：留高频、砍冗余、去掉拉长调用链的新工具。",
         F(SANS, 15), (120, 76, 56), 740, 24)
    T(d, (730, 452), "「纯语言驱动的架构，对审查过程缺少硬约束。」", F(SANS, 15), (140, 92, 70))
    T(d, (730, 480), "—— 项目 README", F(SANS, 14), (150, 110, 90))

    # 下半：指标
    d.line([(110, 604), (1490, 604)], fill=INK, width=2)
    T(d, (110, 618), "代价与收益：一处刻意的取舍", F(SANSB, 18), INK)

    xs = 110
    stats = [("~1/9", "对比 Claude Code 的 token 消耗", VERM),
             ("更低", "召回率，主动让给通用 agent", NAVY),
             ("更高", "精确率与 F1，少报假警报", TEAL)]
    for num, cap, col in stats:
        T(d, (xs, 648), num, num_font(num, 44), col)
        T(d, (xs, 712), cap, F(SANS, 16), (86, 94, 102))
        xs += 440

    T(d, (110, 756), "基准 AACR-Bench 已公开（200 个真实 PR、10 种语言、1,505 条经 80+ 资深工程师交叉校验的真值缺陷）。",
      F(SANS, 16), (86, 94, 102))

    foot(d, "来源   github.com/alibaba/open-code-review　｜　Precision 优先、Recall 让步是设计选择而非缺陷")
    p = os.path.join(OUT, "fig_pipeline.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 2 / SOP
def fig_sop():
    img, d = paper_base()
    head(d, "把交付过程写成 SOP", "腾讯 LoopForge　｜　Agent / 脚本 / 人工关卡 / 子流程四类节点　｜　MIT　｜　v0.4.0")
    T(d, (1490, 62), "Go", F(SANS, 20), VERM_D, anchor="ra")

    # 节点链
    nodes = [
        ("需求", "agent", "澄清"),
        ("设计", "agent", "实现"),
        ("评审", "agent", "测试"),
        ("验收", "human", "交付"),
    ]
    # 用流程图：横排 7 个节点
    seq = [("需求", "A"), ("澄清", "A"), ("设计", "A"), ("实现", "A"),
           ("评审", "A"), ("测试", "S"), ("验收", "H"), ("交付", "D")]
    bw, gap = 148, 22
    x = 110
    y = 208
    for i, (name, kind) in enumerate(seq):
        col = {"A": (238, 230, 221), "S": (224, 234, 232), "H": (240, 216, 206), "D": (226, 232, 240)}[kind]
        bd = {"A": (200, 190, 176), "S": (176, 200, 196), "H": (206, 168, 150), "D": (176, 190, 206)}[kind]
        d.rectangle([x, y, x + bw, y + 86], fill=col, outline=bd, width=1)
        T(d, (x + bw // 2, y + 20), name, F(SANSB, 21), INK, anchor="ma")
        lab = {"A": "Agent", "S": "Script", "H": "Human gate", "D": "PR / MR"}[kind]
        T(d, (x + bw // 2, y + 54), lab, F(SANS, 14), (96, 104, 112), anchor="ma")
        if i < len(seq) - 1:
            arrow(d, x + bw + 4, x + bw + gap - 4, y + 43)
        x += bw + gap

    # 回流箭头（验收退回实现）
    d.line([(110 + 6 * (bw + gap) + bw // 2, y + 90), (110 + 6 * (bw + gap) + bw // 2, y + 128)],
           fill=(186, 62, 28), width=2)
    d.line([(110 + 6 * (bw + gap) + bw // 2, y + 128), (110 + 3 * (bw + gap) + bw // 2, y + 128)],
           fill=(186, 62, 28), width=2)
    d.line([(110 + 3 * (bw + gap) + bw // 2, y + 128), (110 + 3 * (bw + gap) + bw // 2, y + 118)],
           fill=(186, 62, 28), width=2)
    d.polygon([(110 + 3 * (bw + gap) + bw // 2, y + 92), (110 + 3 * (bw + gap) + bw // 2 - 6, y + 104),
               (110 + 3 * (bw + gap) + bw // 2 + 6, y + 104)], fill=(186, 62, 28))
    T(d, (1218, y + 108), "退回重做", F(SANS, 14), VERM_D)

    # 图例 + 关键点
    d.line([(110, 396), (1490, 396)], fill=RULE, width=1)
    T(d, (110, 410), "四类节点，各自有明确职责边界", F(SANSB, 18), INK)
    legend = [
        ("Agent", "提示词、执行器、模型、规则、技能与工具，负责想与写"),
        ("Script", "构建、测试、lint、出报告——不需要 AI 的地方不用 AI"),
        ("Human gate", "暂停，直到有人看过产物并签字，或退回某一步"),
        ("Sub-SOP", "把另一套 SOP 当子流程跑，复用已验证的路径"),
    ]
    y = 446
    for name, desc in legend:
        T(d, (110, y + 2), name, F(MONOB, 17), VERM_D)
        T(d, (250, y), desc, F(SANS, 17), (74, 82, 90))
        y += 38

    # 右侧：10 种 CLI
    d.rectangle([980, 404, 1490, 688], fill=SOFT, outline=RULE, width=1)
    T(d, (1002, 420), "被编排的 10 种编码 CLI", F(SANSB, 19), INK)
    clis = ["CodeBuddy", "Codex", "Claude Code", "OpenCode", "Cursor CLI",
            "Antigravity", "Kimi Code", "Pi", "DeepSeek Harness", "ZCode"]
    cx, cy = 1002, 460
    for i, c in enumerate(clis):
        col_i, row_i = i % 2, i // 2
        T(d, (cx + col_i * 246, cy + row_i * 34), c, F(MONO, 15) if not has_cjk(c) else F(SANS, 15), NAVY)
    T(d, (1002, 638), "内置 4 套 SOP：后端交付 / 前端交付 /", F(SANS, 15), (96, 104, 112))
    T(d, (1002, 662), "产品提案 / 缺陷修复。", F(SANS, 15), (96, 104, 112))

    # 左侧补充
    para(d, (110, 600), "SOP 本身可版本化、可发布；每次变更都能回溯到最初那条需求，并计入交付与成本报告。",
         F(SANS, 15), (140, 148, 156), 640, 24)

    # 底部：边界
    d.line([(110, 706), (1490, 706)], fill=INK, width=2)
    T(d, (110, 718), "边界说得很直白", F(SANSB, 18), INK)
    T(d, (110, 752), "Docker socket 等于宿主机守护进程控制权——只适用于可信团队；默认监听 0.0.0.0:8090，对外暴露前必须自建 HTTPS。",
      F(SANS, 16), VERM_D)

    foot(d, "来源   github.com/Tencent/LoopForge　｜　编排层不替代 CLI，只补齐「谁做、在哪跑、按什么顺序、由谁签字」")
    p = os.path.join(OUT, "fig_sop.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 3 / 评分与回归
def fig_eval():
    img, d = paper_base()
    head(d, "技能也要过门槛", "NVIDIA SkillEvaluator 三层评分　＋　GitHub Copilot Evals 公开预览　｜　把技能当依赖来管")
    T(d, (1490, 62), "同一周落地", F(SANS, 20), VERM_D, anchor="ra")

    # 左：三层
    T(d, (110, 206), "离线：三层递进，越往下越贵", F(SANSB, 18), INK)
    tiers = [
        ("Tier 1", "静态扫描", "schema、脚本 lint、token 预算、描述长度", "秒级，可进 pre-commit"),
        ("Tier 2", "深度校验", "有界 YAML 解析、别名展开预算、配置上界", "挡住解析层攻击"),
        ("Tier 3", "实跑与合成", "生成评测数据集、记录证据、给 agent 打分", "分钟级，需模型额度"),
    ]
    y = 242
    for name, title, desc, note in tiers:
        d.rectangle([110, y, 800, y + 128], fill=SOFT, outline=RULE, width=1)
        d.rectangle([110, y, 114, y + 128], fill=VERM if name == "Tier 1" else (NAVY if name == "Tier 2" else TEAL))
        T(d, (132, y + 18), name, F(MONOB, 16), NAVY)
        T(d, (132, y + 48), title, F(SANSB, 21), INK)
        T(d, (300, y + 22), desc, F(SANS, 15), (84, 92, 100))
        T(d, (300, y + 54), note, F(SANS, 14), (140, 148, 156))
        y += 142

    # 门槛
    d.rectangle([110, 668, 800, 738], fill=(240, 226, 216), outline=(206, 180, 164), width=1)
    T(d, (132, 682), "质量门", F(SANSB, 18), VERM_D)
    rich(d, (132, 710), [("--min-score 85", F(MONOB, 17), VERM_D),
                         ("　　低于阈值即判失败，pre-commit 直接拦下", F(SANS, 16), (120, 76, 56))])

    # 右：Copilot Evals
    d.line([(860, 200), (860, 716)], fill=RULE, width=1)
    T(d, (900, 206), "在线：GitHub Copilot Evals（11-17 公开预览）", F(SANSB, 18), INK)
    para(d, (900, 242), "eval 是对 AI 行为的可重复测试：给 agent 一个真实任务，描述什么算好结果，然后同时检查结果与到达路径。",
         F(SANS, 16), (74, 82, 90), 590, 28)

    rows = [
        ("1", "建", "为项目里的技能、自定义 agent 或 MCP 工具写一条 eval"),
        ("2", "跑", "每次运行前需人工批准，跑完看哪些检查通过、哪些失败"),
        ("3", "查", "失败时给出预期证据与实际证据的对照"),
        ("4", "比", "改动前后各跑一次，判断是变好还是回归"),
    ]
    y = 344
    for no, verb, desc in rows:
        T(d, (900, y), no, F(MONOB, 15), VERM)
        T(d, (924, y - 4), verb, F(SANSB, 19), INK)
        para(d, (958, y), desc, F(SANS, 15), (84, 92, 100), 530, 23)
        y += 54

    d.line([(900, 576), (1490, 576)], fill=RULE, width=1)
    T(d, (900, 590), "引擎是本地评估工具 Vally；Individual / Business /", F(SANS, 15), (96, 104, 112))
    T(d, (900, 614), "Enterprise 三档订阅均可用。", F(SANS, 15), (96, 104, 112))
    para(d, (900, 652), "关键差别：离线评分回答「这份技能写得对不对」，在线 eval 回答「换了模型、改了提示词之后，行为有没有退化」。",
         F(SANS, 15), (120, 76, 56), 590, 24)

    foot(d, "来源   github.com/NVIDIA/SkillEvaluator（Apache-2.0）　｜　github.blog Copilot Evals 公开预览（2026-11-17）")
    p = os.path.join(OUT, "fig_eval.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 4 / 攻防两端
def fig_attack():
    img, d = paper_base()
    head(d, "攻防两端，被同一套方法封装", "Claude-BugHunter 把 681 份披露报告变成技能　｜　密钥扫描下沉到写代码的那一刻")
    T(d, (1490, 62), "同一周", F(SANS, 20), VERM_D, anchor="ra")

    # 左栏
    T(d, (110, 206), "攻击方：从报告里提炼清单", F(SANSB, 18), VERM_D)
    nums = [("83", "skills"), ("15", "slash commands"), ("681", "披露报告模式"), ("24", "漏洞类别")]
    x = 110
    for n, cap in nums:
        T(d, (x, 240), n, num_font(n, 44), VERM)
        T(d, (x, 300), cap, F(SANS, 15), (96, 104, 112))
        x += 178

    layers = [
        ("Think", "方法论与红队纪律，五阶段非线性流程"),
        ("Hunt webapps", "58 个 hunt-* 技能：XSS / SQLi / SSRF / IDOR / SSTI …"),
        ("Hit perimeter", "M365、Okta、vCenter、SSL-VPN、云 IAM 的攻击链"),
        ("Ship it", "7-Question Gate、VRT 分级、报告与证据卫生"),
    ]
    y = 344
    for name, desc in layers:
        T(d, (110, y), name, F(MONOB, 15), NAVY)
        T(d, (270, y - 2), desc, F(SANS, 15), (84, 92, 100))
        y += 36

    d.rectangle([110, 512, 740, 660], fill=SOFT, outline=RULE, width=1)
    T(d, (130, 526), "它自己先说清楚的事", F(SANSB, 17), INK)
    para(d, (130, 556), "只对自有资产或已获书面授权的目标使用。平台侧还可能直接拒绝攻击性工作——即便授权、即便在范围内。",
         F(SANS, 15), (84, 92, 100), 580, 24)
    para(d, (130, 610), "43 个原创技能 + 8 个上游 vendored；代码 MIT、内容 CC BY 4.0。",
         F(SANS, 15), (120, 76, 56), 580, 24)

    # 分隔
    d.line([(790, 206), (790, 700)], fill=RULE, width=1)

    # 右栏
    T(d, (830, 206), "防守方：把检测挪到合并之前", F(SANSB, 18), TEAL)
    T(d, (830, 240), "Copilot 安全审查专家现在会直接调用 GitHub 密钥扫描", F(SANS, 16), (74, 82, 90))

    rn = [("500+", "可检测的密钥类型"), ("150+", "共建目录的行业伙伴")]
    x = 830
    for n, cap in rn:
        T(d, (x, 282), n, num_font(n, 44), TEAL)
        T(d, (x, 342), cap, F(SANS, 15), (96, 104, 112))
        x += 330

    T(d, (830, 392), "三条路都通", F(SANSB, 17), INK)
    paths = [
        ("CLI / app", "/security-review 或委派给 security-review 子 agent"),
        ("SDK", "自己的 agent 在交付前请求一次审查，不必自建检测器"),
        ("PR 审查", "在新增行上标出密钥，补上开发阶段漏掉的"),
    ]
    y = 424
    for name, desc in paths:
        T(d, (830, y), name, F(SANSB, 15), NAVY)
        T(d, (952, y), desc, F(SANS, 15), (84, 92, 100))
        y += 34

    d.rectangle([830, 528, 1490, 660], fill=(226, 236, 234), outline=(176, 200, 196), width=1)
    T(d, (850, 542), "三个容易忽略的前提", F(SANSB, 17), TEAL)
    T(d, (850, 574), "默认关闭，需逐工具开启", F(SANS, 15), (60, 84, 82))
    T(d, (850, 600), "只检查改动，不搜索仓库历史", F(SANS, 15), (60, 84, 82))
    T(d, (850, 626), "按 Secret Protection AI Credit 计费", F(SANS, 15), (60, 84, 82))

    # 底部结论
    d.line([(110, 716), (1490, 716)], fill=INK, width=2)
    T(d, (110, 730), "同一形态：把专家经验压成可执行、可复核的条目，然后交给机器重复执行。",
      F(SANSB, 19), INK)
    T(d, (110, 764), "区别只在一点——攻击方的清单公开在 GitHub 上，防守方的清单锁在平台的检测器里。",
      F(SANS, 16), (86, 94, 102))

    foot(d, "来源   github.com/elementalsouls/Claude-BugHunter　｜　github.blog changelog（2026-11-17）")
    p = os.path.join(OUT, "fig_attack.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 5 / 可操作对象与标准
def fig_office():
    img, d = paper_base()
    head(d, "文档成为可操作对象，技能成为标准件", "Univer 把 Office 拆成给 agent 用的 SDK　｜　Google 用 Stitch 押注 Agent Skills 标准")
    T(d, (1490, 62), "30.4k / 10.7k", F(SANS, 20), VERM_D, anchor="ra")

    # 左：Univer
    T(d, (110, 206), "Univer：三个 SDK 层，agent 站在最上面", F(SANSB, 18), INK)
    stack = [
        ("AI SDK", "内容工具、执行、审阅集成——把 Office 能力接到已有 agent 与工作流", VERM, (240, 226, 216)),
        ("Server SDK", "实时协作、编辑历史、Office 文件导入导出（单独分发）", NAVY, (226, 232, 240)),
        ("Web SDK", "内容模型、编辑、渲染、公式计算、Facade API（Apache-2.0）", TEAL, (226, 236, 234)),
    ]
    y = 246
    for name, desc, col, bg in stack:
        d.rectangle([110, y, 760, y + 104], fill=bg, outline=RULE, width=1)
        d.rectangle([110, y, 114, y + 104], fill=col)
        T(d, (132, y + 14), name, F(SANSB, 22), INK)
        para(d, (132, y + 48), desc, F(SANS, 15), (84, 92, 100), 600, 23)
        y += 114

    T(d, (110, 604), "关键设计：草稿在工作树里，人看过才合", F(SANSB, 17), INK)
    para(d, (110, 636), "agent 在隔离 Worktree 中多轮编辑并校验渲染结果，再交人 review、merge 或打回；格式覆盖 XLSX / DOCX / PPTX。",
         F(SANS, 15), (84, 92, 100), 650, 24)
    para(d, (110, 692), "开源部分 Apache-2.0 可商用；Server SDK 与商业插件另行授权，免费评估带水印与功能限制。",
         F(SANS, 15), (120, 76, 56), 650, 24)

    # 右：Stitch
    d.line([(810, 200), (810, 760)], fill=RULE, width=1)
    T(d, (850, 206), "Stitch Skills：标准比功能更值得看", F(SANSB, 18), INK)

    nums = [("17", "个技能"), ("3", "个插件包"), ("6", "种宿主")]
    x = 850
    for n, cap in nums:
        T(d, (x, 244), n, num_font(n, 44), VERM)
        T(d, (x, 304), cap, F(SANS, 15), (96, 104, 112))
        x += 212

    groups = [
        ("stitch-design", "6 个：代码转设计、生成、设计系统、抽取 DESIGN.md"),
        ("stitch-build", "5 个：React / React Native / Vite 面板 / Remotion / shadcn"),
        ("stitch-utilities", "6 个：design-md、增强提示词、SITE.md、多页循环、品味"),
    ]
    y = 350
    for name, desc in groups:
        T(d, (850, y), name, F(MONOB, 15), NAVY)
        para(d, (850, y + 24), desc, F(SANS, 15), (84, 92, 100), 620, 23)
        y += 76

    d.rectangle([850, 580, 1490, 700], fill=(240, 226, 216), outline=(206, 180, 164), width=1)
    T(d, (870, 594), "值得记一笔的三个细节", F(SANSB, 17), VERM_D)
    T(d, (870, 626), "技能按 agentskills.io 开放标准写，不绑定单一 agent", F(SANS, 15), (120, 76, 56))
    T(d, (870, 652), "宿主各自安装路径不同，OpenCode 需手工改名适配", F(SANS, 15), (120, 76, 56))
    T(d, (870, 678), "官方声明：不是 Google 官方支持产品", F(SANS, 15), (120, 76, 56))

    foot(d, "来源   github.com/dream-num/univer　｜　github.com/google-labs-code/stitch-skills")
    p = os.path.join(OUT, "fig_office.png")
    img.save(p, optimize=True)
    return p


# ==================================================== 6 / 可用性
def fig_avail():
    img, d = paper_base()
    head(d, "十月的八本账", "GitHub 月度可用性报告　｜　8 起事故　｜　「先可用性，再容量，再功能」")
    T(d, (1490, 62), "10 月", F(SANS, 20), VERM_D, anchor="ra")

    # 统计条
    stats = [("8", "起降级事故", VERM), ("34,128", "登录受影响用户", NAVY),
             ("43%", "峰值合并失败率", VERM), ("140/151", "生产服务已迁 Azure", TEAL)]
    x = 110
    for n, cap, col in stats:
        T(d, (x, 206), n, num_font(n, 46), col)
        T(d, (x, 268), cap, F(SANS, 16), (86, 94, 102))
        x += 350

    d.line([(110, 316), (1490, 316)], fill=INK, width=2)
    T(d, (110, 330), "八次中断，五种根因", F(SANSB, 18), INK)

    events = [
        ("10-05", "Actions 排队", "部分网络故障不快速失败，超时堆积→内存耗尽重启；转移后容量不足", "3h38m"),
        ("10-06", "企业迁移拖垮共享库", "导入器不降载，超大批量查询吃光连接池；1.3% 请求失败", "6m +3h30m"),
        ("10-07", "写入中断 ×2", "新路由机携带过期记录当选 leader，错误设置通过了校验", "19m"),
        ("10-19", "缓存重连风暴", "全部服务器同时重连，重试流量打满跨区链路", "1h7m"),
        ("10-21", "事件流内存过载", "失败即新建连接，连接与内存同步上升；审计日志积压 6h46m", "4h30m"),
        ("10-28", "上游凭证失效", "模型供应商凭证过期，约 1/10 请求失败；单模型功能受损更重", "1h16m"),
        ("10-30", "连接池耗尽", "写入后紧跟数秒慢查询，占着连接空等；43% 合并失败", "31m"),
    ]
    y = 358
    for date, title, desc, dur in events:
        T(d, (110, y), date, F(MONOB, 15), NAVY)
        T(d, (200, y - 2), title, F(SANSB, 16), INK)
        T(d, (1490, y - 2), dur, F(MONOB, 15), (140, 148, 156), anchor="ra")
        T(d, (200, y + 22), desc, F(SANS, 14), (100, 108, 116))
        y += 50

    # 结论
    d.rectangle([110, 712, 1490, 786], fill=(240, 226, 216), outline=(206, 180, 164), width=1)
    T(d, (132, 724), "重复出现的模式：一次局部故障，因为「不快速失败」变成了全局故障。",
      F(SANSB, 18), VERM_D)
    T(d, (132, 754), "七条整改里五条是「加退避、加随机、加告警」——把级联从设计上掐断，而不是靠人盯。",
      F(SANS, 15), (120, 76, 56))

    foot(d, "来源   github.blog/news-insights/company-news/github-availability-report-october-2026")
    p = os.path.join(OUT, "fig_avail.png")
    img.save(p, optimize=True)
    return p


if __name__ == "__main__":
    for fn in (cover, fig_pipeline, fig_sop, fig_eval, fig_attack, fig_office, fig_avail):
        print(fn())

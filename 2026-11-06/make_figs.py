# -*- coding: utf-8 -*-
"""GitHub 周报 VOL.03 配图 v2：封面 + 5 张信息图（1600x900）
硬规则：任何含中文的字符串只能用 simhei / msyh / msyhbd；
        Consolas 仅用于纯 ASCII，否则会渲染成方框。"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "assets")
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
SOFT   = (252, 250, 246)

W, H = 1600, 900
CJK = set("　-〿㐀-䶿一-鿿＀-￯")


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


def mono_or_sans(txt, size, bold=False, path=SANS):
    """含中文退回 SANS，避免方框"""
    if has_cjk(txt):
        return F(path, size)
    return F(MONOB if bold else MONO, size)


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


# ============================================================ 封面
def cover():
    img, d = dark_base()

    bx0, bx1 = 900, 1490
    layers = [
        ("客户端 / API / Web UI", "一次 git push", (39, 46, 54), (146, 156, 165)),
        ("SPOKES", "路由 · 分区 · 租户隔离 · 缓存热度", (45, 53, 62), (166, 175, 184)),
        ("VIRTUAL REPLICAS", "无状态 · 本地盘只当缓存 · 可丢弃", (52, 61, 71), (184, 193, 201)),
    ]
    y = 206
    for name, sub, bg, fg in layers:
        d.rectangle([bx0, y, bx1, y + 76], fill=bg)
        T(d, (bx0 + 22, y + 14), name, mono_or_sans(name, 17, True, SANSB), fg)
        T(d, (bx0 + 22, y + 42), sub, F(SANS, 16), (138, 148, 157))
        y += 84

    d.rectangle([bx0, y, bx0 + 280, y + 100], fill=(88, 34, 18))
    T(d, (bx0 + 20, y + 14), "REF-CAS", F(MONOB, 17), (250, 196, 170))
    T(d, (bx0 + 20, y + 42), "只管引用", F(SANS, 19), (255, 236, 226))
    T(d, (bx0 + 20, y + 70), "数万 ops/s", F(SANS, 16), (235, 176, 148))

    d.rectangle([bx0 + 300, y, bx1, y + 100], fill=(38, 45, 54))
    T(d, (bx0 + 320, y + 14), "AZURE BLOB", F(MONOB, 17), (160, 170, 180))
    T(d, (bx0 + 320, y + 42), "不可变对象 / packs", F(SANS, 18), (198, 207, 215))
    T(d, (bx0 + 320, y + 70), "写一次，不再改", F(SANS, 16), (132, 142, 151))

    d.line([(bx0, y + 118), (bx1, y + 118)], fill=(44, 52, 60), width=1)
    T(d, (bx0, y + 130), "COMPACTION NODES　后台压缩 / GC，不占副本算力", F(SANS, 15), (108, 118, 127))

    # 左侧
    T(d, (110, 126), " ".join("GITHUB OPEN SOURCE WEEKLY"), F(MONO, 20), (118, 129, 139))
    T(d, (110, 160), "2026.10.31 — 11.06", F(MONO, 22), (148, 158, 166))
    T(d, (110, 196), "VOL. 03", F(MONO, 22), (148, 158, 166))

    d.rectangle([106, 250, 113, 434], fill=VERM)

    T(d, (140, 236), "为Agent", F(HEI, 100), WHITE)
    T(d, (140, 344), "重铺地基", F(HEI, 100), WHITE)

    T(d, (142, 484), "10 条值得关注的开源动态", F(SANS, 32), (198, 206, 213))

    kw = [
        ("7,200", " 次 / 秒", "单仓推送量，比今天高两个数量级"),
        ("apm.yml", "", "技能正式进入依赖图"),
        ("5.28 s", "", "每个 token，2.78T 参数跑在单 CPU"),
        ("12-02", "", "pull_request_target 默认阻断"),
    ]
    y = 566
    for a, b, c in kw:
        d.rectangle([142, y + 12, 150, y + 33], fill=VERM)
        parts = [(a, mono_or_sans(a, 24, True, SANSB), WHITE)]
        if b:
            parts.append((b, F(SANS, 22), (150, 160, 169)))
        parts.append(("　　", F(SANS, 22), (90, 100, 110)))
        parts.append((c, F(SANS, 22), (148, 158, 167)))
        rich(d, (170, y), parts)
        y += 50

    d.line([(110, 832), (1490, 832)], fill=(40, 48, 56), width=1)
    T(d, (110, 850), "数据源　GitHub 工程博客 · Changelog · 各项目仓库与 Trending", F(SANS, 18), (106, 116, 125))
    T(d, (1490, 850), "2026-11-06", F(MONO, 18), (106, 116, 125), anchor="ra")

    p = os.path.join(OUT, "cover.png")
    img.save(p, optimize=True)
    return p


# ============================================================ 1 / Rubicon
def fig_storage():
    img, d = paper_base()
    d.rectangle([0, 0, W, 8], fill=VERM)

    T(d, (110, 62), "一条 push 的旅程，被重写了", F(HEI, 50), INK)
    T(d, (112, 140), "GitHub Project Rubicon　｜　2026 年 5 月立项　｜　当前 limited private preview，明年初扩大",
      F(SANS, 22), GREY)
    d.line([(110, 188), (1490, 188)], fill=INK, width=2)

    stats = [
        ("7,200", " 次 / 秒", "单仓库目标推送吞吐", VERM),
        ("5,000", " 个", "同一仓库并发操作的 agent", DARK),
        ("数百", " 次 / 秒", "旧 Blob WAL 方案实测上限", GREY),
    ]
    x = 110
    for num, unit, cap, col in stats:
        rich(d, (x, 214), [(num, mono_or_sans(num, 62, True, SANSB), col),
                           (unit, F(SANS, 22), col)])
        T(d, (x, 300), cap, F(SANS, 20), (86, 94, 102))
        x += 468

    T(d, (1490, 214), "约两个数量级的差距", F(SANS, 19), VERM_D, anchor="ra")

    # 架构条
    ay = 384
    boxes = [
        ("SPOKES", "路由 / 分区 / 租户隔离", 0.000, 0.195, (237, 233, 225), INK),
        ("VIRTUAL REPLICAS", "无状态，本地盘只当缓存", 0.205, 0.335, (231, 235, 239), NAVY),
        ("REF-CAS", "引用 + pack 清单，只存指针", 0.550, 0.235, (240, 222, 212), VERM_D),
        ("AZURE BLOB", "全部不可变对象与 packs", 0.795, 0.205, (233, 229, 221), INK),
    ]
    for name, sub, off, wid, bg, fg in boxes:
        x0 = 110 + 1380 * off
        x1 = x0 + 1380 * wid
        d.rectangle([x0, ay, x1, ay + 92], fill=bg, outline=(204, 197, 183), width=1)
        T(d, (x0 + 16, ay + 14), name, mono_or_sans(name, 16, True, SANSB), fg)
        inner = 1380 * wid - 32
        for i, ln in enumerate(wrap_cn(d, sub, F(SANS, 16), inner)):
            T(d, (x0 + 16, ay + 42 + i * 22), ln, F(SANS, 16), (84, 92, 100))

    T(d, (110, ay - 24), "客户端 / API / Web UI", F(SANS, 16), GREY)
    T(d, (110, ay + 104), "写：副本索引 pack → 上传 Blob → 提交一个 Ref-CAS 事务　　读：先问版本是否最新，再只取需要的 pack",
      F(SANS, 16), (100, 108, 116))

    # 洞察
    d.rectangle([110, 528, 1490, 616], fill=DARK)
    rich(d, (134, 544), [("真正需要达成顺序一致的，只有引用更新这一小块数据", F(SANSB, 26), WHITE),
                         ("　　其余全部可并行", F(SANS, 23), (226, 158, 128))])
    T(d, (134, 582), "旧方案卡在这里：一个 blob 同时只允许一个条件写在途，吞吐天花板 = 一次往返一次写。",
      F(SANS, 17), (166, 176, 185))

    items = [
        ("压缩搬走", "compaction 与 GC 移出副本，按 pack 哈希分片 + 租约认领，加节点即加吞吐"),
        ("pack 不再膨胀", "open segment → seal → 分层合并，写入攀升时 pack 数量基本持平"),
        ("读路径变便宜", "未变化的仓库只需一次版本比较即返回，不停留、不拉取"),
    ]
    y = 642
    for k, v in items:
        d.rectangle([110, y + 9, 116, y + 31], fill=VERM)
        T(d, (136, y), k, F(SANSB, 22), INK)
        T(d, (330, y + 3), v, F(SANS, 20), (70, 78, 86))
        y += 46

    d.line([(110, 786), (1490, 786)], fill=RULE, width=1)
    T(d, (110, 804), "原文给出的对照：该单仓库日请求从 3 月的 4,400 万涨到 5 月的 1.81 亿，四倍，且仍在指数轨迹上；当今天最繁忙的仓库，每秒最多几十次写。",
      F(SANS, 19), (110, 92, 82))
    T(d, (1490, 842), "来源　github.blog/engineering　2026-11-05", F(SANS, 17), GREY, anchor="ra")

    p = os.path.join(OUT, "fig_storage.png")
    img.save(p, optimize=True)
    return p


# ============================================================ 2 / 供应链
def fig_supply():
    img, d = paper_base()
    d.rectangle([0, 0, W, 8], fill=VERM)

    T(d, (110, 62), "技能变成了依赖项，但只装了一半的保险", F(HEI, 48), INK)
    T(d, (112, 138), "左：Dependabot 开始管 apm.yml　｜　右：公开仓库的 pull_request_target 将被默认关掉",
      F(SANS, 22), GREY)
    d.line([(110, 184), (1490, 184)], fill=INK, width=2)

    # 左：依赖链
    T(d, (110, 206), "① 技能进入依赖图", F(SANSB, 24), INK)
    chain = [
        ("apm.yml", "声明 skills / prompts / instructions 的 git 依赖"),
        ("Dependabot", "开 PR 升版本，并重生成锁文件"),
        ("apm.lock.yaml", "锁文件，但只锁得住版本"),
    ]
    y = 252
    for i, (a, b) in enumerate(chain):
        d.rectangle([110, y, 660, y + 84], fill=SOFT, outline=RULE, width=1)
        T(d, (128, y + 13), a, F(MONOB, 20), NAVY)
        T(d, (128, y + 45), b, F(SANS, 17), (76, 84, 92))
        if i < 2:
            d.line([(385, y + 84), (385, y + 108)], fill=(166, 174, 182), width=2)
            d.polygon([(385, y + 114), (379, y + 104), (391, y + 104)], fill=(166, 174, 182))
        y += 114

    d.rectangle([110, 594, 660, 692], fill=(246, 232, 224))
    T(d, (128, 608), "缺的那一半", F(SANSB, 20), VERM_D)
    for i, ln in enumerate(["只支持 version updates，不支持 security updates。",
                            "技能能自动升版，但漏洞不会自动被修。"]):
        T(d, (128, 640 + i * 26), ln, F(SANS, 17), (118, 60, 42))

    # 右：时间线
    T(d, (820, 206), "② 最常被滥用的触发器，即将默认关闭", F(SANSB, 24), INK)
    T(d, (820, 242), "pull_request_target 运行在基仓库上下文，并能读 secrets；一旦执行 fork 的代码即失守。",
      F(SANS, 17), (84, 92, 100))

    ty = 366
    d.line([(850, ty), (1450, ty)], fill=(204, 197, 183), width=3)
    ev = [
        (872, "11-09", "灰度强制", ["16:00—18:00 UTC", "被拦的工作流直接失败"], (34, 40, 46)),
        (1140, "11-16", "第二次灰度", ["同样的两小时窗口", "用来验证是否已放行"], (34, 40, 46)),
        (1402, "12-02", "正式默认阻断", ["仅公开仓库", "Free / Team / 企业版"], VERM),
    ]
    for x, date, title, desc, col in ev:
        d.ellipse([x - 17, ty - 17, x + 17, ty + 17], outline=col, width=2)
        d.ellipse([x - 8, ty - 8, x + 8, ty + 8], fill=col)
        T(d, (x, ty - 74), date, F(MONOB, 28), col, anchor="ma")
        T(d, (x, ty + 38), title, F(SANSB, 22), INK, anchor="ma")
        for i, ln in enumerate(desc):
            T(d, (x, ty + 74 + i * 26), ln, F(SANS, 16), GREY, anchor="ma")

    for i, ln in enumerate(wrap_cn(d, "两个改动指向同一件事：技能从一段可被复制的文本，变成了一个需要追踪版本的包。", F(SANS, 20), 620)):
        T(d, (820, 522 + i * 30), ln, F(SANS, 20), (70, 78, 86))

    d.rectangle([820, 594, 1490, 692], fill=SOFT, outline=RULE, width=1)
    T(d, (840, 608), "现在就能做的", F(SANSB, 20), NAVY)
    for i, ln in enumerate(["规则已处于评估模式，只警告不拦截：用 Insights 先看会命中哪些工作流，",
                            "再用 workflow file targeting 精确放行，而不是整类放开。"]):
        T(d, (840, 640 + i * 26), ln, F(SANS, 17), (70, 78, 86))

    d.line([(110, 740), (1490, 740)], fill=RULE, width=1)
    T(d, (110, 760), "两条线合起来是同一件事：agent 的技能正在被纳入既有供应链机制，但先被纳入的是「升级」，不是「体检」。",
      F(SANSB, 21), INK)
    T(d, (110, 800), "上一期已有一条实证：4.2 万个公开技能里 26.1% 含漏洞、5.2% 表现出可能的恶意意图。管版本不等于管风险。",
      F(SANS, 19), (110, 92, 82))

    p = os.path.join(OUT, "fig_supply.png")
    img.save(p, optimize=True)
    return p


# ============================================================ 3 / computer use
def fig_computer():
    img, d = paper_base()
    d.rectangle([0, 0, W, 8], fill=VERM)

    T(d, (110, 62), "让 Agent 操作电脑：像素派与语义派", F(HEI, 48), INK)
    T(d, (112, 138), "同一条 observe–act 循环，定位方式不同，决定了谁能真的上线", F(SANS, 22), GREY)

    py, ph, pw = 186, 396, 660
    for px, title, cap in [(110, "像素坐标　／　截图派的极限", "回答：这个按钮在屏幕上的第几个像素"),
                           (830, "无障碍树　／　语义 ref", "回答：这个按钮是「保存」，它现在可点")]:
        d.rectangle([px, py, px + pw, py + ph], fill=SOFT, outline=RULE, width=1)
        T(d, (px + 24, py + 14), title, F(SANSB, 23), INK)
        T(d, (px + 24, py + 50), cap, F(SANS, 16), GREY)

    # 左：像素网格
    gx, gy, gs, cols, rows = 150, 274, 30, 13, 6
    for i in range(cols):
        for j in range(rows):
            d.rectangle([gx + i * gs, gy + j * gs, gx + i * gs + gs - 2, gy + j * gs + gs - 2],
                        fill=(238, 233, 223))
    d.rectangle([gx + 5 * gs, gy + 2 * gs, gx + 8 * gs, gy + 4 * gs], fill=(206, 199, 185))
    px_, py_ = gx + 6 * gs + 15, gy + 3 * gs + 15
    d.ellipse([px_ - 7, py_ - 7, px_ + 7, py_ + 7], fill=VERM)
    T(d, (px_ + 14, py_ - 11), "实际落点", F(SANS, 15), VERM_D)
    d.line([(px_ - 18, py_ + 22), (px_ - 34, py_ + 40)], fill=VERM, width=2)
    d.ellipse([px_ - 41, py_ + 33, px_ - 27, py_ + 47], outline=VERM, width=2)
    T(d, (px_ - 41, py_ + 54), "以为的落点", F(SANS, 15), VERM_D)

    for i, ln in enumerate(["换分辨率、开暗色模式、弹一个通知，坐标就偏了。",
                            "每次都要重新截整屏，成本随屏幕面积走。"]):
        T(d, (134, py + 296 + i * 25), "· " + ln, F(SANS, 16), (84, 92, 100))

    # 右：树
    rx = 856
    tree = [
        (0, "window", "com.apple.TextEdit", False),
        (1, "menu bar", "ref=e04", False),
        (1, "text area", "ref=e12", False),
        (2, "button 保存", "ref=e15 · enabled", True),
        (2, "button 导出", "ref=e16 · offscreen", False),
    ]
    yy = py + 80
    for ind, name, meta, hot in tree:
        x = rx + 4 + ind * 24
        if ind:
            d.line([(x - 12, yy - 8), (x - 12, yy + 18)], fill=(192, 186, 174), width=1)
            d.line([(x - 12, yy + 18), (x - 4, yy + 18)], fill=(192, 186, 174), width=1)
        d.rectangle([x, yy, x + 500, yy + 36],
                    fill=(240, 222, 212) if hot else (250, 248, 244),
                    outline=VERM if hot else (226, 220, 208), width=2 if hot else 1)
        T(d, (x + 12, yy + 8), name, mono_or_sans(name, 17), VERM_D if hot else INK)
        T(d, (x + 292, yy + 10), meta, F(MONO, 14), GREY)
        yy += 40

    for i, ln in enumerate(["失败是显式的：STALE_REF、POLICY_DENIED、AMBIGUOUS_TARGET。",
                            "ref 失效即要求重取，而不是猜一个坐标点下去。"]):
        T(d, (854, py + 296 + i * 25), "· " + ln, F(SANS, 16), (84, 92, 100))

    # 底部环境
    T(d, (110, 606), "底部这层在变重：agent 需要一个能开、能扔、能搬走的「计算机」",
      F(SANSB, 22), INK)
    envs = [
        ("云盒", "托管实例，浏览器与终端都在里面", (231, 235, 239), NAVY),
        ("本地 VM", "Docker / Podman rootless，AppArmor + seccomp", (237, 233, 225), INK),
        ("自有 VPS", "单向出站 WebSocket，命令白名单", (246, 232, 224), VERM_D),
    ]
    x = 110
    for name, desc, bg, fg in envs:
        d.rectangle([x, 648, x + 440, 736], fill=bg, outline=RULE, width=1)
        T(d, (x + 20, 664), name, F(SANSB, 22), fg)
        for i, ln in enumerate(wrap_cn(d, desc, F(SANS, 16), 400)):
            T(d, (x + 20, 700 + i * 24), ln, F(SANS, 16), (76, 84, 92))
        x += 460

    d.line([(110, 766), (1490, 766)], fill=RULE, width=1)
    T(d, (110, 786), "顺带一个信号：Vercel 一周内把浏览器（agent-browser）与桌面（agent-desktop）两侧都补齐，开源但不接受大功能 PR。",
      F(SANS, 18), (110, 92, 82))
    T(d, (1490, 828), "来源　vercel-labs/agent-desktop · milind-soni/OpenMausBot", F(SANS, 16), GREY, anchor="ra")

    p = os.path.join(OUT, "fig_computer.png")
    img.save(p, optimize=True)
    return p


# ============================================================ 4 / 星数榜
def fig_rank():
    img, d = paper_base()
    d.rectangle([0, 0, W, 8], fill=VERM)

    T(d, (110, 62), "本周涨得最快的十个仓库", F(HEI, 50), INK)
    T(d, (112, 140), "2026 年第 45 周（11.02—11.06）　｜　实心为本期收录，灰色为前几期已推送",
      F(SANS, 22), GREY)
    d.line([(110, 186), (1490, 186)], fill=INK, width=2)

    rows = [
        ("pingdotgg/t3code", 14580, "控制面，本期首条", True),
        ("pbakaus/impeccable", 10921, "设计词汇表 · 已推", False),
        ("thedotmack/claude-mem", 8822, "跨会话记忆 · 已推", False),
        ("Nutlope/hallmark", 7622, "反 AI 套路设计", False),
        ("HKUDS/DeepTutor", 7512, "个性化辅导 · 已推", False),
        ("Leonxlnx/taste-skill", 5935, "给 agent 装品味", False),
        ("milind-soni/OpenMausBot", 5847, "自带虚拟机的 bot", True),
        ("obra/superpowers", 5565, "技能框架与方法论", False),
        ("calesthio/OpenMontage", 3743, "agent 视频流水线", True),
        ("max-sixty/worktrunk", 1261, "worktree 管理 CLI", True),
    ]
    X0, XMAX = 600, 1130
    mx = 14580
    y = 222
    for name, val, note, hot in rows:
        T(d, (110, y + 3), name, F(MONO, 17), INK if hot else (98, 106, 114))
        w = (val / mx) * (XMAX - X0)
        d.rectangle([X0, y, X0 + w, y + 26], fill=VERM if hot else (215, 208, 195))
        T(d, (1215, y + 3), f"{val:,}", F(MONOB, 17), VERM_D if hot else (86, 94, 102), anchor="ra")
        T(d, (1244, y + 4), note, F(SANS, 16), (128, 66, 46) if hot else (110, 118, 126))
        y += 44

    T(d, (110, 682), "单日口径补充（11-05，与周榜不可直接相加）", F(SANSB, 20), INK)
    daily = [("NVIDIA/auto-ontology", "2,707"), ("vercel-labs/agent-desktop", "2,173"),
             ("D4Vinci/Scrapling", "1,661"), ("floci-io/floci", "784")]
    x = 110
    for name, v in daily:
        T(d, (x, 718), name, F(MONO, 16), NAVY)
        T(d, (x, 744), "+" + v, F(MONOB, 24), VERM)
        x += 350

    d.line([(110, 800), (1490, 800)], fill=RULE, width=1)
    T(d, (110, 818), "十席里有八席仍然在「给 agent 装能力」，但排头的几个都在做同一件事：把 agent 关进一个可被观察的界面。",
      F(SANS, 19), (110, 92, 82))
    T(d, (1490, 856), "来源　git-trending-rank 周榜 / 日榜 2026-11-05", F(SANS, 16), GREY, anchor="ra")

    p = os.path.join(OUT, "fig_rank.png")
    img.save(p, optimize=True)
    return p


# ============================================================ 5 / 内存墙
def fig_reality():
    img, d = paper_base()
    d.rectangle([0, 0, W, 8], fill=VERM)

    T(d, (110, 62), "2.78 万亿参数，跑在一颗 CPU 上", F(HEI, 48), INK)
    T(d, (112, 138), "FareedKhan-dev/kimi-k3-in-c　｜　纯 C99，无 BLAS、无框架、无 GPU，8.24 GB 内存",
      F(SANS, 22), GREY)
    d.line([(110, 184), (1490, 184)], fill=INK, width=2)

    trio = [("2.78", " T 参数", "Kimi K3 全量权重", INK),
            ("8.24", " GB 内存", "单机 RAM 占用", NAVY),
            ("5.28", " 秒 / token", "稳态解码速度", VERM)]
    x = 110
    for num, unit, cap, col in trio:
        rich(d, (x, 210), [(num, F(MONOB, 74), col), (unit, F(SANS, 21), col)])
        T(d, (x, 304), cap, F(SANS, 19), (86, 94, 102))
        x += 468

    d.rectangle([110, 352, 1490, 446], fill=DARK)
    rich(d, (134, 366), [("1 ÷ 5.28 ≈ ", F(SANS, 26), (168, 178, 187)),
                         ("0.19 token / 秒", F(SANSB, 33), WHITE),
                         ("　　一秒写不出五个字", F(SANS, 25), (226, 158, 128))])
    T(d, (134, 414), "瓶颈不在算力，而在存储带宽：权重比内存大三个数量级，每次解码都要把用到的专家换进来。",
      F(SANS, 17), (162, 172, 181))

    T(d, (110, 474), "四个手段，各解决一层", F(SANSB, 23), INK)
    tricks = [
        ("MXFP4 量化", "把权重压到 4 bit 微缩放浮点，先让体积进得来"),
        ("MoE 专家换入", "只读 top-k 命中的专家，其余留在盘上"),
        ("O_DIRECT", "绕过页缓存，按 1 MiB 对齐块直读，避免污染缓存"),
        ("AVX2 + 线性注意力", "在 CPU 上做 SIMD 计算，长上下文不必堆显存"),
    ]
    y = 516
    for k, v in tricks:
        d.rectangle([110, y + 9, 116, y + 31], fill=VERM)
        T(d, (136, y), k, F(SANSB, 20), INK)
        T(d, (400, y + 3), v, F(SANS, 19), (70, 78, 86))
        y += 44

    d.rectangle([110, 708, 1490, 796], fill=SOFT, outline=RULE, width=1)
    T(d, (132, 722), "一条 commit 最能说明瓶颈在哪", F(SANSB, 19), NAVY)
    T(d, (132, 754), "把每个专家的读取拆成 1 MiB 分块后，稳态解码从 5.602 降到 5.281 秒 —— 只改读盘调度，token 输出完全一致。",
      F(SANS, 17), (70, 78, 86))

    d.line([(110, 822), (1490, 822)], fill=RULE, width=1)
    T(d, (110, 838), "所以这不是「消费级硬件跑大模型」的胜利，而是把内存墙的位置量了出来：墙在带宽，不在 FLOPS。",
      F(SANSB, 20), (110, 92, 82))

    p = os.path.join(OUT, "fig_reality.png")
    img.save(p, optimize=True)
    return p


if __name__ == "__main__":
    for fn in (cover, fig_storage, fig_supply, fig_computer, fig_rank, fig_reality):
        print(fn.__name__, "->", fn())

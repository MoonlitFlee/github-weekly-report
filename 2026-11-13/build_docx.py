# -*- coding: utf-8 -*-
"""把 GitHub 周报 Markdown 构建为带图 .docx（图片真实嵌入，非占位文本）"""
import os, re
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.abspath(__file__))
MD   = os.path.join(BASE, "GitHub周报_2026-11-13.md")
OUT  = os.path.join(BASE, "GitHub周报_2026-11-13.docx")

INK    = RGBColor(0x16, 0x19, 0x1D)
GREY   = RGBColor(0x6B, 0x75, 0x7E)
VERM   = RGBColor(0xC0, 0x42, 0x1C)
NAVY   = RGBColor(0x1C, 0x3A, 0x4E)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)

SONG  = "宋体"
YAHEI = "微软雅黑"
MONOF = "Consolas"

# 图片插入锚点：在指定 "### N." 之前插入
FIGURES = {
    "2": ("assets/fig_git.png", "图表 · Git 六个 CVE 的攻击面分布。红条为可在“正常操作”路径下触发的代码执行；版本矩阵与缓解措施见页底。"),
    "3": ("assets/fig_secret.png", "图表 · 正则负责找候选、ModernBERT 负责判真假的两级管线。难点不在认出密钥，而在抑制文档占位符、测试夹具与校验和这类“长得像密钥”的东西。"),
    "4": ("assets/fig_star.png", "图表 · 拼一条星标曲线从 2,511 次请求降到 24 次；关键在于把“缩减行数”挪到“聚合之前”。"),
    "5": ("assets/fig_split.png", "图表 · 强模型五段流程、四类规格约束与三道收尾闸门。计划的写法全部围绕“最弱的可能执行者”。"),
    "6": ("assets/fig_supply.png", "图表 · 左：现代 Web 指南的 250 个特性分项与评估剪枝机制。右：Meta astryx 把 agent 纳入验收的方式。"),
    "8": ("assets/fig_exec.png", "图表 · 执行面的三份契约：ref 描述快照时刻、动作先批后记、安全扫描走闭环。"),
}
COVER_IMG = ("assets/cover.png",
             "发布封面图（16:9，可直接用作平台头图）：主标题“先算账，再动手”，三条被重新计量的账为 −98% 成本 ／ 2,511→24 请求 ／ +11.5% 验收率")


# ---------------- 底层样式工具 ----------------
def set_run(run, size=10.5, bold=False, color=INK, font=SONG):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font)


def shade(par, hexcolor):
    pPr = par._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    pPr.append(shd)


def border(par, side="left", sz=18, color="1C3A4E", space=8):
    pPr = par._p.get_or_add_pPr()
    pBdr = pPr.find(qn("w:pBdr"))
    if pBdr is None:
        pBdr = OxmlElement("w:pBdr")
        pPr.append(pBdr)
    el = OxmlElement(f"w:{side}")
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(sz))
    el.set(qn("w:space"), str(space))
    el.set(qn("w:color"), color)
    pBdr.append(el)


def para(doc, space_before=0, space_after=6, line=1.6, indent=0, align=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line
    if indent:
        pf.left_indent = Cm(indent)
    if align is not None:
        pf.alignment = align
    return p


INLINE = re.compile(r"(\*\*.+?\*\*|`[^`]+`)")

def add_inline(p, text, size=10.5, color=INK, font=SONG, base_bold=False):
    for seg in INLINE.split(text):
        if not seg:
            continue
        if seg.startswith("**") and seg.endswith("**"):
            r = p.add_run(seg[2:-2].replace("`", "")); set_run(r, size, True, color, font)
        elif seg.startswith("`") and seg.endswith("`"):
            r = p.add_run(seg[1:-1]); set_run(r, size - 0.8, base_bold, NAVY, MONOF)
        else:
            r = p.add_run(seg); set_run(r, size, base_bold, color, font)


def heading(doc, text, level=1, num=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    if level == 1:
        pf.space_before = Pt(22); pf.space_after = Pt(10)
        r = p.add_run(text); set_run(r, 16, True, INK, YAHEI)
        border(p, "bottom", 8, "16191D", 4)
    else:
        pf.space_before = Pt(16); pf.space_after = Pt(5)
        pf.keep_with_next = True
        if num:
            r = p.add_run(num + "　"); set_run(r, 15, True, VERM, YAHEI)
        r = p.add_run(text); set_run(r, 13, True, INK, YAHEI)
    return p


def caption(doc, text):
    p = para(doc, 2, 12, 1.25)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(text)
    set_run(r, 7.5, False, GREY, YAHEI)


def add_picture(doc, path, cap=None, width=14.2):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(os.path.join(BASE, path), width=Cm(width))
    if cap:
        caption(doc, cap)


def add_table(doc, rows):
    header, body = rows[0], rows[1:]
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.autofit = True
    for i, cell in enumerate(header):
        c = t.rows[0].cells[i]
        c.text = ""
        p = c.paragraphs[0]
        p.paragraph_format.space_before = Pt(3); p.paragraph_format.space_after = Pt(3)
        add_inline(p, cell, 9, INK, YAHEI, True)
        shade(p, "EDEAE3")
    for row in body:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            if i >= len(cells):
                break
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_before = Pt(3); p.paragraph_format.space_after = Pt(3)
            add_inline(p, val, 9.5, INK, SONG)

    # 表头跨页重复 + 行禁止拆分 + 整表尽量不跨页
    for idx, row in enumerate(t.rows):
        trPr = row._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        trPr.append(cant)
        if idx == 0:
            th = OxmlElement("w:tblHeader")
            trPr.append(th)
        if idx < len(t.rows) - 1:
            for cell in row.cells:
                for cp in cell.paragraphs:
                    cp.paragraph_format.keep_with_next = True
    para(doc, 4, 6, 1.0)


def add_footer(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("GitHub 开源周报 · VOL.03 · 2026-11-06　　")
    set_run(r, 7.5, False, GREY, YAHEI)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    sz = OxmlElement("w:sz"); sz.set(qn("w:val"), "16"); rPr.append(sz)
    run.append(rPr)
    fld.append(run)
    p._p.append(fld)


# ---------------- 解析并构建 ----------------
def main():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.top_margin = Cm(2.3); sec.bottom_margin = Cm(2.2)
    sec.left_margin = Cm(2.2); sec.right_margin = Cm(2.2)
    add_footer(sec)

    st = doc.styles["Normal"]
    st.font.name = SONG; st.font.size = Pt(10.5)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), SONG)

    lines = open(MD, encoding="utf-8").read().split("\n")

    # 预处理：在锚点条目之前插入图片指令
    out = []
    for ln in lines:
        m = re.match(r"^###\s+(\d+)\.\s", ln)
        if m and m.group(1) in FIGURES:
            path, cap = FIGURES[m.group(1)]
            out.append(f"![{cap}]({path})")
        out.append(ln)
    lines = out

    i = 0
    first_h1_seen = False
    cover_done = False
    in_why = False
    n = len(lines)

    while i < n:
        raw = lines[i]
        ln = raw.rstrip()
        s = ln.strip()

        if not s:
            i += 1
            continue

        # 标题
        if s.startswith("# ") and not s.startswith("## "):
            title = s[2:].strip()
            if "·" in title:
                kick, main = [x.strip() for x in title.split("·", 1)]
            else:
                kick, main = None, title
            if kick:
                p = para(doc, 70, 6, 1.1)
                r = p.add_run(" ".join(kick.upper()) if kick.isascii() else kick)
                set_run(r, 10, True, VERM, YAHEI)
            p = para(doc, 0, 10, 1.25)
            r = p.add_run(main); set_run(r, 21, True, INK, YAHEI)
            i += 1
            continue

        # 引用块（副标题）
        if s.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                t = lines[i].strip().lstrip(">").strip()
                if t:
                    buf.append(t)
                i += 1
            for b in buf:
                p = para(doc, 0, 3, 1.5)
                add_inline(p, b, 11, GREY, YAHEI)
            continue

        # 图片
        m = re.match(r"^!\[(.*?)\]\((.+?)\)$", s)
        if m:
            cap, path = m.group(1), m.group(2)
            add_picture(doc, path, cap)
            if not cover_done:
                doc.add_page_break()
                cover_done = True
            i += 1
            continue

        # 二级标题
        if s.startswith("## "):
            if not cover_done:
                add_picture(doc, COVER_IMG[0], COVER_IMG[1], 16.2)
                doc.add_page_break()
                cover_done = True
            heading(doc, s[3:].strip(), 1)
            in_why = False
            i += 1
            continue

        # 三级标题（条目）
        if s.startswith("### "):
            body = s[4:].strip()
            mm = re.match(r"^(\d+)\.\s+(.*)$", body)
            if mm:
                heading(doc, mm.group(2).strip(), 2, "%02d" % int(mm.group(1)))
            else:
                heading(doc, body, 2)
            in_why = False
            i += 1
            continue

        # 表格
        if s.startswith("|"):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c != ""):
                    rows.append(cells)
                i += 1
            if rows:
                add_table(doc, rows)
            continue

        # 分隔线 / 斜体尾注
        if s == "---":
            i += 1
            continue

        if s.startswith("*") and s.endswith("*") and not s.startswith("**"):
            p = para(doc, 10, 4, 1.5)
            r = p.add_run(s.strip("*")); set_run(r, 9, False, GREY, YAHEI)
            i += 1
            continue

        # 纯标签行
        if re.fullmatch(r"(`[^`]+`\s*)+", s):
            p = para(doc, 1, 8, 1.2)
            p.paragraph_format.keep_with_next = True
            for tok in re.findall(r"`([^`]+)`", s):
                r = p.add_run(" " + tok + " "); set_run(r, 8, False, VERM if tok not in ("供应链安全",) else GREY, YAHEI)
            i += 1
            continue

        # 无序列表
        if s.startswith("- "):
            p = para(doc, 0, 4, 1.6, 0.6)
            p.paragraph_format.first_line_indent = Cm(-0.35)
            add_inline(p, "· " + s[2:].strip())
            i += 1
            continue

        # 有序列表
        mo = re.match(r"^(\d+)\.\s+(.*)$", s)
        if mo:
            p = para(doc, 0, 4, 1.6, 0.6)
            p.paragraph_format.first_line_indent = Cm(-0.6)
            add_inline(p, f"{mo.group(1)}. " + mo.group(2))
            i += 1
            continue

        # 代码块
        if s.startswith("```"):
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                p = para(doc, 2, 1.5, 1.3)
                r = p.add_run(lines[i].rstrip())
                set_run(r, 8.5, False, NAVY, MONOF)
                i += 1
            i += 1
            continue

        # 普通段落
        body = s
        is_why = body.startswith("**值得关注的原因**")
        if is_why:
            in_why = True
        p = para(doc, 2, 7, 1.68)
        if in_why:
            shade(p, "F7F4EE")
            border(p, "left", 12, "1C3A4E", 6)
            p.paragraph_format.left_indent = Cm(0.3)
            p.paragraph_format.right_indent = Cm(0.2)
        add_inline(p, body)
        i += 1

    doc.save(OUT)
    print("saved", OUT, round(os.path.getsize(OUT) / 1024), "KB")


if __name__ == "__main__":
    main()

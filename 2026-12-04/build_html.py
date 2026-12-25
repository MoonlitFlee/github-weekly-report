# -*- coding: utf-8 -*-
"""Markdown → 排版 HTML（单文件，图片相对路径）"""
import os, re, html

BASE = os.path.dirname(os.path.abspath(__file__))
MD = os.path.join(BASE, "GitHub周报_2026-12-04.md")
OUT = os.path.join(BASE, "GitHub周报_2026-12-04.html")

CAPTION = {
    "assets/cover.png": "封面：闸门前移——把判定点搬到合并前、安装前、发布前",
    "assets/fig_hash.png": "图 1 · 对象 ID 从 40 位到 64 位。迁移本身不急，急的是那些把 40 当常量的脚本。",
    "assets/fig_review.png": "图 2 · 三档 reviewer 配置。命中概率按 1 − (1 − p)^n 递推，p = 0.6。",
    "assets/fig_vote.png": "图 3 · 投票阈值把误报换成漏报。阈值 2 是这个例子里的最优解，不是通用解。",
    "assets/fig_pvr.png": "图 4 · 报告量与分诊能力的分叉。启用率随仓库体量上升，万星以上为 36.8%。",
    "assets/fig_chain.png": "图 5 · 两起供应链事件的手法与处置顺序。清理顺序颠倒等于没清。",
}

INLINE = re.compile(r"(\*\*.+?\*\*|`[^`]+`)")


def inline(t):
    out = []
    for seg in INLINE.split(t):
        if not seg:
            continue
        if seg.startswith("**") and seg.endswith("**"):
            out.append("<strong>" + html.escape(seg[2:-2]).replace("&quot;", '"') + "</strong>")
        elif seg.startswith("`") and seg.endswith("`"):
            out.append("<code>" + html.escape(seg[1:-1]) + "</code>")
        else:
            out.append(html.escape(seg))
    return "".join(out)


def build():
    lines = open(MD, encoding="utf-8").read().split("\n")
    body, i, n = [], 0, len(lines)
    first_h2 = True

    while i < n:
        s = lines[i].strip()
        if not s:
            i += 1
            continue

        # 图片
        m = re.match(r"^!\[(.*?)\]\((.+?)\)$", s)
        if m:
            alt, path = m.group(1), m.group(2)
            cap = CAPTION.get(path, alt)
            body.append(
                f'<figure><img src="{path}" alt="{html.escape(alt)}">'
                f'<figcaption>{html.escape(cap)}</figcaption></figure>'
            )
            i += 1
            continue

        if s.startswith("# ") and not s.startswith("## "):
            title = s[2:].strip()
            body.append(f'<h1>{inline(title)}</h1>')
            i += 1
            continue

        if s.startswith("> "):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                t = lines[i].strip().lstrip(">").strip()
                if t:
                    buf.append(t)
                i += 1
            body.append('<p class="kicker">' + "<br>".join(inline(b) for b in buf) + "</p>")
            continue

        if s.startswith("## "):
            t = s[3:].strip()
            if first_h2:
                # 首章前插入封面
                cap = CAPTION["assets/cover.png"]
                body.append(
                    f'<figure class="hero"><img src="assets/cover.png" alt="封面">'
                    f'<figcaption>{html.escape(cap)}</figcaption></figure>'
                )
                body.append('<div class="toc-note">以下为正文。全部图片为自绘信息图，可直接用于公众号头图与文中配图。</div>')
                first_h2 = False
            body.append(f'<h2>{inline(t)}</h2>')
            i += 1
            continue

        if s.startswith("### "):
            m2 = re.match(r"^(\d+)\.\s+(.*)$", s[4:].strip())
            if m2:
                body.append(
                    f'<h3><span class="no">{int(m2.group(1)):02d}</span>{inline(m2.group(2).strip())}</h3>'
                )
            else:
                body.append(f"<h3>{inline(s[4:].strip())}</h3>")
            i += 1
            continue

        if s.startswith("|"):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c != ""):
                    rows.append(cells)
                i += 1
            if rows:
                th = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
                trs = []
                for r in rows[1:]:
                    tds = "".join(f"<td>{inline(c)}</td>" for c in r)
                    trs.append(f"<tr>{tds}</tr>")
                body.append(
                    '<div class="tw"><table><thead><tr>' + th + "</tr></thead><tbody>"
                    + "".join(trs) + "</tbody></table></div>"
                )
            continue

        if s == "---":
            body.append('<hr class="soft">')
            i += 1
            continue

        if s.startswith("- "):
            items = []
            while i < n and lines[i].strip().startswith("- "):
                items.append("<li>" + inline(lines[i].strip()[2:].strip()) + "</li>")
                i += 1
            body.append("<ul>" + "".join(items) + "</ul>")
            continue

        mo = re.match(r"^(\d+)\.\s+(.*)$", s)
        if mo:
            items = []
            while i < n:
                mm = re.match(r"^(\d+)\.\s+(.*)$", lines[i].strip())
                if not mm:
                    break
                items.append("<li>" + inline(mm.group(2).strip()) + "</li>")
                i += 1
            body.append("<ol>" + "".join(items) + "</ol>")
            continue

        cls = ' class="why"' if s.startswith("**为什么值得关注") else ""
        body.append(f"<p{cls}>{inline(s)}</p>")
        i += 1

    css = """
:root{
  --paper:#f3f0e9; --soft:#faf8f3; --ink:#11151a; --grey:#6b757e;
  --rule:#d6cfc2; --verm:#ba3e1c; --navy:#1c3a4e; --teal:#205c58;
}
*{box-sizing:border-box}
body{
  margin:0; background:var(--paper); color:var(--ink);
  font-family:"Source Han Serif SC","Songti SC","Microsoft YaHei",system-ui,sans-serif;
  font-size:16.5px; line-height:1.9; -webkit-font-smoothing:antialiased;
}
.wrap{max-width:960px; margin:0 auto; padding:64px 40px 96px}
h1{
  font-family:"Microsoft YaHei","PingFang SC",sans-serif;
  font-size:40px; line-height:1.28; letter-spacing:-.5px;
  margin:0 0 18px; font-weight:800;
}
h1::before{content:""; display:block; width:64px; height:6px; background:var(--verm); margin-bottom:26px}
.kicker{
  color:var(--grey); font-size:14.5px; letter-spacing:.4px; margin:0 0 10px;
  padding-bottom:26px; border-bottom:2px solid var(--ink);
}
h2{
  font-family:"Microsoft YaHei","PingFang SC",sans-serif;
  font-size:26px; font-weight:800; margin:64px 0 8px; padding-bottom:10px;
  border-bottom:2px solid var(--ink); letter-spacing:-.2px;
}
h3{
  font-family:"Microsoft YaHei","PingFang SC",sans-serif;
  font-size:20.5px; font-weight:700; margin:44px 0 12px; line-height:1.5;
  display:flex; align-items:baseline; gap:12px;
}
h3 .no{
  font-family:Consolas,monospace; font-size:15px; color:var(--verm);
  font-weight:700; letter-spacing:0; flex:none;
}
p{margin:0 0 16px; text-align:justify}
strong{font-weight:700}
code{
  font-family:Consolas,"Courier New",monospace; font-size:.9em;
  background:rgba(28,58,78,.07); color:var(--navy);
  padding:1px 5px; border-radius:3px;
}
p.why{
  background:#faf0ea; border-left:4px solid var(--verm);
  padding:14px 18px; margin:18px 0 20px; color:#3a2a22;
}
p.why strong{color:var(--verm)}
figure{margin:30px 0 34px}
figure img{width:100%; display:block; border:1px solid var(--rule); background:#fff}
figure.hero{margin:34px 0 10px}
figure.hero img{border:0}
figcaption{
  font-size:12.5px; color:var(--grey); line-height:1.7; margin-top:10px;
  font-family:"Microsoft YaHei",sans-serif;
}
.toc-note{
  font-size:12.5px; color:#95a0a9; margin:0 0 8px;
  font-family:"Microsoft YaHei",sans-serif;
}
.tw{overflow-x:auto; margin:20px 0 26px}
table{border-collapse:collapse; width:100%; font-size:14.5px; background:var(--soft)}
th,td{border:1px solid var(--rule); padding:9px 12px; text-align:left; vertical-align:top; line-height:1.65}
th{
  background:#edeae3; font-family:"Microsoft YaHei",sans-serif;
  font-weight:700; font-size:13.5px; white-space:nowrap;
}
tbody tr:nth-child(even){background:#f7f4ed}
ul,ol{margin:0 0 18px; padding-left:22px}
li{margin:6px 0; line-height:1.85}
hr.soft{border:0; border-top:1px solid var(--rule); margin:46px 0}
.wrap > p:last-child{
  margin-top:40px; padding-top:22px; border-top:1px solid var(--rule);
  font-size:14px; color:var(--grey);
}
@media (max-width:680px){
  .wrap{padding:34px 20px 60px}
  h1{font-size:29px}
  h2{font-size:21px}
  h3{font-size:17.5px}
  body{font-size:16px}
  th{white-space:normal}
}
@media print{
  body{background:#fff}
  figure img{border:0}
  h2{page-break-after:avoid}
  figure{page-break-inside:avoid}
}
"""

    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>GitHub 开源周报 VOL.07：闸门前移</title>
<style>{css}</style>
</head>
<body>
<div class="wrap">
{"".join(body)}
</div>
</body>
</html>"""
    open(OUT, "w", encoding="utf-8").write(html_doc)
    print("saved", OUT, round(os.path.getsize(OUT) / 1024), "KB")


if __name__ == "__main__":
    build()

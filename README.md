# GitHub 开源周报（GitHub Weekly Report）

每周从 GitHub Trending / GitHub Changelog / GitHub Blog 等公开来源整理的中文周报，包含 Markdown 正文、排版 HTML、带图 DOCX 与 Pillow 自绘信息图。

## 期数索引

| 期数 | 日期 | 文件 | 配图脚本 |
|---|---|---|---|
| 2026-10-16 | 2026-10-16 | `2026-10-16/GitHub_AI周榜_2026-10-16.md` / `.html` | — |
| 2026-10-23 | 2026-10-23 | `2026-10-23/GitHub_周报_2026-10-23.md` / `.html` | AI 生图（WorkBuddy） |
| 2026-10-30 | 2026-10-30 | `2026-10-30/GitHub周报_2026-10-30.md` / `.html` / `.docx` | `make_figs.py` |
| 2026-11-06 | 2026-11-06 | `2026-11-06/GitHub周报_2026-11-06.md` / `.html` / `.docx` | `make_figs.py` |
| 2026-11-13 | 2026-11-13 | `2026-11-13/GitHub周报_2026-11-13.md` / `.html` / `.docx` | `make_figs.py` |
| 2026-11-20 | 2026-11-20 | `2026-11-20/GitHub周报_2026-11-20.md` / `.html` / `.docx` | `make_figs.py` |
| 2026-11-27 | 2026-11-27 | `2026-11-27/GitHub周报_2026-11-27.md` / `.html` / `.docx` | `make_figs.py` + `build_html.py` |
| 2026-12-04 | 2026-12-04 | `2026-12-04/GitHub周报_2026-12-04.md` / `.html` / `.docx` | `make_figs.py` + `build_html.py` |

## 每期目录结构

```
2026-11-27/
├── GitHub周报_2026-11-27.md      正文（Markdown）
├── GitHub周报_2026-11-27.html    排版后的单文件 HTML
├── GitHub周报_2026-11-27.docx    带图 Word 版
├── assets/                       封面与信息图（1600×900）
├── make_figs.py                  用 Pillow 生成信息图
├── build_html.py                 可选：Markdown → HTML
└── build_docx.py                 Markdown → DOCX（图片真实嵌入）
```

## 本地重新生成

```bash
pip install -r requirements.txt
cd 2026-11-27
python make_figs.py      # 重绘配图（需要系统字体：simhei / msyh / msyhbd / consola）
python build_html.py     # 若该期有该脚本
python build_docx.py     # 生成带图 DOCX
```

脚本使用自身所在目录作为输出目录，不依赖本机绝对路径；字体路径为 `C:\Windows\Fonts`（Windows）。在 Linux/macOS 上请修改脚本顶部的 `FDIR` 为对应中文字体目录。

## 内容来源与声明

- 内容基于 GitHub 官方 Changelog / Engineering Blog / GitHub Trending 及公开仓库信息的**中文摘要与评论**，非全文转载；具体数据以原文为准。
- 2026-10-23 期的封面与插图由 WorkBuddy ImageGen 生成，图内含工具水印；其余各期信息图由 `make_figs.py` 使用 Pillow 自绘。
- 文中引用的第三方项目名称、Logo 与商标归各自所有者；图片仅用于新闻报道/评论目的。
- 周报不包含任何账号凭据、Cookie、发布配置或个人信息。

## 许可

- 代码（`*.py`）采用 [MIT License](LICENSE)。
- 周报文字与自绘配图采用 CC BY 4.0（署名：本仓库作者），转载/引用请注明来源与链接。

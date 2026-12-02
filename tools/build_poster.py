# -*- coding: utf-8 -*-
"""生成 #2453 交付物：引导海报 PDF（A4 横版单页）。

运行：python tools/build_poster.py （仓库根目录）
依赖：reportlab >= 4
"""
from pathlib import Path

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "引导海报.pdf"

pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))

W, H = landscape(A4)  # 842 x 595 pt

COLORS = [
    ("黄色", "动作", (0.98, 0.90, 0.35)),
    ("粉色", "问题或痛点", (0.99, 0.72, 0.79)),
    ("蓝色", "工具或表单", (0.55, 0.75, 0.95)),
    ("绿色", "改进点", (0.60, 0.90, 0.60)),
]
RULES = [
    "规则一 时间盒：每个环节按议程设定时限，超时由引导师喊停进入下一环节。",
    "规则二 一次一人发言：同一时刻只有一位发言者，其余成员先记录后补充。",
    "规则三 争议问题放入停车场清单：现场无法达成一致的议题记录到停车场清单，会后 2 个工作日内跟进。",
]

c = canvas.Canvas(str(OUT), pagesize=landscape(A4))
c.setTitle("SOP 萃取工作坊引导海报")
c.setAuthor("SOP Workshop Kit")

# 标题
c.setFillColorRGB(0.12, 0.12, 0.12)
c.setFont("STSong-Light", 26)
c.drawCentredString(W / 2, H - 20 * mm, "SOP 萃取工作坊 · 引导海报（A4 打印页）")
c.setFont("STSong-Light", 12)
c.drawCentredString(W / 2, H - 30 * mm, "便利贴颜色约定 4 项 + 工作坊通用规则 3 条 · 适用于会员空间平台三场 SOP 萃取工作坊")

# 颜色区（4 色块，色名印在色块旁保证灰度打印可辨）
y0 = H - 90 * mm
c.setFont("STSong-Light", 16)
c.drawString(30 * mm, y0 + 18 * mm, "一、便利贴颜色约定")
bw, bh = 52 * mm, 30 * mm
for i, (name, meaning, rgb) in enumerate(COLORS):
    x = 30 * mm + i * (bw + 6 * mm)
    c.setFillColorRGB(*rgb)
    c.rect(x, y0 - bh, bw, bh, stroke=0, fill=1)
    c.setFillColorRGB(0, 0, 0)
    c.setFont("STSong-Light", 15)
    c.drawString(x + 4 * mm, y0 - bh + 17 * mm, name)  # 色名印在色块旁（块内）
    c.setFont("STSong-Light", 12)
    c.drawString(x + 4 * mm, y0 - bh + 6 * mm, "= " + meaning)
    c.setFont("STSong-Light", 10)
    c.drawString(x, y0 - bh - 5 * mm, f"（{name}便利贴）")  # 块外也印色名，灰度打印仍可辨

# 规则区
y1 = y0 - bh - 22 * mm
c.setFillColorRGB(0.12, 0.12, 0.12)
c.setFont("STSong-Light", 16)
c.drawString(30 * mm, y1, "二、工作坊通用规则")
c.setFont("STSong-Light", 12)
yy = y1 - 10 * mm
for r in RULES:
    c.drawString(30 * mm, yy, r)
    yy -= 8 * mm

# 底部提示
c.setFont("STSong-Light", 10)
c.setFillColorRGB(0.35, 0.35, 0.35)
c.drawString(30 * mm, 14 * mm, "打印建议：A4 横向、彩色优先；黑白打印时以色名文字为准（每张便利贴书写后左上角标注颜色名）。")
c.drawString(30 * mm, 9 * mm, "会后 2 个工作日内完成电子化，由参会岗位代表逐张确认。产出格式见 sop_card_template.csv（8 列）。")

c.showPage()
c.save()
print("written:", OUT)

# -*- coding: utf-8 -*-
"""生成 SOP 卡片模板 PDF 与示范卡 PDF（A4 一页，platypus 标准表格，自动行高折行）。

运行：python tools/build_template_pdf.py （仓库根目录）
依赖：reportlab >= 4
"""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))

TITLE_S = ParagraphStyle("t", fontName="STSong-Light", fontSize=15, leading=20, alignment=1)
SUB_S = ParagraphStyle("s", fontName="STSong-Light", fontSize=7.5, leading=10, alignment=1, textColor=colors.Color(0.3, 0.3, 0.3))
H_S = ParagraphStyle("h", fontName="STSong-Light", fontSize=10, leading=14, spaceBefore=4, spaceAfter=2)
CELL_S = ParagraphStyle("c", fontName="STSong-Light", fontSize=7.5, leading=9.5)
CELL_B = ParagraphStyle("cb", fontName="STSong-Light", fontSize=7.5, leading=9.5)
FOOT_S = ParagraphStyle("f", fontName="STSong-Light", fontSize=8.5, leading=12)

FIELDS = [
    ("1", "SOP 名称", "一句话动词短语，写清\u201c做什么\u201d"),
    ("2", "编号规则", "格式 SOP-&lt;域&gt;-&lt;三位序号&gt;，域前缀由工作坊统一约定（示例：SOP-会员-001）"),
    ("3", "目的", "该 SOP 解决什么问题、达成什么结果"),
    ("4", "适用场景与触发条件", "什么情况下启动本 SOP（触发词/事件）"),
    ("5", "参与岗位（RACI）", "执行 R / 负责 A / 协作 C / 知会 I；A 必须有且仅有一个"),
    ("6", "前置条件", "执行前必须就绪的资源/信息/权限"),
    ("7", "步骤", "不超过 12 步，每步写动作、执行岗位、所用工具、产出物、时限"),
    ("8", "检查清单", "完成前逐项打勾的核对项"),
    ("9", "例外与升级路径", "异常情况怎么办、升级给谁"),
    ("10", "常见错误", "历史踩坑记录，防复发"),
    ("11", "相关表单", "本卡引用的表单/台账名称"),
    ("12", "版本号", "v主.次，内容变更时递增"),
    ("13", "内容负责人岗位", "对本卡内容有效性负责的岗位（岗位名，非人名）"),
]

STEPS = [
    ("1", "接待并确认访客身份与被访企业", "R:前台；A:会员经理；I:被访企业对接人", "访客登记表", "登记完成记录", "5 分钟内"),
    ("2", "电话确认被访企业对接人可接待", "R:前台；A:前台；I:被访企业对接人", "内线电话", "确认结果记录", "3 分钟内"),
    ("3", "开通访客门禁权限并发放访客牌", "R:运营；A:会员经理；C:前台", "门禁后台", "访客权限生效", "5 分钟内"),
    ("4", "引导访客至被访企业或洽谈区", "R:前台；A:前台", "楼层导览图", "到位确认", "5 分钟内"),
    ("5", "会谈结束后回收访客牌并注销权限", "R:运营；A:会员经理", "门禁后台", "权限注销记录", "当场"),
    ("6", "登记台账归档并通知被访企业", "R:前台；A:会员经理；I:运营", "访客登记表", "归档记录", "当日下班前"),
]

SAMPLE_FIELDS = [
    ("SOP 名称", "会员企业访客临时到访接待"),
    ("编号规则", "SOP-会员-001"),
    ("目的", "让任何岗位在前台遇到访客时按同一动线接待，不漏登记、不漏通知"),
    ("适用场景与触发条件", "有未预约访客到访会员企业，或会员企业预约访客即将到达"),
    ("参与岗位（RACI）", "R:前台；A:会员经理；C:运营；I:被访企业对接人（A 有且仅有一个 = 会员经理）"),
    ("前置条件", "前台有访客登记表；被访企业对接人在档；门禁访客权限可临时开通"),
    ("步骤", "共 6 步，见步骤表（≤12 步，每步含动作/执行岗位/所用工具/产出物/时限）"),
    ("检查清单", "登记表已填 / 对接人已确认 / 访客牌已回收 / 权限已注销 / 台账已归档"),
    ("例外与升级路径", "访客身份无法核实 → 礼貌婉拒来访并登记台账留痕；对接人失联 10 分钟 → 前台先引导至洽谈区并升级会员经理；权限开通失败 → 改用纸质访客证并登记台账；被访企业无人接待 → 访客留在洽谈区并升级会员经理；访客牌遗失 → 台账登记并当日补办注销；台账系统不可用 → 纸质登记并于次日补录"),
    ("常见错误", "忘记回收访客牌导致门禁权限滞留；登记表漏填车牌；引导错楼层后未回告前台"),
    ("相关表单", "访客登记表、访客牌借用台账"),
    ("版本号", "v1.0"),
    ("内容负责人岗位", "会员经理"),
]

STEP_HEADERS = ["step_no", "action 动作", "role 执行岗位", "tool 所用工具", "output 产出物", "time_limit 时限"]
STEP_WIDTHS = [14 * mm, 58 * mm, 36 * mm, 26 * mm, 26 * mm, 18 * mm]

GRID_STYLE = TableStyle([
    ("GRID", (0, 0), (-1, -1), 0.5, colors.Color(0.45, 0.45, 0.45)),
    ("BACKGROUND", (0, 0), (-1, 0), colors.Color(0.92, 0.92, 0.92)),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 3),
    ("RIGHTPADDING", (0, 0), (-1, -1), 3),
    ("TOPPADDING", (0, 0), (-1, -1), 2),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
])


def P(text, style=CELL_S):
    return Paragraph(str(text), style)


def build_template_pdf():
    doc = SimpleDocTemplate(
        str(DOCS / "SOP卡片模板.pdf"), pagesize=A4,
        leftMargin=12 * mm, rightMargin=12 * mm, topMargin=12 * mm, bottomMargin=12 * mm,
        title="通用SOP卡片模板", author="SOP Workshop Kit",
    )
    story = [
        Paragraph("通用 SOP 卡片模板（A4 一页 · 13 字段）", TITLE_S),
        Paragraph("会员空间平台 SOP 萃取工作坊统一产出格式 · 步骤 ≤12 步，每步含动作/执行岗位/所用工具/产出物/时限 · 全部示例均为虚构", SUB_S),
        Spacer(1, 3 * mm),
        Paragraph("一、卡片头字段（13 个，全部必填）", H_S),
        Table([[P("#", CELL_B), P("字段名", CELL_B), P("填写说明", CELL_B)]] +
              [[P(n), P(f), P(d)] for n, f, d in FIELDS],
              colWidths=[10 * mm, 42 * mm, 136 * mm], style=GRID_STYLE, repeatRows=1),
        Spacer(1, 4 * mm),
        Paragraph("二、步骤表（每步 5 要素；超过 12 步拆分为两张卡，禁止截断）", H_S),
        Table([[P(h, CELL_B) for h in STEP_HEADERS]] +
              [[P(s[0]), P(s[1]), P(s[2]), P(s[3]), P(s[4]), P(s[5])] for s in STEPS],
              colWidths=STEP_WIDTHS, style=GRID_STYLE, repeatRows=1),
        Spacer(1, 5 * mm),
        Paragraph("三、便利贴颜色约定：黄色=动作；粉色=问题或痛点；蓝色=工具或表单；绿色=改进点。", FOOT_S),
        Paragraph("四、工作坊通用规则：时间盒；一次一人发言；争议问题放入停车场清单（会后 2 个工作日内跟进）。", FOOT_S),
        Paragraph("五、会后整理：会后 2 个工作日内完成电子化（Markdown + CSV 8 列），由参会岗位代表逐张确认，导入知识库与 SOP 工作台。", FOOT_S),
    ]
    doc.build(story)
    print("written:", DOCS / "SOP卡片模板.pdf")


def build_sample_pdf():
    doc = SimpleDocTemplate(
        str(DOCS / "示范卡_SOP-会员-001_访客临时到访接待.pdf"), pagesize=A4,
        leftMargin=12 * mm, rightMargin=12 * mm, topMargin=12 * mm, bottomMargin=12 * mm,
        title="示范卡片SOP-会员-001", author="SOP Workshop Kit",
    )
    story = [
        Paragraph("示范卡片：会员企业访客临时到访接待（SOP-会员-001 · 虚构内容）", TITLE_S),
        Paragraph("按《通用 SOP 卡片模板》逐字段填写 · 全部内容为虚构测试数据，不含真实个人信息或企业信息", SUB_S),
        Spacer(1, 3 * mm),
        Paragraph("一、卡片字段（虚构填写）", H_S),
        Table([[P("字段", CELL_B), P("内容（虚构）", CELL_B)]] +
              [[P(k), P(v)] for k, v in SAMPLE_FIELDS],
              colWidths=[40 * mm, 148 * mm], style=GRID_STYLE, repeatRows=1),
        Spacer(1, 4 * mm),
        Paragraph("二、步骤表", H_S),
        Table([[P(h, CELL_B) for h in STEP_HEADERS]] +
              [[P(s[0]), P(s[1]), P(s[2]), P(s[3]), P(s[4]), P(s[5])] for s in STEPS],
              colWidths=STEP_WIDTHS, style=GRID_STYLE, repeatRows=1),
        Spacer(1, 5 * mm),
        Paragraph("CSV 转录：本卡已按 8 列结构化格式转录为 sop_card_sample.csv（6 行示例行），可直接导入知识库与 SOP 工作台。", FOOT_S),
    ]
    doc.build(story)
    print("written:", DOCS / "示范卡_SOP-会员-001_访客临时到访接待.pdf")


if __name__ == "__main__":
    build_template_pdf()
    build_sample_pdf()

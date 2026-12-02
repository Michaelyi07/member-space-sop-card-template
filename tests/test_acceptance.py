# -*- coding: utf-8 -*-
"""验收标准自动化测试（pytest）。

运行：python -m pytest tests/ -v   （仓库根目录）
每条 AC 逐条映射为测试；全部断言直读交付物本体（PDF/CSV/Markdown），不依赖 README 声称。
"""
import csv
import re
import sys
from pathlib import Path

import pytest
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

CSV_HEADER = ["sop_code", "step_no", "action", "role", "tool", "output", "time_limit", "exception"]
REQUIRED_FIELDS_13 = ["SOP 名称", "编号规则", "目的", "适用场景与触发条件", "参与岗位", "前置条件", "步骤",
                      "检查清单", "例外与升级路径", "常见错误", "相关表单", "版本号", "内容负责人岗位"]
COLORS = ["黄色", "粉色", "蓝色", "绿色"]
RULES = ["时间盒", "一次一人发言", "争议问题放入停车场清单"]


def read_csv_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))


# ================= AC1 卡片模板 >=12 字段；步骤 <=12；每步含五要素 =================

def test_ac1a_card_fields_at_least_12():
    text = (DOCS / "SOP卡片模板.md").read_text(encoding="utf-8")
    sec = text.split("## 卡片头字段")[1].split("## 步骤表")[0]
    nums = re.findall(r"^\| (\d+) \|", sec, re.M)
    assert len(nums) >= 12 and all(int(n) == i + 1 for i, n in enumerate(nums)), f"字段数={len(nums)}"


def test_ac1a2_card_has_exactly_13_fields():
    text = (DOCS / "SOP卡片模板.md").read_text(encoding="utf-8")
    sec = text.split("## 卡片头字段")[1].split("## 步骤表")[0]
    assert len(re.findall(r"^\| \d+ \|", sec, re.M)) == 13


def test_ac1a3_step_columns_named_verbatim():
    text = (DOCS / "SOP卡片模板.md").read_text(encoding="utf-8")
    for k in ["action（动作）", "role（执行岗位）", "tool（所用工具）", "output（产出物）", "time_limit（时限）"]:
        assert k in text, f"缺五要素列名: {k}"


def test_ac1b_sample_steps_within_12_and_complete():
    sample = (DOCS / "示范卡_SOP-会员-001_访客临时到访接待.md").read_text(encoding="utf-8")
    sec = sample.split("## 步骤表")[1]
    rows = re.findall(r"^\| (\d+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$", sec, re.M)
    assert 0 < len(rows) <= 12
    assert [int(r[0]) for r in rows] == list(range(1, len(rows) + 1))
    for _, action, role, tool, output, tlimit in rows:
        assert all(c.strip() for c in (action, role, tool, output, tlimit)), "步骤五要素存在空值"


# ================= AC2 CSV 恰 8 列且表头逐字 =================

def test_ac2a_template_csv_header_exact():
    rows = read_csv_rows(DOCS / "sop_card_template.csv")
    assert len(rows[0]) == 8
    assert rows[0] == CSV_HEADER


def test_ac2b_comma_cell_still_8_columns_after_reparse():
    rows = read_csv_rows(DOCS / "sop_card_sample.csv")
    assert all(len(r) == 8 for r in rows)


# ================= AC3 海报 1 页、4 色约定、3 规则 =================

@pytest.fixture(scope="module")
def poster_text():
    reader = PdfReader(str(DOCS / "引导海报.pdf"))
    assert len(reader.pages) == 1
    w, h = float(reader.pages[0].mediabox.width), float(reader.pages[0].mediabox.height)
    assert abs(w - 842) <= 2 and abs(h - 595) <= 2, f"A4 横版尺寸异常: {w}x{h}"
    return reader.pages[0].extract_text()


@pytest.mark.parametrize("color", COLORS)
def test_ac3b_poster_colors(poster_text, color):
    assert color in poster_text


@pytest.mark.parametrize("rule", RULES)
def test_ac3c_poster_rules(poster_text, rule):
    assert rule in poster_text


# ================= AC4 示范卡填全（虚构）并转录 CSV =================

def test_ac4a_sample_card_all_13_fields_nonempty():
    sample = (DOCS / "示范卡_SOP-会员-001_访客临时到访接待.md").read_text(encoding="utf-8")
    pairs = dict(re.findall(r"^\| ([^|]+) \| ([^|]+) \|$", sample, re.M))
    for f in REQUIRED_FIELDS_13:
        key = next((k for k in pairs if k.strip().startswith(f)), None)
        assert key is not None, f"缺字段: {f}"
        assert pairs[key].strip(), f"字段空值: {f}"


def test_ac4b_sample_marked_fictional():
    sample = (DOCS / "示范卡_SOP-会员-001_访客临时到访接待.md").read_text(encoding="utf-8")
    assert "虚构" in sample and "SOP-会员-001" in sample


def test_ac4c_sample_csv_rows_consistent():
    rows = read_csv_rows(DOCS / "sop_card_sample.csv")
    data = rows[1:]
    assert len(data) >= 3
    assert {r[0] for r in data} == {"SOP-会员-001"}
    sample = (DOCS / "示范卡_SOP-会员-001_访客临时到访接待.md").read_text(encoding="utf-8")
    md_steps = len(re.findall(r"^\| \d+ \|", sample.split("## 步骤表")[1], re.M))
    assert len(data) == md_steps


def test_ac4d_no_real_entity_names():
    """诚信闸：交付物不得出现真实企业/个人信息形态。黑名单=常见真实人名与企业命名形态。"""
    blobs = " ".join(p.read_text(encoding="utf-8") for p in DOCS.glob("*.md"))
    real_name_patterns = ["张伟", "王芳", "李娜", "刘强", "陈明", "张三丰", "某某科技有限公司"]
    for bad in real_name_patterns:
        assert bad not in blobs, f"疑似真实实体名: {bad}"
    # 全部岗位/角色必须是通用职能名（订单范围内岗位），非具体人名
    assert "前台" in blobs and "会员经理" in blobs

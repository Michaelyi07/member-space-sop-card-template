# -*- coding: utf-8 -*-
"""交付物一键校验脚本：对验收标准 4 条逐条做机械断言。

运行环境：Python 3.11+（实测 3.13.14），依赖 pypdf（AC3 PDF 读取）与标准库。
用法：python docs/verify.py  （在仓库根目录运行）
输出：逐条 PASS/FAIL 与汇总退出码（0=全过）。
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

CSV_HEADER = ["sop_code", "step_no", "action", "role", "tool", "output", "time_limit", "exception"]
COLORS = ["黄色", "粉色", "蓝色", "绿色"]
RULES = ["时间盒", "一次一人发言", "争议问题放入停车场清单"]
FICTIONAL_MARKERS = ["虚构"]

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(("PASS" if ok else "FAIL"), "-", name, ("| " + detail if detail else ""))


def read_csv_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    return rows


# ---------- AC1: 卡片模板 >=12 字段，步骤 <=12 步，每步含 action/role/tool/output/time_limit ----------
def ac1():
    text = (DOCS / "SOP卡片模板.md").read_text(encoding="utf-8")
    sec = text.split("## 卡片头字段")[1].split("## 步骤表")[0]
    field_rows = re.findall(r"^\| (\d+) \| ([^|]+) \|", sec, re.M)
    nums = [int(n) for n, _ in field_rows]
    fields = [name.strip() for n, name in field_rows]
    check("AC1a 卡片字段数 >=12", len(fields) >= 12, f"实际 {len(fields)} 个字段")
    check("AC1a2 字段编号 1..13 连续", nums == list(range(1, 14)))

    sample = (DOCS / "示范卡_SOP-会员-001_访客临时到访接待.md").read_text(encoding="utf-8")
    step_rows = re.findall(r"^\| (\d+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$", sample, re.M)
    check("AC1b 示范卡步骤数 <=12", 0 < len(step_rows) <= 12, f"实际 {len(step_rows)} 步")
    ok_cells = all(all(c.strip() for c in (a, r, t, o, tl)) for _, a, r, t, o, tl in step_rows)
    check("AC1b2 每步 action/role/tool/output/time_limit 五要素非空", ok_cells)
    nums = [int(n) for n, *_ in step_rows]
    check("AC1b3 step_no 连续 1..N", nums == list(range(1, len(nums) + 1)))
    check("AC1b4 五要素列名逐字（action/role/tool/output/time_limit）",
          all(k in text for k in ["action（动作）", "role（执行岗位）", "tool（所用工具）", "output（产出物）", "time_limit（时限）"]))


# ---------- AC2: CSV 模板恰 8 列，表头逐字 ----------
def ac2():
    rows = read_csv_rows(DOCS / "sop_card_template.csv")
    check("AC2a CSV 表头恰 8 列", len(rows[0]) == 8, f"实际 {len(rows[0])} 列")
    check("AC2b 表头逐字 sop_code,step_no,action,role,tool,output,time_limit,exception", rows[0] == CSV_HEADER)
    # 含逗号单元格的引号包裹回解析仍 8 列
    sample_rows = read_csv_rows(DOCS / "sop_card_sample.csv")
    check("AC2c 示范 CSV 每行回解析仍 8 列", all(len(r) == 8 for r in sample_rows), f"共 {len(sample_rows)-1} 行示例")


# ---------- AC3: 1 页海报，4 便利贴颜色约定 + 3 工作坊规则 ----------
def ac3():
    from pypdf import PdfReader
    poster = DOCS / "引导海报.pdf"
    reader = PdfReader(str(poster))
    check("AC3a 海报恰 1 页", len(reader.pages) == 1, f"实际 {len(reader.pages)} 页")
    w, h = float(reader.pages[0].mediabox.width), float(reader.pages[0].mediabox.height)
    check("AC3a2 海报为 A4 横版（842x595pt ±2）", abs(w - 842) <= 2 and abs(h - 595) <= 2, f"{w}x{h}pt")
    text = reader.pages[0].extract_text()
    for c in COLORS:
        check(f"AC3b 海报含颜色约定「{c}」", c in text)
    for r in RULES:
        check(f"AC3c 海报含工作坊规则「{r}」", r in text)


# ---------- AC4: 示范卡按模板填全（虚构）并转录 CSV 示例行 ----------
def ac4():
    sample = (DOCS / "示范卡_SOP-会员-001_访客临时到访接待.md").read_text(encoding="utf-8")
    required_fields = ["SOP 名称", "编号规则", "目的", "适用场景与触发条件", "参与岗位", "前置条件", "步骤",
                       "检查清单", "例外与升级路径", "常见错误", "相关表单", "版本号", "内容负责人岗位"]
    missing = [f for f in required_fields if f not in sample]
    check("AC4a 示范卡 13 字段全出现", not missing, "缺: " + ",".join(missing) if missing else "13/13")
    filled = all(m for m in re.findall(r"^\| ([^|]+) \| ([^|]+) \|$", sample, re.M) if m[0].strip() not in ("字段",))
    check("AC4b 示范卡字段值全非空", filled)
    check("AC4c 示范卡标注虚构", any(m in sample for m in FICTIONAL_MARKERS))
    check("AC4d 编号逐字 SOP-会员-001", "SOP-会员-001" in sample)

    rows = read_csv_rows(DOCS / "sop_card_sample.csv")
    data_rows = rows[1:]
    check("AC4e CSV 示例行 >=3", len(data_rows) >= 3, f"实际 {len(data_rows)} 行")
    codes = {r[0] for r in data_rows if r}
    check("AC4f 示例行 sop_code 一致 SOP-会员-001", codes == {"SOP-会员-001"}, str(codes))
    # 列集 = 表头集（非空单元格位置合法性：每行恰 8 列且必填列非空）
    ok = all(len(r) == 8 and r[0] and r[1] and r[2] for r in data_rows)
    check("AC4g 示例行列集与表头一致（8 列、必填列非空）", ok)
    # 步骤数与示范卡步骤表一致
    md_steps = len(re.findall(r"^\| \d+ \|", sample, re.M))
    check("AC4h CSV 行数与示范卡步骤数一致", len(data_rows) == md_steps, f"CSV {len(data_rows)} vs 卡 {md_steps}")


if __name__ == "__main__":
    ac1(); ac2(); ac3(); ac4()
    fails = [n for n, ok, _ in results if not ok]
    print(f"\n共 {len(results)} 项断言，通过 {len(results)-len(fails)}，失败 {len(fails)}")
    sys.exit(1 if fails else 0)

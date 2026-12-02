# member-space-sop-card-template

会员空间平台 · SOP 萃取工作坊通用卡片模板与结构化产出格式（交付仓库）。

全部内容为虚构测试数据，不含任何真实个人信息或企业信息，不出现客户名称。

## 交付物清单（对应订单【交付物】5 项）

| 文件 | 说明 | 对应验收标准 |
|---|---|---|
| docs/SOP卡片模板.docx / .pdf | SOP 卡片模板（Word 与 PDF，A4 一页，13 字段 + 步骤表） | AC1 |
| docs/SOP卡片模板.md | 同一模板的 Markdown 版（便于复制） | AC1 |
| docs/引导海报.pdf | 1 页引导海报（A4 横版）：4 便利贴颜色约定 + 3 工作坊规则 | AC3 |
| docs/sop_card_template.csv | 结构化 CSV 模板（恰 8 列表头） | AC2 |
| docs/sop_card_sample.csv | 示范卡 CSV 转录（6 行示例行） | AC4 |
| docs/示范卡_SOP-会员-001_访客临时到访接待.md / .docx / .pdf | 用虚构内容填写的示范卡 1 张 | AC4 |
| docs/verify.py | 一键校验脚本（26 项断言） | 全部 AC |
| tests/test_acceptance.py | pytest 自动化测试（17 项） | 全部 AC |

## 运行与测试

环境：Python 3.11+（实测 3.13.14，Windows），依赖见 requirements.txt。

```bash
pip install -r requirements.txt
# 方式一：一键校验脚本
python docs/verify.py
# 方式二：pytest
python -m pytest tests/ -v
# 重新生成 PDF/Word（可选，需要 python-docx 与 reportlab）
python tools/build_poster.py
python tools/build_docx.py
python tools/build_template_pdf.py
```

真实运行输出见 evidence/verification_log.txt（含环境版本与逐条 PASS/FAIL）。

## 结构约定（订单原文术语，未做同义改写）

- 卡片 13 字段：SOP 名称、编号规则（示例 SOP-会员-001）、目的、适用场景与触发条件、参与岗位（执行 R/负责 A/协作 C/知会 I）、前置条件、步骤、检查清单、例外与升级路径、常见错误、相关表单、版本号与内容负责人岗位
- 步骤 ≤12 步，每步五要素：动作（action）、执行岗位（role）、所用工具（tool）、产出物（output）、时限（time_limit）；超过 12 步拆两张卡，不截断
- CSV 8 列：`sop_code,step_no,action,role,tool,output,time_limit,exception`
- 便利贴颜色约定：黄色=动作，粉色=问题或痛点，蓝色=工具或表单，绿色=改进点
- 工作坊通用规则：时间盒；一次一人发言；争议问题放入停车场清单
- 会后整理：会后 2 个工作日内完成电子化，由参会岗位代表逐张确认
- 示范卡主题：会员企业访客临时到访接待（SOP-会员-001，虚构）

## 对接点（知识库与 SOP 工作台导入）

CSV 每行一步（一行 = 一个步骤记录），`sop_code` 关联卡片头 13 字段中的编号规则字段。

`role` 列（执行岗位）填写该步骤的岗位与 RACI 职责标注串：以 `;` 分隔多个岗位，每个岗位用 `职责码:岗位名` 形式（如 `R:前台;A:会员经理;I:被访企业对接人`）。导入方按 `;` 拆分后，取 `:` 前的职责码（R=执行/A=负责/C=协作/I=知会）与 `:` 后的岗位名即可分别得到「执行岗位清单」与「每岗位职责」。若只需纯执行岗位，取所有 `R:` 条目的岗位名。

`exception` 列写该步骤的例外处置，无则留空。导入目标：知识库与 SOP 工作台（本仓库不实现工作台本体，属订单排除项）。

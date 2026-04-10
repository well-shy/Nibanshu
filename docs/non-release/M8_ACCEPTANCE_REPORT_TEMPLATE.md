# 泥板书 Nibanshu：M8 验收报告模板（填写版）

用途：用于一次性验收记录，支持归档与复验追踪。  
参考：**[docs/non-release/M8_ACCEPTANCE_NOTES.md](M8_ACCEPTANCE_NOTES.md)**、**[docs/non-release/M8_FINAL_ACCEPTANCE_5MIN.md](M8_FINAL_ACCEPTANCE_5MIN.md)**  
导航：仓库根 **[docs/project-management/README.md](../project-management/README.md)**（文首含导读）；Phase1 总导航 **[README_PHASE1.md](../../README_PHASE1.md)**（验收层见「§4」）；运维脚本 **[scripts/README.md](../../scripts/README.md)**。

---

## 0. 基础信息

- 验收日期：`YYYY-MM-DD`
- 验收人：`<name>`
- 环境：`local / test / staging / prod`
- 服务地址：`http://...`
- 代码版本（可选）：`<commit/tag>`

---

## 1. 自动化检查结果

### 1.1 只读快速检查（Step 1）

- 执行命令：
  - `powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 -HealthFirst -Strict -Include "商业位公开配置,商业位管理员配置" -SummaryOnly`
- 结果：`通过 / 失败`
- 关键输出摘要：
  - `商业位公开配置: OK/FAIL`
  - `商业位管理员配置: OK/FAIL`
- 报告路径（可选）：`reports/...`

### 1.2 写入回滚检查（Step 2）

- 执行命令：
  - `powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 -HealthFirst -Strict -Include "商业位" -EnableMonetizationWriteCheck -SummaryOnly`
- 结果：`通过 / 失败`
- 关键输出摘要：
  - `商业位写入回滚: OK/FAIL`
- 报告路径（可选）：`reports/...`

---

## 2. 人工页面检查结果（Step 3）

检查页面：`/`、`/article_detail`、`/article_author`、`/admin`

- 页面无真实广告投放：`通过 / 失败`
- 占位不破坏正文主路径：`通过 / 失败`
- 后台商业位配置可读取与编辑：`通过 / 失败`
- 防误投脚本阻断提示可见（如有触发场景）：`通过 / 失败 / 不适用`

截图或录屏说明（可选）：
- `截图1：...`
- `截图2：...`

---

## 3. 回滚演练记录

- 演练步骤执行情况：`完成 / 未完成`
- 目标槽位：`<slot_key>`
- 切换为 enabled=true 后状态：`正常 / 异常`
- 回滚到 enabled=false 后状态：`正常 / 异常`
- 结论：`通过 / 失败`

---

## 4. 问题与修复建议（如有）

- 问题1：
  - 现象：
  - 影响范围：
  - 建议修复：
- 问题2：
  - 现象：
  - 影响范围：
  - 建议修复：

---

## 5. 最终结论（Go/No-Go）

- 最终结论：`GO / NO-GO`
- 判定依据：
  - [ ] Step 1 通过
  - [ ] Step 2 通过
  - [ ] Step 3 通过
  - [ ] 与 **[docs/project-management/phase/PHASE1_ACCEPTANCE_CHECKLIST.md](../project-management/phase/PHASE1_ACCEPTANCE_CHECKLIST.md)** 的 M8 项一致

若为 NO-GO，请补充复验计划：
- 责任人：
- 修复截止时间：
- 复验时间：

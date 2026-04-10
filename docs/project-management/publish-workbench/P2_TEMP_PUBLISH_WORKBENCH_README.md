# P2-Temp-01 发布工作台文档总入口

用于统一查看“计划 -> 实施 -> 验收 -> 联调 -> 缺陷 -> 留痕”全链路文档。

---

## 1) 计划与任务

- 总计划：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_PLAN.md`
- 完成说明：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_COMPLETION_NOTE.md`
- 变更清单：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_CHANGELOG.md`
- 上线门禁：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_RELEASE_GATE.md`
- Phase2 任务板入口：`docs/project-management/phase/PHASE2_EXECUTION_TASKBOARD.md`（P2-Temp-01）

---

## 2) 分阶段验收

- Iteration A：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_ITERATION_A_CHECKLIST.md`（文首含与 B/C、全站联动的分工说明；**A6** 已兼容发布后双路径）
- Iteration B：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_ITERATION_B_CHECKLIST.md`（**当前以「一、手填」为准**；「二、历史」为建议能力归档）
- Iteration C：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_ITERATION_C_CHECKLIST.md`（文首含预览字段与 A/B 分工；预览内容以当前模板为准）

---

## 3) 联调执行

- 快速联调顺序（20~30 分钟）：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_QUICK_RUNBOOK.md`
- Round-1 执行记录：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_ROUND1_EXECUTION_RECORD.md`

---

## 4) 缺陷管理

- 缺陷分级模板：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_DEFECT_TRIAGE_TEMPLATE.md`
- 首轮缺陷台账：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_DEFECT_LOG_2026-04-08.md`

---

## 5) 报告与留痕入口

- 日报样例：`docs/project-management/reports/DAILY_STATUS_2026-04-08.md`
- 周报样例：`docs/project-management/reports/WEEKLY_STATUS_2026-04-14.md`
- Phase2 周报样例：`docs/project-management/reports/WEEKLY_STATUS_PHASE2_2026-04-14.md`
- 模板总入口：`docs/project-management/reports/REPORTING_TEMPLATES.md`
- 最小回归命令：`docs/project-management/reports/MINIMAL_REGRESSION_CHECKLIST.md`

---

## 6) 原则与评审入口

- UI/UX 设计原则：`docs/project-management/ux/UI_UX_PRINCIPLES.md`
- UX 评审清单：`docs/project-management/ux/UX_REVIEW_CHECKLIST.md`（含发布工作台专项）

---

## 7) 推荐执行顺序（最短闭环）

1. 先读 `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_PLAN.md`
2. 按 `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_QUICK_RUNBOOK.md` 跑一轮
3. 发现问题填 `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_DEFECT_LOG_2026-04-08.md`
4. 按 `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_DEFECT_TRIAGE_TEMPLATE.md` 分级并排优先级
5. 修复后回到 A/B/C 清单对应回归
6. 在日报/周报更新结论与阻断项

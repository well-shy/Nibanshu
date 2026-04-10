# P2-Temp-01 发布工作台改造变更清单

日期：2026-04-08  
范围：发布工作台功能实现 + 文档与执行闭环

---

## 1) 代码改动

- `templates/publish.html`
  - Iteration A：自动保存、草稿恢复、离开保护、统一校验反馈、移动端底部操作栏、键盘避让
  - Iteration B：曾含摘要/SEO/分类/标签建议生成与采纳；**2026-04-09 起**收敛为多行摘要与手填（弱建议入口移除，见 §8 与完成说明）
  - Iteration C：编辑/预览切换、预览样式增强、发布成功双路径

---

## 2) 计划与任务文档

- `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_PLAN.md`
- `docs/project-management/phase/PHASE2_EXECUTION_TASKBOARD.md`

---

## 3) 验收与联调文档

- `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_ITERATION_A_CHECKLIST.md`
- `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_ITERATION_B_CHECKLIST.md`
- `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_ITERATION_C_CHECKLIST.md`
- `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_QUICK_RUNBOOK.md`

---

## 4) 缺陷与执行记录

- `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_DEFECT_TRIAGE_TEMPLATE.md`
- `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_DEFECT_LOG_2026-04-08.md`
- `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_ROUND1_EXECUTION_RECORD.md`

---

## 5) 总入口与完成说明

- `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_README.md`
- `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_COMPLETION_NOTE.md`
- `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_CHANGELOG.md`

---

## 6) 导航与报告联动更新

- `docs/project-management/README.md`
- `README_PHASE1.md`
- `docs/project-management/reports/REPORTING_TEMPLATES.md`
- `docs/project-management/reports/MINIMAL_REGRESSION_CHECKLIST.md`
- `docs/project-management/reports/DAILY_STATUS_2026-04-08.md`
- `docs/project-management/reports/WEEKLY_STATUS_2026-04-14.md`
- `docs/project-management/reports/WEEKLY_STATUS_PHASE2_2026-04-14.md`

---

## 7) 回溯建议

- 功能回归：优先使用 `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_QUICK_RUNBOOK.md`
- 缺陷处理：优先使用 `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_DEFECT_TRIAGE_TEMPLATE.md`
- 对外说明：优先引用 `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_COMPLETION_NOTE.md`

---

## 8) 2026-04-09 体验迭代与全站联动（用户自测通过）

**范围**：发布页体验收敛、站内搜索与布局、全局主内容区宽度、表单焦点样式。

### 代码改动（摘要）

- `templates/publish.html`：字段顺序与预览区结构（贴近详情阅读）；摘要为多行输入；移除弱建议相关 UI/脚本；预览内操作与全站样式对齐。
- `templates/search.html`：Bootstrap JS 在 `nav.js` 之前加载；`main` 使用 `main-content` + 内层容器，避免与侧栏错位；结果列表与首页卡片/瀑布流一致；滚动加载更多（去掉分页器）；`loadCategories` / `loadSearch` 异步初始化。
- `templates/index.html`：首页搜索表单指向 `/search`；桌面端 `main-content` 宽度与侧栏联动。
- `static/partials/nav.html`：移除导航栏内搜索（搜索入口保留在首页表单）。
- `static/css/common.css`：桌面端 `.main-content` 使用 `width: calc(100% - 300px)` 等，与侧栏不重叠；移动端全宽；表单控件焦点为中性样式（与全站一致）。
- `static/js/nav.js`：在无 `bootstrap` 时跳过 Collapse，避免控制台报错。
- `static/css/ui_tokens.css`：与 `common.css` 的焦点规则去重。
- 其他模板（如 `article_detail.html`、`me.html`、`collect.html`、`history.html`、`setting.html`、`password.html`）：内联 `main-content` 宽度与上述规则一致。

### 文档

- 本文件（§8）、`P2_TEMP_PUBLISH_WORKBENCH_COMPLETION_NOTE.md`、`P2_TEMP_PUBLISH_WORKBENCH_ROUND1_EXECUTION_RECORD.md`（§6）已同步。
- 后续口径同步（同日）：`P2_TEMP_PUBLISH_WORKBENCH_RELEASE_GATE.md` §2 与手填产品一致；`phase/PHASE2_EXECUTION_TASKBOARD.md` P2-Temp-01 进度；`docs/project-management/README.md` 导航路径修正；`reports/DAILY_STATUS_2026-04-09.md`。
- 后续：`P2_TEMP_PUBLISH_WORKBENCH_ITERATION_B_CHECKLIST.md` 已分为「当前手填验收」与「历史建议归档」；`P2_TEMP_PUBLISH_WORKBENCH_README.md` Iteration B 入口已注明。
- 后续：`P2_TEMP_PUBLISH_WORKBENCH_QUICK_RUNBOOK.md` 桌面链路改为手填与预览；`P2_TEMP_PUBLISH_WORKBENCH_PLAN.md` 增加「文档状态」与 Iteration B 说明；`P2_TEMP_PUBLISH_WORKBENCH_DEFECT_TRIAGE_TEMPLATE.md` 模块用语与当前字段一致。
- 后续：`P2_TEMP_PUBLISH_WORKBENCH_DEFECT_LOG_2026-04-08.md` 已与 Round-1 **Go**、无登记缺陷、回归勾选对齐。
- 后续：`P2_TEMP_PUBLISH_WORKBENCH_ITERATION_A_CHECKLIST.md` / `ITERATION_C_CHECKLIST.md` 文首补充 2026-04-09 适用范围；A6 与双路径兼容；`P2_TEMP_PUBLISH_WORKBENCH_README.md` §2 已注明。
- 后续：`phase/PHASE2_EXECUTION_TASKBOARD.md` P2-Temp-01 增加 Round-1/文档闭环勾选；`reports/REPORTING_TEMPLATES.md` 增加 F/G/J 台账入口。

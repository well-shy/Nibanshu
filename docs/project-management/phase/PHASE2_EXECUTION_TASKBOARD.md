# 泥板书 Nibanshu：Phase2 执行任务总表

依据：`docs/project-management/phase/PHASE2_KICKOFF.md`  
目标：在不依赖“时间沉淀验证”的前提下，先完成可立即落地的差异化能力。

---

## 0. 执行原则

- 先做可直接上线验证的功能项，不阻塞于长期数据沉淀。
- F/G/J 延期项仅做证据持续积累，统一在 Phase2 结尾补齐。
- 每个任务必须具备“完成标准”和“回归命令”。

---

## 1. 首批任务清单（立即落地）

## P2-Temp-01：发布工作台重构（临时新增重点项目）

### 任务
- 按 `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_PLAN.md` 执行发布页整体重构（桌面/移动双端）。
- 优先完成 Iteration A：布局重构、自动保存、恢复草稿、发布校验、统一反馈。
- Iteration B/C 作为增强阶段推进，不阻塞 A 的上线。

### 文档入口
- 总入口：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_README.md`
- 总计划：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_PLAN.md`
- 完成说明：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_COMPLETION_NOTE.md`
- 变更清单：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_CHANGELOG.md`
- 上线门禁：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_RELEASE_GATE.md`
- A 阶段验收：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_ITERATION_A_CHECKLIST.md`
- B 阶段验收：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_ITERATION_B_CHECKLIST.md`
- C 阶段验收：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_ITERATION_C_CHECKLIST.md`

### 优先级
- P0（临时最高）

### 依赖
- 现有 `templates/publish.html` 与文章发布/更新接口

### 完成标准
- 快写用户可快速发布，慢写用户长时间创作不丢稿。
- 双端交互一致且顺畅，关键链路可回归验证。

### 当前进度
- [x] Iteration A 已完成（布局/草稿链路/离开保护/校验反馈/移动端底栏）。
- [x] Iteration B 已交付并收敛（原含摘要/SEO/分类/标签建议；2026-04-09 起弱建议入口移除，改为多行摘要与手填；见 `publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_COMPLETION_NOTE.md`）。
- [x] Iteration C 已完成（编辑/预览切换、发布成功双路径、预览样式增强）。
- [x] 2026-04-09 体验迭代与全站联动（搜索页/首页搜索、`.main-content` 与侧栏、文档与门禁同步；见 `publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_CHANGELOG.md` §8）。
- [x] **Round-1 与文档闭环（2026-04-09）**：执行记录 **Go**、上线门禁已签署、缺陷台账无登记项；验收清单 A/B/C、quick runbook、立项计划、缺陷模板/台账与当前手填+双路径+全站口径一致（总览见 `publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_README.md`、`publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_CHANGELOG.md` §8）。

---

## P2-M1：作者页体验增强（可立即交付）

### 任务
- 优化作者页首屏信息层级（简介、代表作、最新文章区视觉层次）。
- 增加作者页空态/异常态文案统一规范。
- 统一作者页筛选与分页交互反馈（加载中、无结果、错误态）。

### 优先级
- P0

### 依赖
- 现有 `article_author.html` 与 `/api/v1/articles/author/{user_id}` 接口

### 完成标准
- 作者页在“有数据/无数据/异常”三态可用、可理解、可回退。

### 进度
- [x] 已完成：三态文案与加载反馈已落地（`templates/article_author.html`）。
- [x] 已完成：接入 `ui_tokens.css`，统一作者页控件与状态样式。

---

## P2-M2：文章页阅读体验打磨（可立即交付）

### 任务
- 统一文章详情的轻反馈与笔记区交互提示（提交成功/失败/未登录）。
- 细化相关推荐区的理由展示和空态处理。
- 收敛按钮与提示文案风格，减少跳变。

### 优先级
- P0

### 依赖
- 现有 `article_detail.html` 与相关 API

### 完成标准
- 阅读、反馈、笔记、相关推荐四段链路无明显交互断点。

### 进度
- [x] 已完成：反馈/笔记提示统一、相关推荐加载/空态/错误态优化（`templates/article_detail.html`）。
- [x] 已完成：接入 `ui_tokens.css`，统一文章页按钮/输入框/提示样式。

---

## P2-M3：后台运营体验优化（可立即交付）

### 任务
- 管理后台各面板（分类/标签/举报/日志）统一操作反馈语义。
- 为高频操作补充轻量防误触策略（确认/二次提示文案统一）。
- 优化列表刷新后的定位体验（减少“刷新后迷失”）。

### 优先级
- P1

### 依赖
- 现有 `templates/admin.html` 管理面板实现

### 完成标准
- 后台常用操作可在 1 次认知内完成，误操作率可控。

### 进度
- [x] 已完成：高风险操作确认文案统一、操作反馈语义统一、面板记忆与刷新定位优化（`templates/admin.html`）。
- [x] 已完成：一键刷新与分类/标签/举报/日志刷新按钮 loading 态与防重复点击（`templates/admin.html`）。
- [x] 已完成：接入 `ui_tokens.css`，统一后台面板、表格与按钮基础视觉风格。

---

## P2-M4：文档与回归口径统一（可立即交付）

### 任务
- 新增 Phase2 每周状态模板（对齐延期项积累口径）。
- 在 README/总导航补充 Phase2 入口链接。
- 固化“每次改动后最小回归命令”清单。

### 优先级
- P1

### 依赖
- 现有报告模板与 README 导航

### 完成标准
- 团队成员能通过单一入口找到执行、验证、汇报路径。
- 已提供 `docs/project-management/reports/WEEKLY_STATUS_PHASE2_TEMPLATE.md` 与 `docs/project-management/reports/MINIMAL_REGRESSION_CHECKLIST.md`。

### 进度
- [x] 已完成：Phase2 周报模板、最小回归命令清单、导航入口补齐。

---

## 2. 延期项跟踪（Phase2 结尾补齐）

- F：标题/摘要/关键词/内链执行证据
- G：SEO/体验/内容质量周/月复盘结论
- J：CI 实跑留档 + 排障入口确认

说明：本阶段仅持续积累，不在中途作为阻塞条件。

**集中台账**：`docs/project-management/phase/PHASE2_DEFERRED_F_G_J_TRACKER.md`（含 CI 工作流摘要与留档表；**F/G 首行示例** 已于 2026-04-09 填入）。

---

## 3. 每周节奏（建议）

- 周一：锁定本周 2 个 P0 + 1 个 P1
- 周三：完成一次中期回归（功能链路 + 脚本 list 模式）
- 周五：更新周报，沉淀延期项证据


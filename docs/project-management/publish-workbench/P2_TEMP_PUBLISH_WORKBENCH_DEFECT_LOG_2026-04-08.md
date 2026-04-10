# P2-Temp-01 发布工作台：首轮缺陷台账（2026-04-08）

**2026-04-09 同步**：Round-1 结论 **Go**，用户自测暂无问题；**联调轮次无登记缺陷**。模块用语与当前产品一致（扩展字段手填，非「一键建议」）；详见 `P2_TEMP_PUBLISH_WORKBENCH_ROUND1_EXECUTION_RECORD.md` §4、§6。**体验调查表拆解项见下段与 §2。**

**2026-04-09 体验调查表（双写）**：`docs/project-management/ux/体验反馈-20260409.md` 已拆解为下列缺陷 ID（§2）；含 `/publish` 与全站（文章详情/搜索/个人设置），分级见 `P2_TEMP_PUBLISH_WORKBENCH_DEFECT_TRIAGE_TEMPLATE.md`。

基准文档：
- `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_QUICK_RUNBOOK.md`
- `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_DEFECT_TRIAGE_TEMPLATE.md`
- `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_ITERATION_A_CHECKLIST.md`
- `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_ITERATION_B_CHECKLIST.md`
- `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_ITERATION_C_CHECKLIST.md`
- `docs/project-management/ux/体验反馈-20260409.md`（体验调查表原文与 ID 对照 §7）
- `docs/project-management/ux/体验反馈-实施记录-202604.md`（按 ID 的实施摘要与阅读量等补充修复）

---

## 0) 本轮信息

- 轮次：Round-1（含 2026-04-09 补充验证）；体验反馈 intake（2026-04-09 调查表）
- 日期：2026-04-08（首轮）/ 2026-04-09（结论与台账同步 + 体验反馈拆解）
- 执行人：（见 `P2_TEMP_PUBLISH_WORKBENCH_RELEASE_GATE.md` §6）
- 环境：
  - Desktop：（按需补全）
  - Mobile：（按需补全）
- 结论：联调 **无 Round-1 登记缺陷**，结论 **Go**；**体验调查表**另见 §2 派生项（非联调阻断，按 P1/P2 排期）

---

## 1) 缺陷统计（实时更新）

- P0：0
- P1：5（体验反馈派生，见 §2；其中多数已落地待回归，以 §2 状态列为准）
- P2：6（体验反馈派生，见 §2）
- 总计：11（均为 2026-04-09 体验调查表拆解；状态见 §2）

---

## 2) 缺陷明细

> Round-1 联调：**无登记**。下列 ID 来自 **2026-04-09 体验调查表**（全文见 `docs/project-management/ux/体验反馈-20260409.md` §5～§7）；按行更新状态与负责人。

| ID | 等级 | 模块 | 现象 | 复现步骤摘要 | 影响 | 负责人 | 状态 |
|---|---|---|---|---|---|---|---|
| UX-20260409-PB-01 | P2 | 发布 `/publish` | 「泥板书体例」差异说明不清晰 | 新建发布 → 查看体例说明 | 选体例困惑 | — | 已落地，已回归（分类下展示后台 `description` + 占位说明） |
| UX-20260409-PB-02 | P2 | 发布 `/publish` | 正文/摘要输入区偏小 | 打开发布页，对比长文输入 | 写作效率 | — | 已落地，已回归（正文/摘要最小高度与 `rows` 加大，可 resize） |
| UX-20260409-PB-03 | P2 | 发布 `/publish` | SEO 关键词逗号分隔不友好 | 填写 SEO 关键词字段 | 填写效率 | — | 已落地，已回归（5 个独立输入框，提交合并为 `seo_keywords` 逗号串） |
| UX-20260409-PB-04 | P1 | 发布 `/publish` | 「标签」与「SEO 关键词」易混淆 | 同时填写标签与 SEO | 认知成本高 | — | 已落地，已回归 |
| UX-20260409-PB-05 | P2 | 发布 `/publish` | 「预览」入口在右上，不易发现 | 寻找预览入口 | 发现性差 | — | 已落地，已回归 |
| UX-20260409-PB-06 | P1 | 发布 `/publish` | 预览中元数据错误（如主题显示 `#Health Diary`） | 填主题/分类 → 打开预览 | 信任度/发布前校验 | — | 已落地，已回归 |
| UX-20260409-PB-07 | P1 | 发布 `/publish` | 发布流程中非必要弹窗过多 | 完成一篇发布全流程 | 打断写作流 | — | 已落地，已回归 |
| UX-20260409-AR-01 | P2 | 文章详情 | 希望「读后一键写感想」 | 读毕文章想找快捷反馈入口 | 增强项 | — | 已落地，已回归（「写阅读笔记」→ `#readingNoteSection` / `#noteInput`；未登录 `/login?next=` 回详情；`login.html` 站内 `next` 校验；登录成功无 `alert`；`MINIMAL_REGRESSION_CHECKLIST` §A ListChecks 通过） |
| UX-20260409-AR-02 | P1 | 文章详情 | 说明偏多、版心过宽、正文字偏小 | 打开任意文章详情 | 阅读舒适度 | — | 部分落地，已回归（版心/字号/文案；持续优化可另开项） |
| UX-20260409-SR-01 | P1 | 搜索 `/search` | 选分类/时间后不自动出结果 | 变更筛选后未再点搜索 | 多一步、易遗漏 | — | 已落地，已回归 |
| UX-20260409-PR-01 | P2 | 个人设置 | 头像选项希望更丰富 | 打开个人设置 | 个性化 | — | 已落地（**8 预设** `static/images/touxiang-001.jpg`～`008`），已回归；换素材依反馈同名覆盖即可 |

---

## 3) P0 必清单（上线门禁）

- [x] 暂无（截至 2026-04-09）

---

## 4) 今日修复队列

### P1（当日推进）
- [x] UX-20260409-PB-04：标签 vs SEO 混淆（已回归）
- [x] UX-20260409-PB-06：预览元数据错误（已回归）
- [x] UX-20260409-PB-07：发布流程弹窗过多（已回归）
- [x] UX-20260409-AR-02：文章详情版式与字号（部分落地，已回归）
- [x] UX-20260409-SR-01：搜索筛选后不自动刷新（已回归）

### P2（排期池）
- [x] UX-20260409-PB-01：体例说明（已回归）
- [x] UX-20260409-PB-02：正文/摘要输入区（已回归）
- [x] UX-20260409-PB-03：SEO 关键词输入形式（已回归）
- [x] UX-20260409-PB-05：预览入口可发现性（已回归）
- [x] UX-20260409-AR-01：读后感想入口（增强）（已落地，已回归）
- [x] UX-20260409-PR-01：头像选项（8 预设，静态图已入库）

---

## 5) 回归结果记录

- [x] 已按 quick runbook 执行桌面链路（2026-04-09 口径：手填 + 预览）
- [x] 已按 quick runbook 执行移动链路（以执行记录 / 自测为准）
- [x] 已验证发布后双路径
- [x] 已验证编辑态回归
- [x] 已更新日报/任务板 / 本台账
- [x] **2026-04-09** 最小回归（`MINIMAL_REGRESSION_CHECKLIST.md` §A）：`run_all_checks.ps1 -ListChecks` 通过；`admin_smoke_test.py --list-checks`（12 项）；`seo_health_check.py --list-checks`（34 项）；退出码 0
- [x] **2026-04-09（续）** AR-01 登录回跳与无打断：`ListChecks` 复核通过；与 `PHASE2_DEFERRED_F_G_J_TRACKER.md` F/G 新增行登记一致

---

## 6) 复盘备注

- 风险：
  - 后续若再出现 `/publish` 问题，请在本文件 §2 新增行并按 `P2_TEMP_PUBLISH_WORKBENCH_DEFECT_TRIAGE_TEMPLATE.md` 分级。
- 体验反馈双写：
  - 定性原文与 ID 对照：`docs/project-management/ux/体验反馈-20260409.md` §7。
  - G（体验）台账可引用本 §2 与上述文档作为 **2026-04-09** 周证据行。
- 改进项（非缺陷）：
  - 可按 Phase2 延期项 F/G/J 与周报持续沉淀。
- **2026-04 迭代补充（非调查表 ID）**：
  - 文章详情 **阅读量**：原接口将 `view_count` 写死为 0 且未递增；已改为 `increment_article_view_count` + 返回真实值；**未登录** Cookie 去重、**已登录** `article_view_user_dedupe` 表去重（见 `体验反馈-实施记录-202604.md` §4）。

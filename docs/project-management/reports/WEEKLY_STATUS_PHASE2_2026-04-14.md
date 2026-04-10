# Phase2 周报（2026-04-14）

- 周期：2026-04-08 ~ 2026-04-14
- 项目：Nibanshu Phase2
- 状态：进行中（首批立即落地项已完成）

## 1) 本周完成（立即落地项）

- P2-M1：作者页三态优化（加载中/空结果/错误）与文案统一已完成。
- P2-M2：文章详情页反馈与笔记提示统一，相关推荐加载/空态/错误态优化已完成。
- P2-M3：后台高风险操作确认文案统一、操作反馈语义统一、面板记忆与刷新定位优化已完成。
- P2-M4：Phase2 周报模板、最小回归命令清单、导航入口补齐已完成。
- P2-Temp-01：发布工作台重构 A/B/C 已落地（自动保存与恢复、预览与双路径发布；Iteration B 已收敛为手填与多行摘要）；2026-04-09 起全站联动：首页搜索 → `/search`、`.main-content` 与侧栏布局、搜索列表与首页卡片一致（见 `publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_CHANGELOG.md` §8）。
- **体验反馈（2026-04-09 调查表）**：已落盘 `docs/project-management/ux/体验反馈-20260409.md`；与 `publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_DEFECT_LOG_2026-04-08.md` §2 **双写**（11 条 `UX-20260409-*`）；`PHASE2_DEFERRED_F_G_J_TRACKER.md` **G 表 2026-04-09 行**已补「用户反馈」可追踪引用。
- **体验反馈实施记录**：`docs/project-management/ux/体验反馈-实施记录-202604.md`（缺陷 ID 与代码要点、版式/预览/阅读量等汇总）；用户复查当前**无新增阻塞问题**。
- **线上修复**：文章详情 `view_count` 原写死为 0 且未递增，已改为原子 +1 并返回真实值；**未登录** Cookie、**已登录** 表 `article_view_user_dedupe` 双通道 1h 内同篇不重复 +1（见 `article_view_dedupe.py`、`crud_article_view_user_dedupe`、实施记录 §4）。
- **PR-01（头像）**：预设 **1–8** 已接入；`static/images/touxiang-001.jpg`～`008.jpg` 已入库（当前版本先用，后续可按反馈同名替换）。
- **AR-01**：文章详情「写阅读笔记」与收藏/反馈等未登录路径统一 **`/login?next=`** 回当前文；`login.html` 站内路径校验、登录成功无 **`alert`**；**已回归**（缺陷台账 §2、`体验反馈-实施记录-202604.md`）。
- **F/G 台账**：`PHASE2_DEFERRED_F_G_J_TRACKER.md` 已续增 **F-2026-W17**、**G-2026-04-16**；**J** 含 **2026-04-16** `ListChecks` 复核行。
- **发布页体验**：分类体例说明（后台 `description` + 占位）、正文/摘要输入区加高（PB-01 / PB-02）；**SEO 关键字**改为 5 个独立输入框，保存/发布合并为原 `seo_keywords` 逗号串（PB-03）。

## 2) 延期项积累进度（F/G/J）

- 集中台账：`docs/project-management/phase/PHASE2_DEFERRED_F_G_J_TRACKER.md`
- F（SOP/内链/长尾证据）：**2026-W15** 示例行 + **2026-W16** + **2026-W17**（PR-01 头像资源入库等，见台账 F 表）。
- G（SEO/体验/质量指标）：**2026-04-09** 基线 + **2026-04-14** + **2026-04-16**（PR-01 / 阅读量登录去重等，见台账 G 表）。
- J（CI/回归留档）：**2026-04-09**、**2026-04-16** 行含 **`ListChecks` 复核**；**远端 GitHub Actions run 链接仍跳过**（见台账 §J）。

## 3) 本周回归执行

- 最小回归命令执行结果：通过
  - `python scripts/admin_smoke_test.py --list-checks`
  - `python scripts/seo_health_check.py --list-checks`
  - `powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 -ListChecks`
  - 版本命令组（`run_all_checks/admin_smoke/seo_health --version`）通过
- **2026-04-09 补充**：按 `MINIMAL_REGRESSION_CHECKLIST.md` §A 再跑 **ListChecks** 全通过（Admin 12 项、SEO 34 项、`run_all_checks` 汇总退出码 0）；体验反馈相关缺陷台账 §2 多数项标 **已回归**（见 `P2_TEMP_PUBLISH_WORKBENCH_DEFECT_LOG_2026-04-08.md` §5）。
- **台账更新后**：`run_all_checks.ps1 -ListChecks` 再次退出码 **0**（与 `PHASE2_DEFERRED_F_G_J_TRACKER.md` §J 备注一致）。
- **2026-04-16**：F/G 续增行后 **`ListChecks`** 再跑，退出码 **0**（见台账 §J **2026-04-16** 行）。

## 4) 风险与阻塞

- Phase2 结尾前若未**持续**填报 F/G 新行，延期项仍可能无法一次性闭环（首条示例已降低冷启动成本）。
- J：本地留档已有；若需对外审计，建议在本周期内为 **至少一次** 推送保存 `CI` workflow 成功 run 的链接。

## 5) 下周计划（最多 5 条）

- ~~在台账中为 F/G **各新增至少一行**真实周数据~~：**已完成**（F **2026-W16**、G **2026-04-14**；见 `PHASE2_DEFERRED_F_G_J_TRACKER.md`）。
- ~~**PR-01**（8 预设头像）~~：**已落地**（见 `static/images/`、`体验反馈-实施记录-202604.md`）；是否换素材依后续反馈。
- 继续收集内部使用反馈（发布 / 搜索 / 后台）；**新反馈**另起 ID，勿覆盖 2026-04-09 已登记项。
- 可选：将一次通过的 GitHub Actions CI run 链接写入 `PHASE2_DEFERRED_F_G_J_TRACKER.md` §J（当前已决定跳过，待需要时再做）。
- ~~可选：阅读量同浏览器短窗口去重~~：已用 Cookie（更强防刷仍可选单独立项）。

## 6) Round-1 联调入口（发布工作台）

- 联调执行顺序：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_QUICK_RUNBOOK.md`
- 执行记录：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_ROUND1_EXECUTION_RECORD.md`
- 缺陷台账：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_DEFECT_LOG_2026-04-08.md`
- 当前结论：**Go**（见执行记录 §4、上线门禁 `P2_TEMP_PUBLISH_WORKBENCH_RELEASE_GATE.md` §6，**已签署**）
- 当前 P0 阻断：无（截至 2026-04-09）

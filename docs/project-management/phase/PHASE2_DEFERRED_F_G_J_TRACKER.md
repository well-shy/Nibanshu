# Phase2 延期项台账（F / G / J）

依据：`PHASE2_KICKOFF.md`、`PHASE2_EXECUTION_TASKBOARD.md` §2  
用途：在 Phase2 收尾前持续积累证据；**不阻塞**日常开发，但每周建议在周报里各记一行。

---

## F：内容发布 SOP / 内链 / 长尾

| 周期 | SOP 执行记录（链接或摘要） | 内链与稳定策略 | 长尾/主题策略 |
|------|---------------------------|----------------|---------------|
| 2026-W15 | **示例（2026-04-09 填入）**：创作侧按 `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_COMPLETION_NOTE.md`（门槛、手填、预览/双路径）；上线判定见 `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_ROUND1_EXECUTION_RECORD.md` §4（**Go**）；人工抽测口径见 `docs/project-management/reports/MINIMAL_REGRESSION_CHECKLIST.md` §E。 | **示例**：首页搜索表单 → `/search`；文章详情「相关推荐」；作者聚合页路由 `/article_author?id=`（与 `app/main.py` sitemap 一致）；侧栏与主内容区宽度以 `static/css/common.css` 与模板内 `main-content` 规则统一，避免遮挡。 | **示例**：单篇由模板侧保障 canonical、meta、JSON-LD（检查面见下方 G 与 `scripts/seo_health_check.py`）；主题/长尾词由**分类、标签与搜索**承接，具体词表与栏目排期由运营在后续行补录。 |
| 2026-W16 | 延续 Round-1 **Go** 与同一套完成说明；无新改发布 SOP 文档编号。本周工程侧补充：**详情页**未登录动作统一经 `/login?next=` 回到当前文章（站内路径校验见 `templates/login.html`）；与 `docs/project-management/ux/体验反馈-实施记录-202604.md` 中 **AR-01** 一致。 | **内链一致性**：`article_detail.html` 中「写阅读笔记」、反馈、保存笔记、收藏、举报等跳转登录均使用同源 `next`（可选 `#note`），减少登录墙后「回到别处」的断点。路由仍与 `app/main.py` / sitemap 一致。 | 长尾仍以分类、标签、搜索与单篇 SEO 模板为主；**本周无新增运营词表行**，占位待后续周补录。 |
| 2026-W17 | 仍延续 Round-1 **Go**；无新 SOP 版本号。**PR-01**：`static/images/touxiang-001.jpg`～`008` 预设头像已入库，与 `setting.html` / `me` 一致；说明见 `static/images/README_AVATARS.md`。 | 内链与路由与 **W16** 一致；个人设置头像可选 **1–8**。 | **本周无新增运营词表**；若需栏目/长尾排期可在下行补录。 |

说明：证据可落在周报 §2、独立 wiki 或 `non-release/` 下，此处只保留索引与结论。上表首行为**可核查的示例**，非业务数据承诺。

---

## G：SEO / 体验 / 内容质量（周或月快照）

| 日期 | SEO 指标摘要 | 体验指标摘要 | 内容质量摘要 |
|------|--------------|--------------|--------------|
| 2026-04-09 | **示例（技术基线，非流量）**：自动化检查工具 `scripts/seo_health_check.py` **v1.0.1**，清单 **34** 项（`python scripts/seo_health_check.py --list-checks`）；覆盖 robots/sitemap/首页/详情/作者/搜索/标签与 JSON-LD 等。全量实跑需本机或预发 URL 可访问（与 `docs/project-management/reports/MINIMAL_REGRESSION_CHECKLIST.md` 一致）。 | **示例（定性）**：Phase2 已交付能力与全站一致——发布工作台（`P2-Temp-01`）、首页 → 搜索列表与瀑布流、`.main-content` 与侧栏布局；详见 `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_CHANGELOG.md` §8。**用户反馈（同日，可追踪）**：体验调查表 `docs/project-management/ux/体验反馈-20260409.md`；拆解 **11** 条缺陷 ID（`UX-20260409-*`，含 `/publish` 与全站）见 `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_DEFECT_LOG_2026-04-08.md` §2，与反馈文档 §7 双写。 | **示例（流程）**：发布工作台 Round-1 结论 **Go**（`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_ROUND1_EXECUTION_RECORD.md` §4）；弱建议已收敛为多行摘要与手填（`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_COMPLETION_NOTE.md` §2）。定量阅读/转化指标待接入统计后在本表新增列或新行。 |
| 2026-04-14 | 基线与脚本版本同 **2026-04-09** 行（`seo_health_check` **v1.0.1**、**34** 项清单）；未宣称流量/排名变化。 | **体验增量（工程）**：**AR-01** 闭环——`/login?next=` 仅允许站内路径、`登录成功` 不再 `alert`；详情页未登录路径统一回跳（见 `体验反馈-实施记录-202604.md`、缺陷台账 §2 **UX-20260409-AR-01** 已回归）。与 **2026-04-09** 行相比：少断点、可追踪 ID 状态更新。 | 发布质量流程未变；阅读量：**同浏览器 1h 内同篇不重复 +1**（`nibanshu_vc` Cookie，见 `article_view_dedupe.py` / `体验反馈-实施记录-202604.md` §4）。 |
| 2026-04-16 | 同 **2026-04-14** SEO 技术基线（脚本 **v1.0.1**、**34** 项）；无流量承诺。 | **PR-01** 闭环：8 预设头像资源已就绪；缺陷台账 **UX-20260409-PR-01** 标已回归。阅读量：**已登录**用户同篇 1h 去重见表 `article_view_user_dedupe`（与 Cookie 窗口一致，见实施记录 §4）。 | Round-1 **Go** 仍有效；头像素材若反馈不满意可同名替换，不影响流程。 |

说明：指标定义与采集方式以团队约定为准；模板见 `reports/WEEKLY_STATUS_PHASE2_TEMPLATE.md` §2。首行为**不编造 PV/排名**的基线示例，便于后续周对比。

---

## J：CI 实跑留档与排障入口

### 工作流

- 文件：`.github/workflows/ci.yml`
- 触发：`push` 至 `main` / `master` / `develop`，`pull_request`，`workflow_dispatch`
- 环境：`windows-latest`，Python 3.11
- 步骤摘要：`pip install -r requirements.txt` → `compileall app` + `compileall scripts` → `run_all_checks.ps1 -Version` → `admin_smoke_test` / `seo_health_check` `--version` → 包装脚本 `-Version` → `run_all_checks.ps1 -ListChecks` → 两脚本 `--list-checks`

### 排障入口

- 脚本说明：`scripts/README_tools_quickstart.md`（§8 版本号与注释）
- 本地最小回归：`reports/MINIMAL_REGRESSION_CHECKLIST.md`

### 留档记录

- **说明**：远端 GitHub Actions **run 链接补录**当前**暂时跳过**，不阻塞 Phase2 日常推进；本地留档仍有效。需要审计或对外交付时再补一行 URL。

| 日期 | 触发方式 | 结果摘要 | 链接/备注 |
|------|----------|----------|-----------|
| 2026-04-09 | 本地 | `run_all_checks` **1.1.6**；`-ListChecks` 退出码 0（Admin 12 项、SEO 34 项列出）；`admin_smoke_test` / `seo_health_check` **1.0.1**；**同日复核** `ListChecks` 仍通过；**F/G 台账增行（2026-W16、2026-04-14）后再次 `-ListChecks`** 退出码 0 | `.github/workflows/ci.yml` 与本地步骤一致；**远端 run 链接：跳过** |
| 2026-04-16 | 本地 | 台账续增 **F-2026-W17**、**G-2026-04-16** 后 **`ListChecks`** 复核：退出码 **0** | **远端 run 链接：仍跳过** |

---

## 关联文档

- `docs/project-management/phase/PHASE2_KICKOFF.md`
- `docs/project-management/reports/WEEKLY_STATUS_PHASE2_TEMPLATE.md`
- `docs/project-management/reports/MINIMAL_REGRESSION_CHECKLIST.md`
- `docs/project-management/ux/体验反馈-20260409.md`（体验调查表与 ID 对照 §7）
- `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_DEFECT_LOG_2026-04-08.md`（§2 缺陷明细，与上文 G 行「用户反馈」互链）

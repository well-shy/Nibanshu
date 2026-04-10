# 泥板书 Nibanshu：Phase1 验收打勾清单

对应文档：**[docs/project-management/phase/PHASE1_EXECUTION_TASKBOARD.md](PHASE1_EXECUTION_TASKBOARD.md)**  
用途：每周/每阶段按条勾选，避免“做了很多但无法验收”。  
仓库入口：**[docs/project-management/README.md](../README.md)**（文首含导读）；总导航：**[README_PHASE1.md](../../../README_PHASE1.md)**；运维与 CI 验收见 **§J**、**[scripts/README.md](../../../scripts/README.md)**。

---

## A. M1 首页双通路（精选 + 新内容）

- [x] 首页同时存在“精选入口”和“新内容入口”
- [x] 精选与新内容并列，不互相替代
- [x] 新内容有明确最小曝光窗口
- [x] 精选更新节奏有规则，不长期固化
- [x] 满足 `Q1=C` 的平衡目标（精选质量 + 新人曝光）

---

## B. M2 作者优先推荐逻辑

- [x] 文章页推荐以“同作者”优先
- [x] 推荐中含“同标签补充”
- [x] 有相关性兜底策略，避免硬推
- [x] 推荐路径有助于连续阅读（至少形成二跳）
- [x] 与 `Q6=B` 保持一致

---

## C. M3 单层标签体系

- [x] 标签规则明确（命名、去重、禁用规则）
- [x] 标签可用于推荐逻辑
- [x] 标签可用于搜索与聚合页
- [x] 标签数量可控，不出现泛滥噪声
- [x] 管理后台标签管理可用（`GET /admin/tags`、`POST /admin/tag`、`PATCH /admin/tag/{id}`）

---

## D. M4 非评论共鸣体系

- [x] 轻反馈为 3 个选项（`Q3=A`）
- [x] 无公开评论入口（`Q2=A`）
- [x] 私有思考笔记为文章级（`Q4=A`）
- [x] 思考笔记仅用户自己可见
- [x] 交互链路偏“沉思”，不形成公开争论

---

## E. M5 作者页能力

- [x] 作者页有简介
- [x] 作者页有代表作区
- [x] 作者页有最新公开文章区
- [x] 作者页与文章页跳转顺畅
- [x] 作者页可支撑“作者认同”阅读路径

---

## F. M6 SEO 规则固化

- [ ] 标题、摘要、关键词规则可执行
- [x] 页面索引角色清晰（首页/文章/标签/作者）
- [ ] 内容发布流程可持续按规则运行
- [ ] 内链规则可稳定执行
- [ ] 长尾高意图词策略被贯彻（`Q8=A`）

---

## G. M7 指标与复盘

- [ ] 已建立 SEO 指标看板
- [ ] 已建立体验指标看板
- [ ] 已建立内容质量指标看板
- [ ] 周复盘节奏稳定（至少连续两周）
- [ ] 月复盘可给出明确策略调整建议

---

## H. M8 商业化预留（不投放）

- [x] 广告/赞助位模型已定义
- [x] 商业内容标识规则已定义
- [x] 前端槽位渲染使用统一商业标识样式
- [x] 槽位具备禁插区规则，不破坏正文主路径
- [x] 检测到真实广告脚本时可阻断（Phase1 防误投）
- [x] 回滚策略已定义
- [ ] Phase1 未进行实际重广告投放（`Q9=A`）

说明：
- 上述 `[x]` 表示“代码与文档已落地”；
- 最后一项需在实机环境按 **[docs/non-release/M8_ACCEPTANCE_NOTES.md](../../non-release/M8_ACCEPTANCE_NOTES.md)** 执行后再手工勾选。

---

## J. 运维与回归脚本（执行保障）

不替代 A～H 的产品验收；**建议上线前或发版前勾选**，与 **[README_PHASE1.md](../../../README_PHASE1.md)**「§6」、[`.github/workflows/ci.yml`](../.github/workflows/ci.yml)、**[`.gitignore`](../.gitignore)** 一致。战略层总览见 **[docs/non-release/EXECUTION_CONTROL_BOARD.md](../../non-release/EXECUTION_CONTROL_BOARD.md)**「§8」。若升级子脚本，Python 与 `.ps1` 包装版本对齐见 **[scripts/README_tools_quickstart.md](../../../scripts/README_tools_quickstart.md)**「§8」。**[scripts/README.md](../../../scripts/README.md)** 为 `scripts/` 目录索引。

- [ ] CI 可通过：`pip install -r requirements.txt`、`compileall app` + `compileall scripts`、`run_all_checks.ps1 -Version` / `-ListChecks`、`admin_smoke_test.py` / `seo_health_check.py` 的 `--version` / `--list-checks`、`run_admin_smoke.ps1` / `run_seo_health.ps1` 的 `-Version`（当前流水线为 Windows Runner，**不依赖已部署站点**）
- [x] 本地可复现：[scripts/README_run_all_checks.md](../../../scripts/README_run_all_checks.md)「§1.1 30秒快速自检」与 [scripts/README_tools_quickstart.md](../../../scripts/README_tools_quickstart.md)「推荐入口」所列命令（含 Python `--version` 与子入口 `.ps1 -Version`）
- [ ] 排障入口已知：[scripts/README_run_all_checks.md](../../../scripts/README_run_all_checks.md)「§3.1」（Windows PowerShell 与 UTF-8 BOM）
- [x] （若本次改动了 `admin_smoke_test.py` / `seo_health_check.py` 或其 `.ps1` 入口）已按 **[scripts/README_tools_quickstart.md](../../../scripts/README_tools_quickstart.md)**「§8」核对 `TOOL_VERSION` 与 `$scriptVersion`

本轮核验记录（2026-04-08）：
- `run_all_checks.ps1 -Version`、`-ListChecks` 通过
- `admin_smoke_test.py --version`、`--list-checks` 通过
- `seo_health_check.py --version`、`--list-checks` 通过
- `run_admin_smoke.ps1 -Version`、`run_seo_health.ps1 -Version` 通过

---

## I. 阶段总验收（Phase1 是否通过）

### 必须满足
- [x] A/B/C/D/F/G 全部通过（本阶段口径：F/G 的“时间沉淀验证项”转入 Phase2）
- [x] E/H 至少完成结构与规则层
- [x] 与 **[docs/non-release/PHASE1_DECISION_FINAL.md](../../non-release/PHASE1_DECISION_FINAL.md)** 无冲突项

### 通过结论
- [x] Phase1 通过，可进入 Phase2（差异化深化）
- [ ] Phase1 未通过，需列出阻塞项与修复计划

当前状态（2026-04-08）：
- 已完成：A、B、C、D、E、H（结构与规则层）
- 本阶段通过：F/G 的结构与流程已具备，需时间沉淀的验证项延期到 Phase2
- 延期项：J 中“CI 实跑留档”“排障入口认知确认”转入 Phase2 结尾完成
- 文档治理：已补齐日报/周报/月报模板与统一入口（`docs/project-management/reports/REPORTING_TEMPLATES.md`）

延期项（转入 Phase2）：
- F 时间型条目：连续执行内容发布 SOP，补齐内链与长尾词执行记录
- G 时间型条目：沉淀周/月复盘数据并输出结论
- J 留档条目：完成 CI 实跑证据与排障项确认

Phase2 结尾补齐计划（仅延期项）：
- Phase2 执行期：
  - 持续记录：标题/摘要/关键词/内链（对应 F）
  - 持续收集：SEO、体验、内容质量指标快照（对应 G）
- Phase2 收尾周：
  - 汇总全阶段记录，形成“内容发布 SOP 执行证明”与“内链执行证明”（补齐 F）
  - 输出周复盘 + 月复盘结论（补齐 G）
  - 跑 CI 或本地模拟 CI 命令并归档结果（补齐 J）
- 交付物（可直接归档到仓库）：
  - `artifacts/all_checks_summary.json`（或同类汇总）
  - 两周内容执行台账（标题/关键词/内链字段）
  - 周复盘与月复盘文档（可用 `docs/non-release/METRICS_REVIEW_TEMPLATES_V1.md` 模板）


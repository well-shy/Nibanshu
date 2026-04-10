# 最小回归命令清单（每次改动后）

目标：用最少命令确认“脚本可执行 + 关键入口未回退”。  
适用：Phase1/Phase2 日常改动后的快速自检。

## A. 版本与检查项

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 -Version
powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 -ListChecks
python scripts/admin_smoke_test.py --version
python scripts/admin_smoke_test.py --list-checks
python scripts/seo_health_check.py --version
python scripts/seo_health_check.py --list-checks
```

## B. 包装脚本版本对齐

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 -Version
powershell -ExecutionPolicy Bypass -File scripts/run_seo_health.ps1 -Version
```

## C. 可选：本地快速总入口（不跑全量业务校验）

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 -HealthFirst -SummaryOnly -ListChecks
```

## D. 产物建议

- 将关键输出结论写入当日/当周报告：
  - `docs/project-management/reports/DAILY_STATUS_TEMPLATE.md`
  - `docs/project-management/reports/WEEKLY_STATUS_PHASE2_TEMPLATE.md`
- 如有汇总 JSON，归档到 `artifacts/`。

## E. 发布工作台（P2-Temp-01）最小人工回归

- 文档基准：
  - `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_PLAN.md`
  - `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_ITERATION_A_CHECKLIST.md`
  - `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_ITERATION_B_CHECKLIST.md`
  - `docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_ITERATION_C_CHECKLIST.md`
  - 当前产品口径（手填与多行摘要）：`P2_TEMP_PUBLISH_WORKBENCH_COMPLETION_NOTE.md` §2、§6
- 核心链路（至少抽测一次）：
  - 打开 `/publish`，验证自动保存、草稿恢复、离开保护
  - 验证摘要（多行）、SEO 关键词、分类、标签手填与提交正确（无弱建议入口时跳过「一键生成」）
  - 验证编辑/预览切换与移动端底部操作栏
  - 提交发布后验证双路径（查看详情 / 返回我的页面）

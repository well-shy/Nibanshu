# 泥板书 Nibanshu：Phase1 快速开始（5步）

适用对象：第一次接手项目的同学。  
目标：10分钟内明确“看什么、做什么、怎么验”。  
轻量入口：仓库根 **[docs/project-management/README.md](docs/project-management/README.md)**（文首含导读与常用文档节选）；完整总导航：**[README_PHASE1.md](README_PHASE1.md)**；运维脚本索引：**[scripts/README.md](scripts/README.md)**。

---

## Step 1：先看总导航

打开 **[README_PHASE1.md](README_PHASE1.md)**  
你会看到全部文档入口与推荐顺序。

若你主要负责**运维回归 / CI**，可同时打开 **[scripts/README.md](scripts/README.md)**，快速了解 `scripts/` 下的入口脚本与专项文档。

---

## Step 2：锁定决策，不再摇摆

重点阅读：**[docs/non-release/PHASE1_DECISION_FINAL.md](docs/non-release/PHASE1_DECISION_FINAL.md)**  
这是当前 Phase1 的唯一决策基准。

---

## Step 3：按任务看板推进

执行主表：**[docs/project-management/phase/PHASE1_EXECUTION_TASKBOARD.md](docs/project-management/phase/PHASE1_EXECUTION_TASKBOARD.md)**  
按 M1 -> M8 推进，优先做 P0。

---

## Step 4：每周按清单验收

使用：**[docs/project-management/phase/PHASE1_ACCEPTANCE_CHECKLIST.md](docs/project-management/phase/PHASE1_ACCEPTANCE_CHECKLIST.md)**  
每周对照打勾，不凭主观感受判断完成。运维与 CI 相关见清单 **§J**（发版前建议勾选）；若改运维脚本，版本号对齐见 **[scripts/README_tools_quickstart.md](scripts/README_tools_quickstart.md)**「§8」。

若正在验收 M8，请同步使用：**[docs/non-release/M8_ACCEPTANCE_NOTES.md](docs/non-release/M8_ACCEPTANCE_NOTES.md)**

---

## Step 5：用脚本做回归兜底

不熟 **`scripts/`** 时先看 **[scripts/README.md](scripts/README.md)**。下面以 **Admin 单模块**为例；总入口与 SEO 亦见该索引。

1. 复制配置模板：  
   `copy scripts\env.smoke.example scripts\env.smoke.local`

2. 填写 `scripts/env.smoke.local`

3. 一键执行（PowerShell）：  
   `powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 -HealthFirst -Strict -SaveReport -JsonReport`

---

## 推荐节奏（每周）

- 周一：从任务看板选 2-3 个关键项
- 周三：看依赖与阻塞
- 周五：按验收清单打勾 + 跑回归脚本

---

## 1分钟上手（4条命令）

另开终端先启动 API（**端口与脚本默认一致，请用 8000**）：

```powershell
cd <仓库根目录>
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

再执行：

```powershell
if (!(Test-Path scripts\env.smoke.local)) { copy scripts\env.smoke.example scripts\env.smoke.local }
if (!(Test-Path scripts\env.seo.local)) { copy scripts\env.seo.example scripts\env.seo.local }
if (!(Test-Path scripts\env.all_checks.local)) { copy scripts\env.all_checks.example scripts\env.all_checks.local }
powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 -HealthFirst -Strict -SummaryOnly
```

说明：若 `scripts/*.local` 已存在且已配置，可跳过前 3 条复制命令。若必须使用非 8000 端口，请在 `env.smoke.local` / `env.seo.local` 中改写 `SMOKE_BASE_URL`、`SEO_BASE_URL`。

更多命令模板见：**[scripts/README_tools_quickstart.md](scripts/README_tools_quickstart.md)**  
脚本目录索引见：**[scripts/README.md](scripts/README.md)**

---

## CI 版（静默 + JSON 报告）

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 -HealthFirst -Strict -Quiet -SummaryOnly -FailFast -JsonReport -AdminOutputDir artifacts/smoke -SeoOutputDir artifacts/seo -WriteSummaryJson -SummaryOutputPath artifacts/all_checks_summary.json
```

说明：
- admin 结果：`artifacts/smoke`
- SEO 结果：`artifacts/seo`
- 总结论（机读）：`artifacts/all_checks_summary.json`
- 日志会打印将执行模块（Admin/SEO），汇总 JSON 含 `run_admin/run_seo`
- 若不传 `-SummaryOutputPath`，默认：`scripts/reports/all_checks_summary.json`
- 详细参数：**[scripts/README_run_all_checks.md](scripts/README_run_all_checks.md)**
- 开跑前快速自检：**[scripts/README_run_all_checks.md](scripts/README_run_all_checks.md)** 的“1.1 30秒快速自检”
- 请求预览自检：`powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 -DryRun`

---

## GitHub CI（推代码即验）

仓库根目录 [**`.github/workflows/ci.yml`](.github/workflows/ci.yml)**：在 **Windows** Runner 上先 `pip install -r requirements.txt`，再执行 `python -m compileall app` 与 `compileall scripts`、`run_all_checks.ps1 -Version` 与 `-ListChecks`（总入口串联 Admin+SEO 的 list 模式），以及两个 Python 脚本的 `--version` / `--list-checks`、`run_admin_smoke.ps1` / `run_seo_health.ps1` 的 `-Version`；**不依赖已部署站点**。总览与排障顺序见 **[README_PHASE1.md](README_PHASE1.md)** 的「§6」与 **[scripts/README_tools_quickstart.md](scripts/README_tools_quickstart.md)** 的「§5 CI」「§6 CI 失败排障」。  
使用 Git 时：忽略规则见 **[`.gitignore`](.gitignore)**（勿提交含密钥的 `scripts/env.*.local`）；目录说明见 **[scripts/README.md](scripts/README.md)**。


# 管理后台冒烟（Admin Smoke）

同目录 **[docs/project-management/README.md](../docs/project-management/README.md)** 为 `scripts/` 文档与入口索引。  
Phase1 仓库根导航：**[docs/project-management/README.md](../docs/project-management/README.md)**（文首含导读）、**[README_PHASE1.md](../README_PHASE1.md)**（节选与总导航；均在仓库根目录）。

## 作用

对管理后台 API 做可重复的冒烟检查。  
**PowerShell 入口**：`scripts/run_admin_smoke.ps1`（调用同目录下的 `admin_smoke_test.py`）。

---

## 1. 准备配置

```powershell
if (!(Test-Path scripts\env.smoke.local)) { copy scripts\env.smoke.example scripts\env.smoke.local }
```

编辑 `scripts/env.smoke.local`：至少配置 **`SMOKE_BASE_URL`** / **`SMOKE_BASE_PATH`**，并用 **Token** 或 **邮箱+密码** 二选一完成鉴权（见模板内注释）。

---

## 2. 常用命令

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 -HealthFirst -Strict -SaveReport -JsonReport
```

仅列出将执行的检查项（不发请求）：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 -ListChecks
```

干跑（预览将访问的目标，不执行实际检查）：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 -DryRun
```

更多场景（静默、CI 模板、严格门禁等）见：**[README_tools_quickstart.md](README_tools_quickstart.md)** 的「§1 管理后台冒烟」与「§3 常见场景」。

直接调用 Python（不经过 `.ps1`）时，可先确认版本与检查项列表：

```powershell
python scripts/admin_smoke_test.py --version
python scripts/admin_smoke_test.py --list-checks
```

PowerShell 入口同样支持 **`-Version`**（与上方 Python 版本号对齐，当前为 `1.0.0`）：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 -Version
```

---

## 3. 参数与环境变量

PowerShell 参数与 `run_admin_smoke.ps1` 的 `param(...)` 一致；未传参时，子脚本会从 **`scripts/env.smoke.local`** 以及以 `SMOKE_*` 为前缀的环境变量读取（见 `scripts/env.smoke.example`）。

示例：`SMOKE_BASE_URL`、`SMOKE_BASE_PATH`、`SMOKE_ADMIN_TOKEN`、`SMOKE_ADMIN_EMAIL`、`SMOKE_ADMIN_PASSWORD`、`SMOKE_TAG`、`SMOKE_ENABLE_MONETIZATION_WRITE_CHECK` 等。

---

## 4. 退出码

以子进程 **`python admin_smoke_test.py`** 的退出码为准（通常 `0` 为通过，非 `0` 为失败）。PowerShell 会透传 `LASTEXITCODE`。

---

## 5. 与总入口、CI 的关系

- **总入口**：`scripts/run_all_checks.ps1` 会顺序调用 admin 与 SEO；说明见 **[README_run_all_checks.md](README_run_all_checks.md)**。
- **GitHub Actions**：仓库 [**`.github/workflows/ci.yml`**](../.github/workflows/ci.yml) 中对 `admin_smoke_test.py` 执行 `--version` / `--list-checks`，并对 **`run_admin_smoke.ps1`** 执行 `-Version`（不依赖已部署站点）。总览见 **[README_PHASE1.md](../README_PHASE1.md)**「§6」与 **[README_tools_quickstart.md](README_tools_quickstart.md)**「§5」。

---

## 6. Windows PowerShell 与编码

`scripts/run_admin_smoke.ps1` 应以 **UTF-8 带 BOM** 保存。若在 **Windows PowerShell 5.1** 下出现乱码或异常，请对照 **[README_run_all_checks.md](README_run_all_checks.md)** 的「§3.1 排障（UTF-8 BOM）」。

`TOOL_VERSION`（Python）与 `$scriptVersion`（本 `.ps1`）须一致；维护说明见 **[README_tools_quickstart.md](README_tools_quickstart.md)**「§8」。

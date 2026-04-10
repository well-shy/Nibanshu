# `scripts/` 运维脚本目录

本目录包含后台冒烟、SEO 健康检查、总入口编排及环境模板。**日常优先阅读**：[**README_tools_quickstart.md**](README_tools_quickstart.md)（命令与 CI 一页速查）。  
同目录下 [**README_run_all_checks.md**](README_run_all_checks.md) 等专项说明文首亦指向仓库根 **[docs/project-management/README.md](../docs/project-management/README.md)**（文首含导读）与 **[README_PHASE1.md](../README_PHASE1.md)**。  
仓库根 **[docs/project-management/README.md](../docs/project-management/README.md)** 文首有导读；另有「战略与 SEO」「调性与商业化」「决策」「执行、验收与复盘」「M8 商业化预留」等节选链接，便于从首页直达常用文档。

**本地 API 端口约定**：开发与冒烟/SEO 脚本默认均为 **`http://127.0.0.1:8000`**（与 `admin_smoke_test.py`、`seo_health_check.py`、`run_*_smoke.ps1` 默认值一致）。启动示例：`uvicorn app.main:app --reload --host 127.0.0.1 --port 8000`。若本机 8000 被占用，可改用其他端口，并在 `scripts/env.smoke.local` 中设置 `SMOKE_BASE_URL`、在 `scripts/env.seo.local` 中设置 `SEO_BASE_URL`（或总入口 `-AdminBaseUrl` / `-SeoBaseUrl`），与本地服务保持一致。

---

## 文档索引

| 文档 | 内容 |
|------|------|
| [**README_tools_quickstart.md**](README_tools_quickstart.md) | 推荐命令、常见场景、CI、排障、**§8 版本号对齐** |
| [**README_run_all_checks.md**](README_run_all_checks.md) | 总入口 `run_all_checks.ps1` 参数、汇总 JSON、§3.1 编码排障 |
| [**README_admin_smoke.md**](README_admin_smoke.md) | Admin 冒烟与 `run_admin_smoke.ps1` |
| [**README_seo_health_check.md**](README_seo_health_check.md) | SEO 检查与 `run_seo_health.ps1` |

---

## 入口脚本（PowerShell）

| 文件 | 说明 |
|------|------|
| **`run_all_checks.ps1`** | 顺序执行 Admin + SEO；`-Version`、`-ListChecks`、`-DryRun` 等 |
| **`run_admin_smoke.ps1`** | 调用 `admin_smoke_test.py` |
| **`run_seo_health.ps1`** | 调用 `seo_health_check.py` |

均为 **UTF-8 带 BOM**（Windows PowerShell 5.1）。版本号与对应 `.py` 的 `TOOL_VERSION` 对齐规则见 [**README_tools_quickstart.md**](README_tools_quickstart.md)「§8」。

---

## Python 子脚本

| 文件 | 说明 |
|------|------|
| **`admin_smoke_test.py`** | 管理后台 API 冒烟 |
| **`seo_health_check.py`** | 站点 SEO 技术检查 |

---

## 环境模板（复制为 `*.local`）

| 模板 | 用途 |
|------|------|
| **`env.smoke.example`** → `env.smoke.local` | Admin 冒烟 `SMOKE_*` |
| **`env.seo.example`** → `env.seo.local` | SEO `SEO_*` |
| **`env.all_checks.example`** → `env.all_checks.local` | 总入口 `ALL_CHECKS_*` |

---

## CI

仓库 [**`.github/workflows/ci.yml`**](../.github/workflows/ci.yml)（文件头注释指向 **§8**）在 Windows Runner 上先 `pip install -r requirements.txt`，再做 `compileall`、各入口 `-Version` / `--version` / `-ListChecks` / `--list-checks`，**不依赖已部署站点**。总览亦见项目根目录 **[README_PHASE1.md](../README_PHASE1.md)**「§6」。

使用 Git 时：仓库根 **[`.gitignore`](../.gitignore)** 会忽略 `.venv/`、`scripts/env.*.local`、`artifacts/`、`scripts/reports/` 等；勿将含密钥的 `*.local` 提交远端。

---

## Phase1 仓库根文档（交叉引用）

| 文档 | 与本目录关系 |
|------|----------------|
| **[docs/project-management/README.md](../docs/project-management/README.md)**（仓库根） | 克隆/GitHub 首页轻量入口（文首含导读）；指向 Phase1 总导航、快速开始与本目录 |
| **[README_PHASE1.md](../README_PHASE1.md)**「§6」 | 回归与运维工具总览（含本目录文件列表） |
| [**docs/non-release/EXECUTION_CONTROL_BOARD.md**](../docs/non-release/EXECUTION_CONTROL_BOARD.md)「§8」 | 回归与 CI 兜底（执行保障） |
| [**docs/project-management/phase/PHASE1_ACCEPTANCE_CHECKLIST.md**](../docs/project-management/phase/PHASE1_ACCEPTANCE_CHECKLIST.md)「§J」 | 运维与回归脚本验收打勾 |
| [**docs/project-management/phase/PHASE1_EXECUTION_TASKBOARD.md**](../docs/project-management/phase/PHASE1_EXECUTION_TASKBOARD.md)「§3」 | 每周节奏；文档首段含仓库 **[docs/project-management/README.md](../docs/project-management/README.md)**、**[README_PHASE1.md](../README_PHASE1.md)** 与本目录索引；发版前对照 §J |
| [**QUICKSTART_PHASE1.md**](../QUICKSTART_PHASE1.md) | 快速开始中含 **[docs/project-management/README.md](../docs/project-management/README.md)** 索引 |
| **[`.gitignore`](../.gitignore)** | Git 忽略规则（`.venv/`、`scripts/env.*.local`、`artifacts/`、`scripts/reports/` 等）；勿提交含密钥的 `*.local` |

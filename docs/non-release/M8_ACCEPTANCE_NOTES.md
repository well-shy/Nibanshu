# 泥板书 Nibanshu：M8 商业化预留验收说明（Phase1）

目标：确认“可配置、可回滚、不可误投放”三件事全部成立。  
范围：仅预留，不进行真实广告投放。  
导航：仓库根 **[docs/project-management/README.md](../project-management/README.md)**（文首含导读）；Phase1 总导航 **[README_PHASE1.md](../../README_PHASE1.md)**（验收层见「§4」）；运维脚本 **[scripts/README.md](../../scripts/README.md)**。

---

## 1) 验收前置

- 已完成数据库迁移（包含 `monetization_slots` 表）
- 管理员账号可正常登录 `admin` 页面
- 前端页面可访问：`/`、`/article_detail`、`/article_author`

---

## 2) 接口验收（后端）

### A. 公开配置接口

- 请求：`GET /api/v1/monetization/slots`
- 预期：
  - 返回 `code=200`
  - 返回 `data.enabled=false`（Phase1 强制关闭）
  - 返回 4 个槽位键：
    - `home_top_banner`
    - `home_feed_inline_1`
    - `article_inline_mid`
    - `author_top_banner`

### B. 管理员读取接口

- 请求：`GET /api/v1/monetization/admin/slots`（需管理员 token）
- 预期：
  - 返回 `code=200`
  - 每个槽位含 `slot_key/slot_name/page/enabled/label/placeholder_text/sort`

### C. 管理员更新接口

- 请求：`PUT /api/v1/monetization/admin/slot/{slot_key}`
- 建议 body：
  - `{"enabled":true,"label":"赞助","placeholder_text":"示例占位","sort":15}`
- 预期：
  - 返回 `code=200`
  - 再次读取管理员接口可见修改后的值
  - 再次读取公开接口仍应 `data.enabled=false`

---

## 3) 页面验收（前端）

### A. 管理后台

- 进入 `admin` 页面，切换到“商业位配置”标签
- 预期：
  - 可看到槽位列表
  - 点击“编辑”可更新启用状态、文案、排序
  - 保存后列表刷新并显示新值

### B. 前台页面占位

- 分别打开：`/`、`/article_detail`、`/article_author`
- 预期：
  - 即使单槽位启用，页面默认仍不展示真实广告（Phase1 总开关关闭）
  - 槽位容器存在但不会破坏正文主阅读路径
  - 商业占位样式带清晰标识徽标（广告/赞助）

---

## 4) 防误投放验收（安全）

- 在浏览器控制台检查页面脚本：
  - 若存在广告平台脚本（如 `googlesyndication`/`doubleclick`）应被阻断
- 预期：
  - 控制台可见 Phase1 policy 的阻断提示
  - 页面无真实广告渲染

---

## 5) 回滚演练（必须做一次）

- 步骤：
  1. 在后台将任意槽位 `enabled=true`
  2. 刷新前台页面确认仍不投放
  3. 将该槽位恢复 `enabled=false`
- 预期：
  - 全程不出现真实广告内容
  - 配置可即时回退，页面无异常

---

## 6) 通过标准（Go）

- 接口读写全部通过
- 前台不误投放
- 回滚演练通过
- 与 **[docs/project-management/phase/PHASE1_ACCEPTANCE_CHECKLIST.md](../project-management/phase/PHASE1_ACCEPTANCE_CHECKLIST.md)** 的 M8 条目一致

若任意一项失败：判定 M8 未通过，需修复后复验。

---

## 7) 一键验收命令（可复制）

### A. 最小通过路径（只读，不改配置）

Linux / macOS:

```bash
python scripts/admin_smoke_test.py \
  --token <JWT> \
  --health-first \
  --strict \
  --include 商业位公开配置,商业位管理员配置 \
  --summary-only
```

PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 `
  -Token "<JWT>" `
  -HealthFirst `
  -Strict `
  -Include "商业位公开配置,商业位管理员配置" `
  -SummaryOnly
```

### B. 完整通过路径（含写入回滚）

Linux / macOS:

```bash
python scripts/admin_smoke_test.py \
  --token <JWT> \
  --health-first \
  --strict \
  --include 商业位 \
  --enable-monetization-write-check \
  --summary-only
```

PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 `
  -Token "<JWT>" `
  -HealthFirst `
  -Strict `
  -Include "商业位" `
  -EnableMonetizationWriteCheck `
  -SummaryOnly
```

### C. 使用环境变量（推荐）

1. 复制模板：`copy scripts\env.smoke.example scripts\env.smoke.local`  
2. 在 `env.smoke.local` 填写 `SMOKE_ADMIN_TOKEN`  
3. 若要执行写入回滚，加上：`SMOKE_ENABLE_MONETIZATION_WRITE_CHECK=true`  
4. 执行：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 `
  -HealthFirst `
  -Strict `
  -Include "商业位" `
  -SummaryOnly
```

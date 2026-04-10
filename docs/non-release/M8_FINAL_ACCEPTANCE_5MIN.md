# 泥板书 Nibanshu：M8 最终验收顺序（5分钟版）

目标：5分钟内判断 M8 是否可通过。  
原则：先只读验证，再执行写入回滚，最后人工页面确认。  
导航：仓库根 **[docs/project-management/README.md](../project-management/README.md)**（文首含导读）；Phase1 总导航 **[README_PHASE1.md](../../README_PHASE1.md)**（验收层见「§4」）；运维脚本 **[scripts/README.md](../../scripts/README.md)**。

---

## Step 1（1分钟）：只读快速检查

PowerShell：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 `
  -HealthFirst `
  -Strict `
  -Include "商业位公开配置,商业位管理员配置" `
  -SummaryOnly
```

通过标准：输出中“商业位公开配置/商业位管理员配置”为 `OK`。

---

## Step 2（2分钟）：写入回滚检查

PowerShell：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 `
  -HealthFirst `
  -Strict `
  -Include "商业位" `
  -EnableMonetizationWriteCheck `
  -SummaryOnly
```

通过标准：输出中“商业位写入回滚”为 `OK`，无 `FAIL`。

---

## Step 3（2分钟）：页面人工确认

打开三个页面：`/`、`/article_detail`、`/article_author`

检查点：
- 页面无真实广告投放内容
- 商业位占位不会破坏正文主路径
- 管理后台“商业位配置”可正常读取与编辑

---

## 最终判定

同时满足以下条件，可判定 M8 通过：
- Step 1 通过
- Step 2 通过
- Step 3 通过

若任一步失败，回到 **[docs/non-release/M8_ACCEPTANCE_NOTES.md](M8_ACCEPTANCE_NOTES.md)** 对应章节排查后复验。

# Final Commit Commands

以下命令按当前文档重组后的目录结构编写（PowerShell 可直接执行）。

```powershell
# 1) 进入项目
cd "d:\009-web\007-Nibanshu-v1.7\Nibanshu"

# 2) 暂存变更
git add README.md README_PHASE1.md
git add docs/README.md
git add docs/project-management
git add docs/non-release

# 3) 提交（PowerShell 兼容写法）
$msg = @"
chore(docs): reorganize planning and non-release documentation

Group project-management docs into structured subfolders and move non-release references to docs/non-release.
Add unified index pages and normalize cross-file links for stable navigation.
"@
git commit -m $msg
```

如果你只想查看将提交的文件：

```powershell
git status --short
```

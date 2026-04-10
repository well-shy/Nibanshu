# 泥板书 Nibanshu：总控执行看板（90天）

本看板整合三条主线：
- SEO 最大化
- 精品调性与阅读体验
- 盈利预留与商业边界

轻量入口：仓库根 **[docs/project-management/README.md](../project-management/README.md)**（文首含导读）；Phase1 总导航：**[README_PHASE1.md](../../README_PHASE1.md)**（执行层见「§3」）；运维脚本：**[scripts/README.md](../../scripts/README.md)**。

---

## 1. 执行优先级（总原则）

1. **先 SEO 基础设施**（没有流量入口，后续都放大不了）
2. **再体验差异化**（形成品牌心智与复访）
3. **最后商业化试投**（以信任为前提）

---

## 2. 依赖关系图（逻辑）

- SEO基础结构完成  
  -> 才能稳定获取自然流量  
  -> 才能验证阅读体验优化是否有效  
  -> 才能进行商业化试投并看真实效果

- 非评论共鸣体系（轻反馈+思考笔记）  
  -> 提升停留/复访  
  -> 反向增强 SEO 行为信号  
  -> 为后期商业化提供高质量用户基础

---

## 3. 分阶段总控（按月）

## 第1月：结构月（流量地基）

### 主目标
- 完成可索引、可理解、可追踪的站点结构。

### 三线任务
- SEO线：页面类型与索引策略固定
- 体验线：首页与文章页阅读路径固定
- 商业线：商业边界和标识规范固定

### 阶段验收
- 可形成“页面 -> 关键词 -> 流量”映射关系
- 首页与文章页不再结构性反复

---

## 第2月：差异月（品牌与留存）

### 主目标
- 建立“非评论共鸣机制”和精品阅读体验。

### 三线任务
- SEO线：主题集群与内链闭环
- 体验线：轻反馈 + 私有思考笔记 + 作者页完善
- 商业线：统计口径就位，形成灰度预案

### 阶段验收
- 阅读停留、二跳、复访出现正向趋势
- 产品调性稳定，不被社交噪音稀释

---

## 第3月：验证月（可变现不破坏体验）

### 主目标
- 在品牌边界内验证商业可行性。

### 三线任务
- SEO线：高曝光低点击页面优化
- 体验线：读者来信（单向）与精选机制
- 商业线：低风险位小流量试投 + 回滚机制

### 阶段验收
- 收益有提升且体验指标不恶化
- 形成“收益 vs 体验”月复盘机制

---

## 4. 里程碑与门禁（Go / No-Go）

## M1（第4周）
- Go 条件：
  - 核心页面索引逻辑清晰
  - 站点结构稳定
- No-Go 信号：
  - 页面职责混乱，仍频繁返工

## M2（第8周）
- Go 条件：
  - 非评论共鸣机制已形成
  - 停留与复访有改善
- No-Go 信号：
  - 功能有但使用率低，缺乏用户价值

## M3（第12周）
- Go 条件：
  - 商业试投不明显伤害体验
  - 可复制的投放策略形成
- No-Go 信号：
  - 跳出率明显上升、复访下降

---

## 5. 指标看板（每周更新）

### SEO看板
- 索引页数量
- 核心词曝光与点击
- 页面抓取健康度

### 体验看板
- 人均阅读篇数
- 停留时长
- 二跳率
- 思考笔记使用率

### 商业看板（试投后）
- 广告曝光/点击/CTR
- 投放页面停留变化
- 跳出与复访变化

---

## 6. 需求评审评分卡（上线前必须过）

每个功能按 10 分打分：
- SEO增益（0-3）
- 调性一致（0-3）
- 商业预留（0-2）
- 实施可控（0-2）

规则：
- >=8：优先
- 6-7：排队
- <=5：重构需求或不做

---

## 7. 决策节奏（防止跑偏）

- 每周：战术复盘（指标变化、问题清单）
- 每月：战略复盘（是否偏离三条主线）
- 每阶段结束：是否进入下一阶段的 Go / No-Go 决策

---

## 8. 回归与 CI 兜底（执行保障）

- **仓库入口**：克隆/GitHub 首页见仓库根 **[docs/project-management/README.md](../project-management/README.md)**（文首含导读；指向 Phase1 文档与 **[scripts/README.md](../../scripts/README.md)**）。
- **本地 / 上线前**：优先用 **[scripts/run_all_checks.ps1](../../scripts/run_all_checks.ps1)** 一键跑 admin + SEO；分模块命令与排障顺序见 **[scripts/README_tools_quickstart.md](../../scripts/README_tools_quickstart.md)**；目录索引见 **[scripts/README.md](../../scripts/README.md)**。
- **GitHub**：[**`.github/workflows/ci.yml`**](.github/workflows/ci.yml) 在 Windows Runner 上先 `pip install -r requirements.txt`，再执行 `compileall app` + `compileall scripts`、`run_all_checks.ps1 -Version` / `-ListChecks`、`admin_smoke_test.py` / `seo_health_check.py` 的 `--version` / `--list-checks`、`run_admin_smoke.ps1` / `run_seo_health.ps1` 的 `-Version`（**无需启动站点**）；总览见 **[README_PHASE1.md](../../README_PHASE1.md)**「§6」。
- **Git 忽略规则**：[**`.gitignore`**](.gitignore)（`scripts/env.*.local`、`.venv/`、`artifacts/`、`scripts/reports/` 等）；说明见 **[scripts/README.md](../../scripts/README.md)**「CI」节后。
- **Admin 专项说明**：[scripts/README_admin_smoke.md](../../scripts/README_admin_smoke.md)；**SEO 专项说明**：[scripts/README_seo_health_check.md](../../scripts/README_seo_health_check.md)。
- **验收打勾**：发版前可对照 **[docs/project-management/phase/PHASE1_ACCEPTANCE_CHECKLIST.md](../project-management/phase/PHASE1_ACCEPTANCE_CHECKLIST.md)**「§J」逐项勾选（与上述 CI / 文档一致）。
- **版本维护**：升级运维子脚本时，Python `TOOL_VERSION` 与 PowerShell `$scriptVersion` 对齐规则见 **[scripts/README_tools_quickstart.md](../../scripts/README_tools_quickstart.md)**「§8」。


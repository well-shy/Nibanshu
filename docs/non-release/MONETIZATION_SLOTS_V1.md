# 泥板书 Nibanshu：商业化槽位预留规范（V1）

目标：Phase1 只做预留，不做实际广告投放。  
原则：默认关闭、可灰度、可回滚、可标识。  
导航：仓库根 **[docs/project-management/README.md](../project-management/README.md)**（文首含导读）；Phase1 总导航 **[README_PHASE1.md](../../README_PHASE1.md)**（战略层见「§1」）；运维脚本 **[scripts/README.md](../../scripts/README.md)**。

---

## 1. 槽位命名规则

- `home_top_banner`：首页顶部横幅位
- `home_feed_inline_1`：首页信息流首个插入位
- `article_inline_mid`：文章详情中段位
- `author_top_banner`：作者页顶部横幅位

---

## 2. 状态规则

- 默认 `enabled=false`
- 仅当进入商业试投阶段才允许开启
- 页面必须支持“无投放时不留空白占位”

---

## 3. 风险控制

- 任何槽位开启都应支持一键全站关闭（回滚）
- 商业内容必须显式标识（广告/赞助）
- 禁止插入到影响阅读主路径的位置
- Phase1 禁止真实广告脚本投放（如 Google AdSense 脚本）

---

## 4. Phase1 执行口径

- 本阶段仅完成：
  - 槽位定义
  - 前端渲染入口
  - 默认关闭配置
  - 后台可配置接口与管理面板（仅配置，不投放）
- 本阶段不完成：
  - 广告平台接入
  - 真实投放与收益统计

---

## 5. 接口约定（V1）

- 公开读取：`GET /api/v1/monetization/slots`
- 管理员读取：`GET /api/v1/monetization/admin/slots`
- 管理员更新：`PUT /api/v1/monetization/admin/slot/{slot_key}`

说明：公开接口返回结构中总开关在 Phase1 固定为关闭，避免误投放。

---

## 6. 前端渲染规则（V1）

- 每个槽位渲染时必须展示商业标识徽标（`广告`/`赞助`）
- 每个槽位容器应带 `data-slot-policy="phase1-no-delivery"` 标记
- 命中禁插区规则时，槽位应自动不渲染
- 页面检测到真实广告脚本时应阻断（Phase1 保护策略）


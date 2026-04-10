# 泥板书 Nibanshu：商业位设置说明书

本文说明**商业位（商业化槽位）**涉及的全部代码位置、数据与接口、后台操作步骤、前台生效条件及扩展方式。战略与边界类说明仍以 `docs/non-release/MONETIZATION_SLOTS_V1.md`、`MONETIZATION_RESERVE_BLUEPRINT.md` 为准。

---

## 1. 功能概述

- 商业位用于在指定页面预留**可配置的占位区域**，展示**标识文案**（如「广告」「赞助」）与**占位说明文字**。
- **当前实现不接第三方广告 SDK**；页面脚本会拦截常见广告域名脚本（见 `static/js/monetization.js`）。
- **总开关逻辑**：公开接口中的 `enabled` 为 `true` 当且仅当**至少有一个槽位**在数据库中为启用状态；前台是否展示某一位置还需该槽位自身 `enabled` 为 `true`，且模板中存在对应 `data-ad-slot` 节点。

---

## 2. 代码清单（审查用）

| 层级 | 路径 | 职责 |
|------|------|------|
| 路由注册 | `app/main.py` | `include_router(monetization_router.router, prefix=API_PREFIX)` |
| API | `app/api/v1/monetization_router.py` | `GET /slots`（公开）、`GET/PUT admin/...`（管理员） |
| 校验模型 | `app/schemas/monetization_schema.py` | `ALLOWED_SLOT_KEYS`、`MonetizationSlotUpdate`（可更新字段与校验） |
| 数据访问 | `app/crud/crud_monetization.py` | 默认槽位种子、`ensure_default_slots`、`get_public_config`、`update_slot` |
| ORM | `app/models/monetization_slot_model.py` | 表 `monetization_slots` 字段定义 |
| 迁移 | `alembic/versions/e6f7a8b9c0d1_create_monetization_slots_table.py` | 建表 |
| Alembic 模型导入 | `alembic/env.py` | 导入 `MonetizationSlot` 供迁移识别 |
| 前台脚本 | `static/js/monetization.js` | 拉取公开配置、按规则渲染/隐藏槽位、`window.MonetizationSlots` |
| 文章详情 | `templates/article_detail.html` | `data-ad-slot="article_inline_mid"`、引入脚本、调用 `renderAllSlots()` |
| 作者页 | `templates/article_author.html` | `data-ad-slot="author_top_banner"`、同上 |
| 管理后台 | `templates/admin.html` | 「商业位配置」面板、`loadMonetizationSlots` / `editMonetizationSlot` |
| 自动化 | `scripts/admin_smoke_test.py` | 商业位 GET/PUT 冒烟（可选写入回滚） |

---

## 3. 数据库

- **表名**：`monetization_slots`
- **主要字段**：`slot_key`（唯一）、`slot_name`、`page`、`enabled`、`label`、`placeholder_text`、`image_url`、`link_url`、`sort`、`updated_by`、`created_at`、`updated_at`
- **迁移**：`alembic/versions/c1d2e3f4b5a6_monetization_slot_image_link.py` 增加 `image_url`、`link_url`
- **初始化**：首次调用 `get_slots` / `get_public_config` / 管理端列表时，会通过 `ensure_default_slots` **自动插入**缺失的默认行（见下表 `slot_key`），无需手工建 4 行（除非迁移未执行）。

---

## 4. 槽位键与页面对照

| `slot_key` | 默认名称 | `page` 标识 | 模板中是否有 DOM 占位 |
|------------|----------|-------------|------------------------|
| `home_top_banner` | 首页顶部横幅位 | `index` | **是**（`templates/index.html`，分类筛选上方） |
| `home_feed_inline_1` | 首页信息流插入位 | `index` | **是**（`templates/index.html`，「新内容」标题与列表之间） |
| `article_inline_mid` | 文章页中段位 | `article_detail` | **是**（`article_detail.html`） |
| `author_top_banner` | 作者页顶部横幅位 | `article_author` | **是**（`article_author.html`） |

**合法键集合**（与后端校验一致，不可随意改 `slot_key` 字符串）：定义于 `app/schemas/monetization_schema.py` 的 `ALLOWED_SLOT_KEYS`。

### 4.1 测试用展示示例（默认占位文案）

新建库或未写过自定义文案时，`app/crud/crud_monetization.py` 中 `DEFAULT_SLOTS` 与 `static/js/monetization.js` 默认配置已带**可区分槽位**的【示例】文案与徽标（`示例·横幅` 等）。在后台将对应槽位 **启用** 并保存后，到下列页面刷新即可验收：

| `slot_key` | 打开页面 | 版式位置 |
|------------|----------|----------|
| `home_top_banner` | `/` | 首页主标题区下方、分类筛选上方 |
| `home_feed_inline_1` | `/` | 「新内容」标题下、文章列表上 |
| `article_inline_mid` | `/article_detail?id=…` | 正文 `#articleContent` 与「写阅读笔记」之间 |
| `author_top_banner` | `/article_author?id=…` | 作者名与简介上方 |

**若数据库里早已存在四条槽位记录**（首次迁移时插入），默认文案可能仍是旧版短句；可在 `/admin` → 商业位配置 → 编辑，把「标识文案」「占位文案」改成与 `DEFAULT_SLOTS` 一致，或按上表自行撰写。仅改代码中的 `DEFAULT_SLOTS` **不会**自动覆盖已有数据库行。

---

## 5. HTTP API

前缀均为 `API_V1_PREFIX`（默认 `/api/v1`）。

### 5.1 公开读取（无需登录）

- **方法/路径**：`GET /api/v1/monetization/slots`
- **响应 `data` 结构**：
  - `enabled`：`boolean`，任一键位启用则为 `true`
  - `slots`：对象，键为 `slot_key`，值为 `{ enabled, label, placeholder_text, image_url, link_url }`

### 5.2 管理员读取

- **方法/路径**：`GET /api/v1/monetization/admin/slots`
- **鉴权**：管理员 JWT（与其它管理接口一致，见 `get_current_admin`）

### 5.3 管理员更新

- **方法/路径**：`PUT /api/v1/monetization/admin/slot/{slot_key}`
- **鉴权**：管理员 JWT
- **Body（JSON，至少一项）**：
  - `enabled`：`boolean`，可选
  - `label`：`string`，可选，去空格后非空，**最长 20 字符**
  - `placeholder_text`：`string`，可选，**最长 500 字符**（有头图时多显示在图片下方）
  - `image_url`：`string`，可选，**最长 1024**；**https://…** 或 **`/static/` 开头的本站路径**；空字符串清除
  - `link_url`：`string`，可选，规则同 `image_url`；有头图时通常包住整张图；无头图时可单独作为文字链；空字符串清除
  - `sort`：`integer`，可选
- **错误**：`slot_key` 不在白名单 → 400；槽位不存在 → 404；无可更新字段 → 400

开发环境下可在 `/docs` 查看 OpenAPI 说明。

### 5.4 赞助刊例与联盟披露（静态页）

- **路径**：`/sponsor`（`templates/sponsor.html`），侧栏与首页页脚含入口「赞助与合作」。
- **用途**：向品牌方展示商业位刊例表与商务邮箱；向作者提供文内联盟推广披露 **HTML 示例** 与链接 `rel` 建议。
- **文内样式**：正文容器为 `.post-content` 时，使用 `class="nbs-affiliate-note"` 的段落由 `static/css/common.css` 统一样式。

---

## 6. 管理后台操作步骤

1. 使用**管理员账号**访问 `/admin`。
2. 点击 **「商业位配置」**。
3. 点击某一行的 **「编辑」**，按弹窗依次输入：
   - 是否启用：`1` 启用 / `0` 关闭
   - 标识文案：如 `广告`、`赞助`
   - 占位文案：说明文字（有头图时多显示在图片下方；可留空仅展示图）
   - 主视觉/头图 URL：`https://…` 或 `/static/…`（留空清除）
   - 跳转 URL：可选（留空清除）
   - 排序：整数
4. 保存后列表刷新；前台用户需**刷新**已打开的详情页/作者页方可看到最新配置。

---

## 7. 前台展示条件（同时满足）

1. 公开接口 `GET /api/v1/monetization/slots` 返回的 **`enabled` 为 `true`**（至少一个槽位在库中为启用）。
2. 该槽位在 `slots[slot_key].enabled` 为 **`true`**。
3. 当前页面 HTML 中存在 **`data-ad-slot="<slot_key>"`** 的节点（且脚本已执行 `MonetizationSlots.renderAllSlots()`）。
4. `monetization.js` 中 **`SLOT_RULES`** 未将该容器判为「禁止区域」（例如文章位不得落在正文首段等选择器内）。

首页两个槽位已与 `index.html` 及 `monetization.js` 接通；启用后刷新首页即可看到示例区块。

---

## 8. 前端脚本行为摘要（`monetization.js`）

- 拉取公开配置后合并到默认槽位表。
- `renderAllSlots()`：注入样式、为占位节点加 `data-slot-policy`、移除常见广告外链脚本、再按槽位渲染。
- 展示内容：徽标为 `label`；若 `image_url` 合法则渲染 `<img>`（`max-height` 约 240px，`object-fit: cover`），若同时有 `link_url` 则图片外包一层 `<a rel="nofollow sponsored noopener" target="_blank">`；`placeholder_text` 在有图时显示在图下，无图时与纯文模式一致。
- **输出转义**：动态文案经 HTML 转义后再写入，降低 XSS 风险（配置仍仅应由可信管理员修改）。

---

## 9. 扩展与接入真实广告

1. **新槽位**：在 `ALLOWED_SLOT_KEYS`、`DEFAULT_SLOTS`、`monetization.js` 的 `DEFAULT_CONFIG.slots` 与 `SLOT_RULES` 中**同步**增加同名 `slot_key`，并在目标模板增加对应 `data-ad-slot`。
2. **真实投放**：在 `renderSlot` 内根据 `slotId` 与业务规则替换为广告位脚本或 iframe；需自行评估合规与 CSP；若移除了 `enforceNoDeliveryInPhase1` 中的拦截逻辑，应同步更新注释与安全策略。

---

## 10. 验收与脚本

- 说明与命令示例见：`docs/non-release/M8_ACCEPTANCE_NOTES.md`
- 冒烟：`scripts/admin_smoke_test.py`（含商业位 GET；可选 `--enable-monetization-write-check` 做 PUT 回滚测试）

---

## 11. 审查结论摘要

| 项 | 结论 |
|----|------|
| 首页两槽位 | 已在 `index.html` 挂载 `data-ad-slot` 并在 `DOMContentLoaded` 调用 `renderAllSlots()`。 |
| 总开关 | 由「是否存在任一启用槽位」推导，**无单独全局配置项**。 |
| 安全 | 管理员接口需管理员权限；前台展示路径已对动态文案做 HTML 转义。 |
| 第三方广告 | 默认**不加载**常见广告脚本；接入时需自行放开并实现。 |

---

## 12. 相关文档

- `docs/non-release/MONETIZATION_SLOTS_V1.md`：槽位产品/合规规范  
- `docs/non-release/MONETIZATION_RESERVE_BLUEPRINT.md`：商业化节奏与边界  
- `README_PHASE1.md`：仓库导航（含 M8 商业化预留条目）

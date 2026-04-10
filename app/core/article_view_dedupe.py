"""
文章详情阅读量去重（匿名）：

- **未登录**：依赖 Cookie `nibanshu_vc`，同浏览器在时间窗口内重复打开同一篇不重复 +1。
- **已登录**：由表 `article_view_user_dedupe` 按 user_id + article_id 记录上次计次时间（见
  `crud_article_view_user_dedupe`），窗口与 `VIEW_DEDUPE_SECONDS` 一致；不再依赖该 Cookie 做去重。

爬虫/多 UA 仍可多次计数，需另行限流。
"""
from __future__ import annotations

import time
from typing import Dict, Optional

VIEW_COOKIE_NAME = "nibanshu_vc"
# 与上次计次间隔小于该秒数则视为同一会话内重复打开，不 +1
VIEW_DEDUPE_SECONDS = 3600
# 单 Cookie 内保留的「文章 id → 上次计次时间戳」条数上限
MAX_PAIRS = 48
# Cookie 存活时间（秒），应大于浏览习惯窗口
COOKIE_MAX_AGE = 86400 * 14


def parse_view_cookie(raw: Optional[str]) -> Dict[int, int]:
    if not raw or not str(raw).strip():
        return {}
    out: Dict[int, int] = {}
    for part in raw.split(","):
        part = part.strip()
        if ":" not in part:
            continue
        a, b = part.split(":", 1)
        try:
            aid = int(a.strip())
            ts = int(b.strip())
            out[aid] = ts
        except ValueError:
            continue
    return out


def should_count_new_view(
    article_id: int, seen: Dict[int, int], now: Optional[int] = None
) -> bool:
    now = now or int(time.time())
    ts = seen.get(article_id)
    if ts is None:
        return True
    return (now - ts) >= VIEW_DEDUPE_SECONDS


def merge_view_cookie(
    article_id: int, seen: Dict[int, int], now: Optional[int] = None
) -> str:
    now = now or int(time.time())
    merged = dict(seen)
    merged[article_id] = now
    cutoff = now - 86400 * 14
    pruned = {k: v for k, v in merged.items() if v >= cutoff}
    items = sorted(pruned.items(), key=lambda x: -x[1])[:MAX_PAIRS]
    return ",".join(f"{k}:{v}" for k, v in items)

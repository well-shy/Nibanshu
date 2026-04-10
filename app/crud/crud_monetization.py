from datetime import datetime, UTC
from typing import List, Dict
from sqlalchemy.orm import Session

from app.models.monetization_slot_model import MonetizationSlot


# 占位文案：便于后台开启后肉眼区分各槽位（测试/验收）；线上可改为正式文案
DEFAULT_SLOTS = [
    {
        "slot_key": "home_top_banner",
        "slot_name": "首页顶部横幅位",
        "page": "index",
        "enabled": False,
        "label": "示例·横幅",
        "placeholder_text": "【示例】首页顶部横幅位：通栏展示位，适合品牌横幅或活动头图；正式投放可换图或自定义 HTML。",
        "sort": 10,
    },
    {
        "slot_key": "home_feed_inline_1",
        "slot_name": "首页信息流插入位",
        "page": "index",
        "enabled": False,
        "label": "示例·信息流",
        "placeholder_text": "【示例】首页信息流插入位：位于「新内容」列表上方，适合原生图文推广或专题入口。",
        "sort": 20,
    },
    {
        "slot_key": "article_inline_mid",
        "slot_name": "文章页中段位",
        "page": "article_detail",
        "enabled": False,
        "label": "示例·文中",
        "placeholder_text": "【示例】文章页中段：位于正文与「写阅读笔记」之间，适合相关阅读、赞助说明或轻量推广。",
        "sort": 30,
    },
    {
        "slot_key": "author_top_banner",
        "slot_name": "作者页顶部横幅位",
        "page": "article_author",
        "enabled": False,
        "label": "示例·作者页",
        "placeholder_text": "【示例】作者页顶部：位于作者名与简介之上，适合作者合作、专栏赞助或品牌露出。",
        "sort": 40,
    },
]


def ensure_default_slots(db: Session) -> List[MonetizationSlot]:
    existing = {
        row.slot_key: row
        for row in db.query(MonetizationSlot).all()
    }
    changed = False
    for item in DEFAULT_SLOTS:
        if item["slot_key"] in existing:
            continue
        db.add(MonetizationSlot(**item))
        changed = True
    if changed:
        db.commit()
    return list(db.query(MonetizationSlot).order_by(MonetizationSlot.sort.asc(), MonetizationSlot.id.asc()).all())


def get_slots(db: Session) -> List[MonetizationSlot]:
    ensure_default_slots(db)
    return list(db.query(MonetizationSlot).order_by(MonetizationSlot.sort.asc(), MonetizationSlot.id.asc()).all())


def get_public_config(db: Session) -> Dict:
    slots = get_slots(db)
    slot_map = {
        item.slot_key: {
            "enabled": bool(item.enabled),
            "label": item.label or "广告",
            "placeholder_text": item.placeholder_text or "",
            "image_url": (item.image_url or "").strip(),
            "link_url": (item.link_url or "").strip(),
        }
        for item in slots
    }
    # 总开关：任一路由位开启则公开配置为开启（前端再与各槽位 enabled 与运算）
    global_enabled = any(v["enabled"] for v in slot_map.values())
    return {
        "enabled": global_enabled,
        "slots": slot_map,
    }


def update_slot(
    db: Session,
    slot_key: str,
    update_data: Dict,
    admin_id: int,
):
    slot = db.query(MonetizationSlot).filter(MonetizationSlot.slot_key == slot_key).first()
    if not slot:
        return None
    for key, value in update_data.items():
        setattr(slot, key, value)
    slot.updated_by = admin_id
    slot.updated_at = datetime.now(UTC)
    db.commit()
    db.refresh(slot)
    return slot

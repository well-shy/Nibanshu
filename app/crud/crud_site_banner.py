from datetime import datetime, UTC
from sqlalchemy.orm import Session

from app.models.site_banner_model import SiteBanner


DEFAULT_BANNERS = [
    {
        "banner_key": "home_main_banner",
        "banner_name": "首页主视觉",
        "page": "home",
        "title": "欢迎来到泥板书",
        "subtitle": "把我们的人生智慧，刻成泥板书。",
        "image_url": "",
        "link_url": "",
        "enabled": False,
        "sort": 0,
    }
]


def ensure_default_banners(db: Session) -> None:
    for item in DEFAULT_BANNERS:
        exists = db.query(SiteBanner).filter(SiteBanner.banner_key == item["banner_key"]).first()
        if exists:
            continue
        db.add(SiteBanner(**item))
    db.commit()


def get_public_banners(db: Session):
    ensure_default_banners(db)
    return db.query(SiteBanner).filter(SiteBanner.enabled == True).order_by(SiteBanner.sort.asc(), SiteBanner.id.asc()).all()


def get_admin_banners(db: Session):
    ensure_default_banners(db)
    return db.query(SiteBanner).order_by(SiteBanner.sort.asc(), SiteBanner.id.asc()).all()


def update_banner(db: Session, banner_key: str, data: dict, admin_id: int):
    ensure_default_banners(db)
    banner = db.query(SiteBanner).filter(SiteBanner.banner_key == banner_key).first()
    if not banner:
        return None
    for field in ("title", "subtitle", "image_url", "link_url", "enabled", "sort"):
        if field in data:
            setattr(banner, field, data[field])
    banner.updated_by = admin_id
    banner.updated_at = datetime.now(UTC)
    db.commit()
    db.refresh(banner)
    return banner

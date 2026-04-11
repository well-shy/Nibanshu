from datetime import datetime, UTC

from sqlalchemy.orm import Session

from app.models.site_setting_model import SiteSetting

KEY_SPONSOR_PAGE_ENABLED = "sponsor_page_enabled"


def ensure_site_settings(db: Session) -> None:
    row = db.query(SiteSetting).filter(SiteSetting.setting_key == KEY_SPONSOR_PAGE_ENABLED).first()
    if row is None:
        now = datetime.now(UTC)
        db.add(
            SiteSetting(
                setting_key=KEY_SPONSOR_PAGE_ENABLED,
                value_bool=True,
                created_at=now,
                updated_at=now,
            )
        )
        db.commit()


def is_sponsor_page_enabled(db: Session) -> bool:
    ensure_site_settings(db)
    row = db.query(SiteSetting).filter(SiteSetting.setting_key == KEY_SPONSOR_PAGE_ENABLED).first()
    return bool(row.value_bool) if row else True


def set_sponsor_page_enabled(db: Session, enabled: bool, admin_id: int) -> None:
    ensure_site_settings(db)
    row = db.query(SiteSetting).filter(SiteSetting.setting_key == KEY_SPONSOR_PAGE_ENABLED).first()
    if not row:
        return
    row.value_bool = enabled
    row.updated_by = admin_id
    row.updated_at = datetime.now(UTC)
    db.commit()

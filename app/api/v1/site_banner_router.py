from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_admin
from app.core.database import get_db
from app.crud.crud_site_banner import get_public_banners, get_admin_banners, update_banner
from app.models.user_model import User
from app.schemas.response_schema import success
from app.schemas.site_banner_schema import SiteBannerUpdate, ALLOWED_BANNER_KEYS
from app.schemas.site_feature_schema import SiteFeaturesPublic, SiteFeaturesUpdate
from app.crud.crud_site_setting import is_sponsor_page_enabled, set_sponsor_page_enabled


router = APIRouter(
    prefix="/site",
    tags=["站点配置"],
)


def dump_banner(item):
    return {
        "id": item.id,
        "banner_key": item.banner_key,
        "banner_name": item.banner_name,
        "page": item.page,
        "title": item.title,
        "subtitle": item.subtitle,
        "image_url": item.image_url,
        "link_url": item.link_url,
        "enabled": item.enabled,
        "sort": item.sort,
        "updated_by": item.updated_by,
        "updated_at": item.updated_at.isoformat() if item.updated_at else None,
    }


@router.get("/features", summary="站点功能开关（匿名可读，用于导航显隐等）")
def public_site_features(db: Session = Depends(get_db)):
    data = SiteFeaturesPublic(sponsor_page_enabled=is_sponsor_page_enabled(db))
    return success(data=data.model_dump(), msg="获取站点功能开关成功")


@router.get("/admin/features", summary="管理员读取站点功能开关")
def admin_get_site_features(
    _: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    data = SiteFeaturesPublic(sponsor_page_enabled=is_sponsor_page_enabled(db))
    return success(data=data.model_dump(), msg="获取站点功能开关成功")


@router.put("/admin/features", summary="管理员更新站点功能开关")
def admin_put_site_features(
    payload: SiteFeaturesUpdate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    set_sponsor_page_enabled(db, payload.sponsor_page_enabled, current_admin.id)
    data = SiteFeaturesPublic(sponsor_page_enabled=is_sponsor_page_enabled(db))
    return success(data=data.model_dump(), msg="站点功能开关已更新")


@router.get("/banners", summary="获取前台可用 Banner")
def public_site_banners(db: Session = Depends(get_db)):
    rows = get_public_banners(db)
    return success(data=[dump_banner(i) for i in rows], msg="获取站点Banner成功")


@router.get("/admin/banners", summary="管理员获取 Banner 配置")
def admin_site_banners(
        _: User = Depends(get_current_admin),
        db: Session = Depends(get_db)
):
    rows = get_admin_banners(db)
    return success(data=[dump_banner(i) for i in rows], msg="获取Banner配置成功")


@router.put("/admin/banner/{banner_key}", summary="管理员更新 Banner")
def admin_update_banner(
        banner_key: str,
        payload: SiteBannerUpdate,
        current_admin: User = Depends(get_current_admin),
        db: Session = Depends(get_db)
):
    if banner_key not in ALLOWED_BANNER_KEYS:
        raise HTTPException(status_code=400, detail="不支持的 banner_key")
    updated = update_banner(db, banner_key=banner_key, data=payload.model_dump(exclude_unset=True), admin_id=current_admin.id)
    if not updated:
        raise HTTPException(status_code=404, detail="Banner 不存在")
    return success(data=dump_banner(updated), msg="Banner 更新成功")

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.v1.deps import get_current_admin
from app.schemas.response_schema import success
from app.schemas.monetization_schema import MonetizationSlotUpdate, ALLOWED_SLOT_KEYS
from app.models.user_model import User
from app.crud.crud_monetization import get_slots, get_public_config, update_slot


router = APIRouter(
    prefix="/monetization",
    tags=["商业化预留"],
)


@router.get("/slots", summary="公开读取商业槽位配置（匿名可读）")
def public_get_slots(db: Session = Depends(get_db)):
    return success(data=get_public_config(db), msg="获取商业槽位配置成功")


@router.get("/admin/slots", summary="管理员读取商业槽位配置")
def admin_get_slots(
    _: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    rows = get_slots(db)
    data = [
        {
            "id": item.id,
            "slot_key": item.slot_key,
            "slot_name": item.slot_name,
            "page": item.page,
            "enabled": bool(item.enabled),
            "label": item.label,
            "placeholder_text": item.placeholder_text,
            "image_url": item.image_url,
            "link_url": item.link_url,
            "sort": item.sort,
            "updated_by": item.updated_by,
            "updated_at": item.updated_at.isoformat() if item.updated_at else None,
        }
        for item in rows
    ]
    return success(data=data, msg="获取槽位配置成功")


@router.put("/admin/slot/{slot_key}", summary="管理员更新商业槽位配置")
def admin_update_slot(
    slot_key: str,
    payload: MonetizationSlotUpdate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    slot_key = (slot_key or "").strip()
    if slot_key not in ALLOWED_SLOT_KEYS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="slot_key 不合法"
        )
    update_data = payload.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="至少提供一个可更新字段"
        )
    row = update_slot(db, slot_key=slot_key, update_data=update_data, admin_id=current_admin.id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="槽位不存在")
    return success(msg="槽位配置更新成功")

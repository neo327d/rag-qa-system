"""
系统配置路由：管理员读写 LLM/检索/连接配置等键值对。
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.config import SystemConfig
from app.schemas.common import ConfigUpdate, ConfigOut
from app.utils.auth import require_admin
from app.models.user import User

router = APIRouter(prefix="/config", tags=["系统配置"])


@router.get("", response_model=list[ConfigOut])
def get_config(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    """获取全部系统配置项（仅管理员可访问）。"""
    configs = db.query(SystemConfig).all()
    return configs


@router.put("", response_model=ConfigOut)
def update_config(data: ConfigUpdate, db: Session = Depends(get_db),
                  _: User = Depends(require_admin)):
    """更新指定 key 的配置值；不存在时返回 404。"""
    config = db.query(SystemConfig).filter(
        SystemConfig.config_key == data.config_key
    ).first()
    if not config:
        raise HTTPException(status_code=404, detail="配置项不存在")
    config.config_value = data.config_value
    db.commit()
    db.refresh(config)
    return config

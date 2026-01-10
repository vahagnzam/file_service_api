from typing import Optional, List

from sqlalchemy.orm import Session

from . import models, schemas
from .security import get_password_hash, verify_password


def get_user_by_username(db: Session, username: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.username == username).first()


def create_user(db: Session, user_in: schemas.UserCreate) -> models.User:
    hashed_pw = get_password_hash(user_in.password)
    user = models.User(username=user_in.username, hashed_password=hashed_pw)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, username: str, password: str) -> Optional[models.User]:
    user = get_user_by_username(db, username=username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def create_file_record(
    db: Session,
    owner_id: int,
    filename: str,
    object_key: str,
) -> models.FileRecord:
    file_rec = models.FileRecord(
        filename=filename,
        object_key=object_key,
        owner_id=owner_id,
    )
    db.add(file_rec)
    db.commit()
    db.refresh(file_rec)
    return file_rec


def list_files_for_user(db: Session, owner_id: int) -> List[models.FileRecord]:
    return (
        db.query(models.FileRecord)
        .filter(models.FileRecord.owner_id == owner_id)
        .order_by(models.FileRecord.created_at.desc())
        .all()
    )



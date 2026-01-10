from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class UserBase(BaseModel):
    username: str


class UserCreate(UserBase):
    password: str


class UserOut(UserBase):
    id: int

    class Config:
        orm_mode = True


class Token(BaseModel):
    access_token: str
    token_type: str


class FileInfo(BaseModel):
    id: int
    filename: str
    object_key: str
    created_at: datetime

    class Config:
        orm_mode = True
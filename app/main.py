from datetime import timedelta
from typing import List

from fastapi import (
    Depends,
    FastAPI,
    HTTPException,
    status,
    UploadFile,
    File,
)
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from . import crud, models, schemas
from .database import Base, engine, SessionLocal
from .security import create_access_token, decode_token, ACCESS_TOKEN_EXPIRE_MINUTES
from .storage import ensure_bucket_exists, upload_fileobj, generate_object_key

app = FastAPI(title="File Service API")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
):
    payload = decode_token(token)
    if not payload or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    username: str = payload["sub"]
    user = crud.get_user_by_username(db, username=username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
    return user


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    ensure_bucket_exists()


@app.get("/")
def read_root():
    return {"message": "File Service API is running"}


@app.post("/register", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED)
def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = crud.get_user_by_username(db, username=user_in.username)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken",
        )
    user = crud.create_user(db, user_in=user_in)
    return user


@app.post("/login", response_model=schemas.Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = crud.authenticate_user(
        db,
        username=form_data.username,
        password=form_data.password,
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires,
    )
    return schemas.Token(access_token=access_token, token_type="bearer")


@app.post(
    "/files/upload",
    response_model=schemas.FileInfo,
    status_code=status.HTTP_201_CREATED,
)
def upload_file(
    file: UploadFile = File(...),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    object_key = generate_object_key(current_user.username, file.filename)
    upload_fileobj(file.file, object_key=object_key)
    file_rec = crud.create_file_record(
        db=db,
        owner_id=current_user.id,
        filename=file.filename,
        object_key=object_key,
    )
    return file_rec


@app.get(
    "/files",
    response_model=List[schemas.FileInfo],
    status_code=status.HTTP_200_OK,
)
def list_files(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    files = crud.list_files_for_user(db=db, owner_id=current_user.id)
    return files
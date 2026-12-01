from fastapi import HTTPException, status, Depends, APIRouter
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.schemas.user import UserCreate, UserResponse
from app.db.session import get_db
from app.servises.user import (
    get_user_by_username,
    get_user_by_email,
    get_user_by_phone_number
)
from app.servises.auth import register_user, authenticate_user
from app.servises.user import get_user_by_id
from app.core.security import create_access_token
from app.core.depences import get_current_admin_user
from app.models.user import UserRole
from app.core.permission import require_role, require_permission


router = APIRouter(prefix="/auth")


@router.post(
    "/register",
    status_code=status.HTTP_200_OK,
    response_model=UserResponse,
    tags=["Аутентификация"],
    summary="Регистрация пользователя",
)
def register(user: UserCreate, db: Session = Depends(get_db)):
    if get_user_by_username(user.username, db):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Такой username уже есть")

    if get_user_by_email(user.email, db):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Такой email уже есть")

    if get_user_by_phone_number(user.phone_number, db):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Такой phone_number уже есть")

    return register_user(user, db)


@router.post("/login", tags=["Аутентификация"], summary="Авторизация пользователя")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неправильный username или password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token({"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/make-admin/{user_id}", tags=["Администраторы"], summary="Создание админа")
@require_role(UserRole.ADMIN)
def make_user_admin(user_id:int, db:Session=Depends(get_db), current_admin:UserResponse=Depends(get_current_admin_user)):
    user = get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Пользователь не найден")
    
    if user.role == UserRole.ADMIN:
        return {"message":"Пользователь уже является администратором"}
    
    user.role = UserRole.ADMIN
        
    db.commit()
    db.refresh(user)
    return {"message":f"Пользователь с именем {user.username} добавлен в список администаторов"}


@router.post("/make-manager/{user_id}", tags=["Администраторы"], summary="Создание менеджера")
@require_role(UserRole.ADMIN)
def make_user_manager(user_id:int, db:Session=Depends(get_db), current_admin:UserResponse=Depends(get_current_admin_user)):
    user = get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Пользователь не найден")
    
    if user.role == UserRole.MANAGER:
        return {"message":"Пользователь уже является менеджером"}
    
    user.role = UserRole.MANAGER
        
    db.commit()
    db.refresh(user)
    return {"message":f"Пользователь с именем {user.username} добавлен в список менеджеров"}

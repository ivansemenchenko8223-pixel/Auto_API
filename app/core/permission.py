from fastapi_permissions import Allow, Deny, Authenticated, Everyone, has_permission, configure_permissions
from app.models.user import UserRole, User
from typing import Any, Dict, List, Optional


ы
from fastapi_permissions import (
    Allow,
    Deny,
    Authenticated,
    Everyone,
    has_permission,
    configure_permissions,
)



# Определяем разрешения
class Permissions:
    # Разрешения для продуктов
    DETAL_VIEW = "detal:view"
    DETAL_CREATE = "detal:create"
    DETAL_UPDATE = "detal:update"
    DETAL_DELETE = "detal:delete"
    
    # Разрешения для заказов
    ORDER_VIEW = "order:view"
    ORDER_CREATE = "order:create"
    ORDER_UPDATE = "order:update"
    ORDER_DELETE = "order:delete"
    ORDER_VIEW_ALL = "order:view_all"
    
    # Разрешения для пользователей
    USER_VIEW = "user:view"
    USER_CREATE = "user:create"
    USER_UPDATE = "user:update"
    USER_DELETE = "user:delete"
    USER_ROLE_CHANGE = "user:role_change"
    
    # Разрешения для администрирования
    ADMIN_ACCESS = "admin:access"


# Определяем роли и их разрешения
ROLE_PERMISSIONS = {
    UserRole.ADMIN: [
        Permissions.DETAL_VIEW,
        Permissions.DETAL_CREATE,
        Permissions.DETAL_UPDATE,
        Permissions.DETAL_DELETE,
        Permissions.ORDER_VIEW,
        Permissions.ORDER_CREATE,
        Permissions.ORDER_UPDATE,
        Permissions.ORDER_DELETE,
        Permissions.ORDER_VIEW_ALL,
        Permissions.USER_VIEW,
        Permissions.USER_CREATE,
        Permissions.USER_UPDATE,
        Permissions.USER_DELETE,
        Permissions.USER_ROLE_CHANGE,
        Permissions.ADMIN_ACCESS,
    ],
    UserRole.MANAGER: [
        Permissions.DETAL_VIEW,
        Permissions.DETAL_CREATE,
        Permissions.DETAL_UPDATE,
        Permissions.ORDER_VIEW,
        Permissions.ORDER_CREATE,
        Permissions.ORDER_UPDATE,
        Permissions.ORDER_VIEW_ALL,
        Permissions.USER_VIEW,
    ],
    UserRole.USER: [
        Permissions.DETAL_VIEW,
        Permissions.DETAL_VIEW,
        Permissions.DETAL_CREATE,
    ],
}


def get_user_roles(user: Optional[User]) -> List[str]:
    """Получить роли пользователя для fastapi-permissions"""
    if user is None:
        return []
    return [user.role.value] if user.role else []


def get_permissions_for_role(role: UserRole) -> List[str]:
    """Получить разрешения для роли"""
    return ROLE_PERMISSIONS.get(role, [])


def has_permission_for_user(user: User, permission: str) -> bool:
    """Проверить, есть ли у пользователя разрешение"""
    if not user or not user.role:
        return False
    return permission in get_permissions_for_role(user.role)


# Конфигурация для fastapi-permissions
def permission_handler(user: Optional[User]) -> List[Dict[str, Any]]:
    """
    Обработчик разрешений для fastapi-permissions
    Возвращает список правил доступа
    """
    if user is None:
        return [
            (Allow, Everyone, Permissions.PRODUCT_VIEW),
        ]
    
    # Получаем разрешения для роли пользователя
    user_permissions = get_permissions_for_role(user.role) if user.role else []
    
    # Базовые правила
    rules = [
        (Allow, Authenticated, Permissions.PRODUCT_VIEW),
        (Allow, Authenticated, Permissions.ORDER_VIEW),
        (Allow, Authenticated, Permissions.ORDER_CREATE),
    ]
    
    # Добавляем разрешения для конкретной роли
    for permission in user_permissions:
        rules.append((Allow, Authenticated, permission))
    
    return rules


# Создаем декораторы для проверки прав
from functools import wraps
from fastapi import HTTPException, status


def require_permission(permission: str):
    """
    Декоратор для проверки разрешений
    Использование: @require_permission(Permissions.PRODUCT_CREATE)
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Получаем current_user из kwargs или args
            current_user = kwargs.get('current_user')
            if current_user is None:
                # Ищем в аргументах
                for arg in args:
                    if isinstance(arg, User):
                        current_user = arg
                        break
            
            if not current_user or not has_permission_for_user(current_user, permission):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Недостаточно прав для выполнения операции. Требуется разрешение: {permission}"
                )
            return await func(*args, **kwargs)
        return wrapper
    return decorator


def require_role(role: UserRole):
    """
    Декоратор для проверки роли
    Использование: @require_role(UserRole.ADMIN)
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            current_user = kwargs.get('current_user')
            if current_user is None:
                for arg in args:
                    if isinstance(arg, User):
                        current_user = arg
                        break
            
            if not current_user or current_user.role != role:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Требуется роль: {role.value}"
                )
            return await func(*args, **kwargs)
        return wrapper
    return decorator


def require_any_role(*roles: UserRole):
    """
    Декоратор для проверки наличия любой из указанных ролей
    Использование: @require_any_role(UserRole.ADMIN, UserRole.MANAGER)
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            current_user = kwargs.get('current_user')
            if current_user is None:
                for arg in args:
                    if isinstance(arg, User):
                        current_user = arg
                        break
            
            if not current_user or current_user.role not in roles:
                roles_str = ", ".join([role.value for role in roles])
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Требуется одна из ролей: {roles_str}"
                )
            return await func(*args, **kwargs)
        return wrapper
    return decorator
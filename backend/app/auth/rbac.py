import enum
from typing import List, Set, Union, Callable
from functools import wraps
from fastapi import HTTPException, status, Depends
from backend.app.models.user import User, UserRole

class Permission(str, enum.Enum):
    # Admin
    FULL_ACCESS = "full_access"

    # Manager
    CREATE_CAMPAIGN = "create_campaign"
    UPDATE_CAMPAIGN = "update_campaign"
    DELETE_CAMPAIGN = "delete_campaign"
    APPROVE_CAMPAIGN = "approve_campaign"
    VIEW_ANALYTICS = "view_analytics"
    VIEW_AUDIENCE = "view_audience"
    SEND_CAMPAIGN = "send_campaign"
    VIEW_CAMPAIGN = "view_campaign"

    # AI Content
    GENERATE_AI_CONTENT = "generate_ai_content"

# Mapping of Roles to Granted Permissions
ROLE_PERMISSIONS: dict[UserRole, Set[Permission]] = {
    UserRole.ADMIN: {
        Permission.FULL_ACCESS,
        Permission.CREATE_CAMPAIGN,
        Permission.UPDATE_CAMPAIGN,
        Permission.DELETE_CAMPAIGN,
        Permission.APPROVE_CAMPAIGN,
        Permission.VIEW_ANALYTICS,
        Permission.VIEW_AUDIENCE,
        Permission.SEND_CAMPAIGN,
        Permission.VIEW_CAMPAIGN,
        Permission.GENERATE_AI_CONTENT,
    },
    UserRole.MANAGER: {
        Permission.CREATE_CAMPAIGN,
        Permission.UPDATE_CAMPAIGN,
        Permission.DELETE_CAMPAIGN,
        Permission.APPROVE_CAMPAIGN,
        Permission.VIEW_ANALYTICS,
        Permission.VIEW_AUDIENCE,
        Permission.SEND_CAMPAIGN,
        Permission.VIEW_CAMPAIGN,
        Permission.GENERATE_AI_CONTENT,
    },
    UserRole.CAMPAIGN_PERSON: {
        Permission.CREATE_CAMPAIGN,
        Permission.UPDATE_CAMPAIGN, # Own campaigns
        Permission.VIEW_CAMPAIGN,
        Permission.VIEW_AUDIENCE,
        Permission.GENERATE_AI_CONTENT,
        Permission.VIEW_ANALYTICS,
    }
}


def user_has_permission(user: User, permission: Permission) -> bool:
    """
    Check if a given user instance possesses the requested permission.
    Admins (or superusers) always return True.
    """
    if not user or not user.is_active:
        return False
    if getattr(user, "is_superuser", False) or user.role == UserRole.ADMIN:
        return True
    
    user_perms = ROLE_PERMISSIONS.get(user.role, set())
    return permission in user_perms or Permission.FULL_ACCESS in user_perms


def user_has_role(user: User, allowed_roles: List[UserRole]) -> bool:
    """
    Check if a given user instance has one of the allowed roles.
    """
    if not user or not user.is_active:
        return False
    if getattr(user, "is_superuser", False) or user.role == UserRole.ADMIN:
        return True
    return user.role in allowed_roles


# --------------------------------------------------------------------------
# FastAPI Dependency Helpers
# --------------------------------------------------------------------------

def require_permissions(*required_permissions: Permission):
    """
    FastAPI dependency factory enforcing that the authenticated user possesses
    at least one of the specified permissions (or FULL_ACCESS).
    
    Usage:
        @router.post("/campaigns", dependencies=[Depends(require_permissions(Permission.CREATE_CAMPAIGN))])
        async def create_campaign(current_user: User = Depends(get_current_user)):
            ...
    """
    from backend.app.auth.deps import get_current_user

    async def permission_checker(current_user: User = Depends(get_current_user)) -> User:
        if getattr(current_user, "is_superuser", False) or current_user.role == UserRole.ADMIN:
            return current_user

        user_perms = ROLE_PERMISSIONS.get(current_user.role, set())
        if Permission.FULL_ACCESS in user_perms:
            return current_user

        has_any = any(perm in user_perms for perm in required_permissions)
        if not has_any:
            req_str = ", ".join([p.value for p in required_permissions])
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"User role '{current_user.role.value}' lacks required permission(s): [{req_str}]"
            )
        return current_user

    return permission_checker


def require_roles(*allowed_roles: UserRole):
    """
    FastAPI dependency factory enforcing that the authenticated user has one of the allowed roles.
    """
    from backend.app.auth.deps import get_current_user

    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if getattr(current_user, "is_superuser", False) or current_user.role == UserRole.ADMIN:
            return current_user

        if current_user.role not in allowed_roles:
            roles_str = ", ".join([r.value for r in allowed_roles])
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"User role '{current_user.role.value}' is not authorized. Allowed roles: [{roles_str}]"
            )
        return current_user

    return role_checker


# --------------------------------------------------------------------------
# Reusable Python Function Decorators
# --------------------------------------------------------------------------

def has_permission(*required_permissions: Permission):
    """
    Reusable Python decorator that can wrap sync or async functions.
    It expects either a `current_user` or `user` kwarg or first positional user argument.
    
    Usage:
        @has_permission(Permission.CREATE_CAMPAIGN)
        async def my_service_method(campaign_data, current_user=user):
            ...
    """
    def decorator(func: Callable):
        if asyncio_iscoroutinefunction(func):
            @wraps(func)
            async def async_wrapper(*args, **kwargs):
                user = kwargs.get("current_user") or kwargs.get("user")
                if not user and args:
                    for arg in args:
                        if isinstance(arg, User):
                            user = arg
                            break
                
                if user:
                    if not any(user_has_permission(user, p) for p in required_permissions):
                        req_str = ", ".join([p.value for p in required_permissions])
                        raise HTTPException(
                            status_code=status.HTTP_403_FORBIDDEN,
                            detail=f"User role '{user.role.value}' lacks required permission(s): [{req_str}]"
                        )
                return await func(*args, **kwargs)
            return async_wrapper
        else:
            @wraps(func)
            def sync_wrapper(*args, **kwargs):
                user = kwargs.get("current_user") or kwargs.get("user")
                if not user and args:
                    for arg in args:
                        if isinstance(arg, User):
                            user = arg
                            break

                if user:
                    if not any(user_has_permission(user, p) for p in required_permissions):
                        req_str = ", ".join([p.value for p in required_permissions])
                        raise HTTPException(
                            status_code=status.HTTP_403_FORBIDDEN,
                            detail=f"User role '{user.role.value}' lacks required permission(s): [{req_str}]"
                        )
                return func(*args, **kwargs)
            return sync_wrapper
    return decorator


def has_role(*allowed_roles: UserRole):
    """
    Reusable Python decorator enforcing role check on functions.
    """
    def decorator(func: Callable):
        if asyncio_iscoroutinefunction(func):
            @wraps(func)
            async def async_wrapper(*args, **kwargs):
                user = kwargs.get("current_user") or kwargs.get("user")
                if not user and args:
                    for arg in args:
                        if isinstance(arg, User):
                            user = arg
                            break
                
                if user:
                    if not user_has_role(user, list(allowed_roles)):
                        roles_str = ", ".join([r.value for r in allowed_roles])
                        raise HTTPException(
                            status_code=status.HTTP_403_FORBIDDEN,
                            detail=f"User role '{user.role.value}' is not authorized. Allowed roles: [{roles_str}]"
                        )
                return await func(*args, **kwargs)
            return async_wrapper
        else:
            @wraps(func)
            def sync_wrapper(*args, **kwargs):
                user = kwargs.get("current_user") or kwargs.get("user")
                if not user and args:
                    for arg in args:
                        if isinstance(arg, User):
                            user = arg
                            break

                if user:
                    if not user_has_role(user, list(allowed_roles)):
                        roles_str = ", ".join([r.value for r in allowed_roles])
                        raise HTTPException(
                            status_code=status.HTTP_403_FORBIDDEN,
                            detail=f"User role '{user.role.value}' is not authorized. Allowed roles: [{roles_str}]"
                        )
                return func(*args, **kwargs)
            return sync_wrapper
    return decorator


def asyncio_iscoroutinefunction(func):
    import inspect
    return inspect.iscoroutinefunction(func)

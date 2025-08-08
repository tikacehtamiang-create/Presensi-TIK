from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.auth import get_current_user, check_role_permission, get_password_hash, ROLE_SUPER_ADMIN, ROLE_ADMIN
from app.db.database import get_db
from app.models.models import User, Role
from app.schemas.schemas import UserCreate, UserUpdate, User as UserSchema, UserList

router = APIRouter(prefix="/users", tags=["users"])

@router.get("", response_model=UserList)
async def get_users(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(check_role_permission([ROLE_SUPER_ADMIN, ROLE_ADMIN]))
) -> Any:
    """Get all users (admin and super_admin only)."""
    result = await db.execute(select(User))
    users = result.scalars().all()
    return {"users": users}

@router.get("/{user_id}", response_model=UserSchema)
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(check_role_permission([ROLE_SUPER_ADMIN, ROLE_ADMIN]))
) -> Any:
    """Get user by ID (admin and super_admin only)."""
    result = await db.execute(select(User).where(User.user_id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

@router.put("/{user_id}", response_model=UserSchema)
async def update_user(
    user_id: int,
    user_in: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(check_role_permission([ROLE_SUPER_ADMIN]))
) -> Any:
    """Update user (super_admin only)."""
    result = await db.execute(select(User).where(User.user_id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update user fields
    if user_in.full_name is not None:
        user.full_name = user_in.full_name
    if user_in.password is not None:
        user.password_hash = get_password_hash(user_in.password)
    if user_in.role_id is not None:
        # Verify role exists
        role_result = await db.execute(select(Role).where(Role.role_id == user_in.role_id))
        if not role_result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid role_id"
            )
        user.role_id = user_in.role_id
    
    await db.commit()
    await db.refresh(user)
    return user

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(check_role_permission([ROLE_SUPER_ADMIN]))
) -> Any:
    """Delete user (super_admin only)."""
    result = await db.execute(select(User).where(User.user_id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Prevent deleting the last super_admin
    if user.role_id == ROLE_SUPER_ADMIN:
        super_admin_count = await db.execute(
            select(User).where(User.role_id == ROLE_SUPER_ADMIN)
        )
        if len(super_admin_count.scalars().all()) <= 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete the last super admin"
            )
    
    await db.delete(user)
    await db.commit()
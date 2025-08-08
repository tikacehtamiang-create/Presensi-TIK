from datetime import datetime, date
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_, or_

from app.core.auth import get_current_user, check_role_permission, ROLE_SUPER_ADMIN, ROLE_ADMIN
from app.core.config import settings
from app.db.database import get_db
from app.models.models import User, DailyMutation, DutySchedule, Role
from app.schemas.schemas import DailyMutationCreate, DailyMutation as DailyMutationSchema, DailyMutationList

router = APIRouter(prefix="/mutations", tags=["mutations"])

async def is_on_duty(db: AsyncSession, user_id: int, duty_date: date) -> bool:
    """Check if user is on duty for the given date."""
    result = await db.execute(
        select(DutySchedule).where(
            and_(
                DutySchedule.user_id == user_id,
                DutySchedule.duty_date == duty_date
            )
        )
    )
    return result.scalar_one_or_none() is not None

@router.post("", response_model=DailyMutationSchema)
async def create_mutation(
    *,
    db: AsyncSession = Depends(get_db),
    mutation_in: DailyMutationCreate,
    current_user: User = Depends(get_current_user)
) -> Any:
    """Create a new daily mutation record."""
    # Check if user is on duty for the current date
    today = datetime.now().date()
    if not await is_on_duty(db, current_user.user_id, today):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only create mutations when you are on duty"
        )
    
    # Create mutation record
    mutation = DailyMutation(
        user_id=current_user.user_id,
        duty_date=today,
        mutation_time=datetime.now(),
        description=mutation_in.description
    )
    
    db.add(mutation)
    await db.commit()
    await db.refresh(mutation)
    
    return mutation

@router.get("", response_model=DailyMutationList)
async def get_mutations(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(check_role_permission([ROLE_SUPER_ADMIN, ROLE_ADMIN]))
) -> Any:
    """Get all mutation records (admin and super_admin only)."""
    result = await db.execute(select(DailyMutation))
    mutations = result.scalars().all()
    return {"mutations": mutations}

@router.get("/me", response_model=DailyMutationList)
async def get_my_mutations(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """Get current user's mutation records."""
    result = await db.execute(
        select(DailyMutation).where(DailyMutation.user_id == current_user.user_id)
    )
    mutations = result.scalars().all()
    return {"mutations": mutations}

@router.get("/{mutation_id}", response_model=DailyMutationSchema)
async def get_mutation(
    mutation_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """Get mutation record by ID."""
    result = await db.execute(
        select(DailyMutation).where(DailyMutation.mutation_id == mutation_id)
    )
    mutation = result.scalar_one_or_none()
    
    if not mutation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mutation record not found"
        )
    
    # Check if user has permission to view this mutation
    # Get user with role
    user_result = await db.execute(select(User).join(Role).where(User.user_id == current_user.user_id))
    user_with_role = user_result.scalar_one_or_none()
    
    if not user_with_role or (user_with_role.role.role_name not in [ROLE_SUPER_ADMIN, ROLE_ADMIN] and mutation.user_id != current_user.user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    return mutation
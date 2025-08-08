from datetime import datetime, date, timedelta
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_, or_

from app.core.auth import get_current_user, check_role_permission, ROLE_SUPER_ADMIN, ROLE_ADMIN
from app.core.config import settings
from app.db.database import get_db
from app.models.models import User, DutySchedule, Role
from app.schemas.schemas import DutyScheduleCreate, DutyScheduleUpdate, DutySchedule as DutyScheduleSchema, DutyScheduleList

router = APIRouter(prefix="/duty-schedules", tags=["duty_schedules"])

@router.post("", response_model=DutyScheduleSchema)
async def create_duty_schedule(
    *,
    db: AsyncSession = Depends(get_db),
    schedule_in: DutyScheduleCreate,
    current_user: User = Depends(check_role_permission([ROLE_SUPER_ADMIN, ROLE_ADMIN]))
) -> Any:
    """Create a new duty schedule (admin and super_admin only)."""
    # Verify user exists
    result = await db.execute(select(User).where(User.user_id == schedule_in.user_id))
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User not found"
        )
    
    # Check for overlapping schedules
    result = await db.execute(
        select(DutySchedule).where(
            and_(
                DutySchedule.user_id == schedule_in.user_id,
                or_(
                    and_(
                        DutySchedule.shift_start <= schedule_in.shift_end,
                        DutySchedule.shift_end >= schedule_in.shift_start
                    )
                )
            )
        )
    )
    
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already has a duty schedule during this period"
        )
    
    # Create duty schedule
    schedule = DutySchedule(
        user_id=schedule_in.user_id,
        duty_date=schedule_in.duty_date,
        shift_start=schedule_in.shift_start,
        shift_end=schedule_in.shift_end,
        created_by=current_user.user_id
    )
    
    db.add(schedule)
    await db.commit()
    await db.refresh(schedule)
    
    return schedule

@router.get("", response_model=DutyScheduleList)
async def get_duty_schedules(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(check_role_permission([ROLE_SUPER_ADMIN, ROLE_ADMIN]))
) -> Any:
    """Get all duty schedules (admin and super_admin only)."""
    result = await db.execute(select(DutySchedule))
    schedules = result.scalars().all()
    return {"schedules": schedules}

@router.get("/me", response_model=DutyScheduleList)
async def get_my_duty_schedules(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """Get current user's duty schedules."""
    result = await db.execute(
        select(DutySchedule).where(DutySchedule.user_id == current_user.user_id)
    )
    schedules = result.scalars().all()
    return {"schedules": schedules}

@router.get("/{schedule_id}", response_model=DutyScheduleSchema)
async def get_duty_schedule(
    schedule_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """Get duty schedule by ID."""
    result = await db.execute(select(DutySchedule).where(DutySchedule.schedule_id == schedule_id))
    schedule = result.scalar_one_or_none()
    
    if not schedule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Duty schedule not found"
        )
    
    # Check if user has permission to view this schedule
    # Get user role
    user_result = await db.execute(select(User).join(Role).where(User.user_id == current_user.user_id))
    user_with_role = user_result.scalar_one_or_none()
    
    if not user_with_role or (user_with_role.role.role_name not in [ROLE_SUPER_ADMIN, ROLE_ADMIN] and schedule.user_id != current_user.user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    return schedule

@router.put("/{schedule_id}", response_model=DutyScheduleSchema)
async def update_duty_schedule(
    schedule_id: int,
    schedule_in: DutyScheduleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(check_role_permission([ROLE_SUPER_ADMIN, ROLE_ADMIN]))
) -> Any:
    """Update duty schedule (admin and super_admin only)."""
    result = await db.execute(select(DutySchedule).where(DutySchedule.schedule_id == schedule_id))
    schedule = result.scalar_one_or_none()
    
    if not schedule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Duty schedule not found"
        )
    
    # Update schedule fields
    if schedule_in.shift_start is not None:
        schedule.shift_start = schedule_in.shift_start
    if schedule_in.shift_end is not None:
        schedule.shift_end = schedule_in.shift_end
    
    await db.commit()
    await db.refresh(schedule)
    return schedule

@router.delete("/{schedule_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_duty_schedule(
    schedule_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(check_role_permission([ROLE_SUPER_ADMIN, ROLE_ADMIN]))
) -> Any:
    """Delete duty schedule (admin and super_admin only)."""
    result = await db.execute(select(DutySchedule).where(DutySchedule.schedule_id == schedule_id))
    schedule = result.scalar_one_or_none()
    
    if not schedule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Duty schedule not found"
        )
    
    await db.delete(schedule)
    await db.commit()
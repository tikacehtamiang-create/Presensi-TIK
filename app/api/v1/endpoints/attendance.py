from datetime import datetime, time, timedelta
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_, or_

from app.core.auth import get_current_user, check_role_permission, ROLE_SUPER_ADMIN, ROLE_ADMIN, ROLE_PERSONEL
from app.core.config import settings
from app.db.database import get_db
from app.models.models import User, Attendance, AttendanceType, DutySchedule
from app.schemas.schemas import AttendanceCreate, AttendanceUpdate, Attendance as AttendanceSchema, AttendanceList

router = APIRouter(prefix="/attendance", tags=["attendance"])

def parse_time(time_str: str) -> time:
    """Parse time string in HH:MM format to time object."""
    return datetime.strptime(time_str, "%H:%M").time()

def is_within_regular_hours() -> bool:
    """Check if current time is within regular attendance hours."""
    current_time = datetime.now().time()
    start_time = parse_time(settings.REGULAR_SHIFT_START)
    end_time = parse_time(settings.REGULAR_SHIFT_END)
    return start_time <= current_time <= end_time

async def is_on_duty(db: AsyncSession, user_id: int) -> bool:
    """Check if user is currently on duty shift."""
    now = datetime.now()
    result = await db.execute(
        select(DutySchedule).where(
            and_(
                DutySchedule.user_id == user_id,
                DutySchedule.shift_start <= now,
                DutySchedule.shift_end >= now
            )
        )
    )
    return result.scalar_one_or_none() is not None

async def get_attendance_type(db: AsyncSession, type_name: str) -> AttendanceType:
    """Get attendance type by name."""
    result = await db.execute(
        select(AttendanceType).where(AttendanceType.type_name == type_name)
    )
    return result.scalar_one_or_none()

@router.post("/check-in", response_model=AttendanceSchema)
async def check_in(
    *,
    db: AsyncSession = Depends(get_db),
    attendance_in: AttendanceCreate,
    current_user: User = Depends(get_current_user)
) -> Any:
    """Check-in endpoint for both regular and shift attendance."""
    # Check if user already checked in today
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)
    
    result = await db.execute(
        select(Attendance).where(
            and_(
                Attendance.user_id == current_user.user_id,
                Attendance.check_in >= today_start,
                Attendance.check_in < today_end,
                Attendance.check_out.is_(None)
            )
        )
    )
    
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already checked in today"
        )
    
    # Determine attendance type and validate timing
    attendance_type = await get_attendance_type(db, "regular")
    if not is_within_regular_hours():
        # Check if user is on duty shift
        if not await is_on_duty(db, current_user.user_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You can only check in during regular hours or when on duty shift"
            )
        attendance_type = await get_attendance_type(db, "shift")
    
    # Create attendance record
    now = datetime.now()
    attendance = Attendance(
        user_id=current_user.user_id,
        type_id=attendance_type.type_id,
        check_in=now,
        status="late" if now.time() > parse_time(settings.REGULAR_SHIFT_START) else "present",
        notes=attendance_in.notes
    )
    
    db.add(attendance)
    await db.commit()
    await db.refresh(attendance)
    
    return attendance

@router.post("/{attendance_id}/check-out", response_model=AttendanceSchema)
async def check_out(
    attendance_id: int,
    attendance_update: AttendanceUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """Check-out endpoint for both regular and shift attendance."""
    result = await db.execute(
        select(Attendance).where(
            and_(
                Attendance.attendance_id == attendance_id,
                Attendance.user_id == current_user.user_id,
                Attendance.check_out.is_(None)
            )
        )
    )
    attendance = result.scalar_one_or_none()
    
    if not attendance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Active attendance record not found"
        )
    
    attendance.check_out = datetime.now()
    attendance.notes = attendance_update.notes or attendance.notes
    
    await db.commit()
    await db.refresh(attendance)
    
    return attendance

@router.get("", response_model=AttendanceList)
async def get_attendances(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(check_role_permission([ROLE_SUPER_ADMIN, ROLE_ADMIN]))
) -> Any:
    """Get all attendance records (admin and super_admin only)."""
    result = await db.execute(select(Attendance))
    attendances = result.scalars().all()
    return {"attendances": attendances}

@router.get("/me", response_model=AttendanceList)
async def get_my_attendances(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """Get current user's attendance records."""
    result = await db.execute(
        select(Attendance).where(Attendance.user_id == current_user.user_id)
    )
    attendances = result.scalars().all()
    return {"attendances": attendances}
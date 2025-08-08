from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, EmailStr, constr

# Base Pydantic models
class BaseResponse(BaseModel):
    message: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None

# User schemas
class UserBase(BaseModel):
    username: str
    full_name: str
    nrp: str

class UserCreate(UserBase):
    password: str
    role_id: int

class UserUpdate(BaseModel):
    full_name: Optional[str]
    password: Optional[str]
    role_id: Optional[int]

class UserInDB(UserBase):
    user_id: int
    role_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True

class User(UserInDB):
    role: str

# Attendance schemas
class AttendanceBase(BaseModel):
    type_id: int
    notes: Optional[str]

class AttendanceCreate(AttendanceBase):
    pass

class AttendanceUpdate(BaseModel):
    check_out: datetime
    notes: Optional[str]

class Attendance(AttendanceBase):
    attendance_id: int
    user_id: int
    check_in: datetime
    check_out: Optional[datetime]
    status: str
    created_at: datetime

    class Config:
        orm_mode = True

# Duty Schedule schemas
class DutyScheduleBase(BaseModel):
    user_id: int
    duty_date: date
    shift_start: datetime
    shift_end: datetime

class DutyScheduleCreate(DutyScheduleBase):
    pass

class DutyScheduleUpdate(BaseModel):
    shift_start: Optional[datetime]
    shift_end: Optional[datetime]

class DutySchedule(DutyScheduleBase):
    schedule_id: int
    created_by: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True

# Daily Mutation schemas
class DailyMutationBase(BaseModel):
    description: str

class DailyMutationCreate(DailyMutationBase):
    pass

class DailyMutation(DailyMutationBase):
    mutation_id: int
    user_id: int
    duty_date: date
    mutation_time: datetime
    created_at: datetime

    class Config:
        orm_mode = True

# Response schemas for collections
class UserList(BaseModel):
    users: List[User]

class AttendanceList(BaseModel):
    attendances: List[Attendance]

class DutyScheduleList(BaseModel):
    schedules: List[DutySchedule]

class DailyMutationList(BaseModel):
    mutations: List[DailyMutation]
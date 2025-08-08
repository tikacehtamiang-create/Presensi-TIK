from datetime import datetime
from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, DateTime, Date, Text, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Role(Base):
    __tablename__ = "roles"

    role_id = Column(Integer, primary_key=True, index=True)
    role_name = Column(String, unique=True, nullable=False)

    users = relationship("User", back_populates="role")

    __table_args__ = (
        CheckConstraint(
            role_name.in_(['personel', 'admin', 'super_admin']),
            name='valid_role_names'
        ),
    )

class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    nrp = Column(String, unique=True)  # Nomor Registrasi Polisi
    role_id = Column(Integer, ForeignKey("roles.role_id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    role = relationship("Role", back_populates="users")
    attendances = relationship("Attendance", back_populates="user")
    duty_schedules = relationship("DutySchedule", back_populates="user")
    mutations = relationship("DailyMutation", back_populates="user")

class AttendanceType(Base):
    __tablename__ = "attendance_types"

    type_id = Column(Integer, primary_key=True, index=True)
    type_name = Column(String, unique=True, nullable=False)

    attendances = relationship("Attendance", back_populates="attendance_type")

    __table_args__ = (
        CheckConstraint(
            type_name.in_(['regular', 'shift']),
            name='valid_attendance_types'
        ),
    )

class Attendance(Base):
    __tablename__ = "attendance"

    attendance_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    type_id = Column(Integer, ForeignKey("attendance_types.type_id"), nullable=False)
    check_in = Column(DateTime, nullable=False)
    check_out = Column(DateTime)
    status = Column(String)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="attendances")
    attendance_type = relationship("AttendanceType", back_populates="attendances")

    __table_args__ = (
        CheckConstraint(
            status.in_(['present', 'late', 'absent']),
            name='valid_attendance_status'
        ),
    )

class DutySchedule(Base):
    __tablename__ = "duty_schedules"

    schedule_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    duty_date = Column(Date, nullable=False)
    shift_start = Column(DateTime, nullable=False)
    shift_end = Column(DateTime, nullable=False)
    created_by = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", foreign_keys=[user_id], back_populates="duty_schedules")
    creator = relationship("User", foreign_keys=[created_by])

class DailyMutation(Base):
    __tablename__ = "daily_mutations"

    mutation_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    duty_date = Column(Date, nullable=False)
    mutation_time = Column(DateTime, nullable=False)
    description = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="mutations")
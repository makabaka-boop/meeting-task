from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Enum, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from database import Base


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    STAFF = "staff"
    APPLICANT = "applicant"


class TaskStatus(str, enum.Enum):
    PENDING_CONFIRM = "pending_confirm"
    PENDING_SETUP = "pending_setup"
    SETTING_UP = "setting_up"
    PENDING_ACCEPT = "pending_accept"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class TaskPriority(str, enum.Enum):
    NORMAL = "normal"
    URGENT = "urgent"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String)
    role = Column(Enum(UserRole))
    created_at = Column(DateTime, default=datetime.utcnow)


class MeetingRoom(Base):
    __tablename__ = "meeting_rooms"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    location = Column(String)
    capacity = Column(Integer)
    description = Column(Text)
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)


class SetupTemplate(Base):
    __tablename__ = "setup_templates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    description = Column(Text)
    default_seats = Column(Integer)
    layout_config = Column(JSON)
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)


class EquipmentPackage(Base):
    __tablename__ = "equipment_packages"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    description = Column(Text)
    items = Column(JSON)
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)


class TimeSlot(Base):
    __tablename__ = "time_slots"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    start_time = Column(String)
    end_time = Column(String)
    is_active = Column(Integer, default=1)


class TaskHistory(Base):
    __tablename__ = "task_history"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"))
    action = Column(String)
    field_name = Column(String)
    old_value = Column(JSON)
    new_value = Column(JSON)
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)

    task = relationship("Task", back_populates="history")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    meeting_room_id = Column(Integer, ForeignKey("meeting_rooms.id"))
    template_id = Column(Integer, ForeignKey("setup_templates.id"))
    equipment_package_id = Column(Integer, ForeignKey("equipment_packages.id"))
    time_slot_id = Column(Integer, ForeignKey("time_slots.id"))
    meeting_date = Column(String)
    seats = Column(Integer)
    remarks = Column(Text)
    status = Column(Enum(TaskStatus), default=TaskStatus.PENDING_CONFIRM)
    applicant_id = Column(Integer, ForeignKey("users.id"))
    staff_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    rework_reason = Column(Text, nullable=True)
    priority = Column(Enum(TaskPriority), default=TaskPriority.NORMAL)
    deadline = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    meeting_room = relationship("MeetingRoom")
    template = relationship("SetupTemplate")
    equipment_package = relationship("EquipmentPackage")
    time_slot = relationship("TimeSlot")
    applicant = relationship("User", foreign_keys=[applicant_id])
    staff = relationship("User", foreign_keys=[staff_id])
    history = relationship("TaskHistory", back_populates="task", order_by="TaskHistory.created_at")

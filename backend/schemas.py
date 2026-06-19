from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime
from models import UserRole, TaskStatus, TaskPriority


class Token(BaseModel):
    access_token: str
    token_type: str
    user_role: str
    user_id: int


class TokenData(BaseModel):
    username: Optional[str] = None


class UserBase(BaseModel):
    username: str
    full_name: str
    role: UserRole


class UserCreate(UserBase):
    password: str


class UserResponse(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class MeetingRoomBase(BaseModel):
    name: str
    location: str
    capacity: int
    description: str


class MeetingRoomCreate(MeetingRoomBase):
    pass


class MeetingRoomResponse(MeetingRoomBase):
    id: int
    is_active: int
    created_at: datetime

    class Config:
        from_attributes = True


class SetupTemplateBase(BaseModel):
    name: str
    description: str
    default_seats: int
    layout_config: Any


class SetupTemplateCreate(SetupTemplateBase):
    pass


class SetupTemplateResponse(SetupTemplateBase):
    id: int
    is_active: int
    created_at: datetime

    class Config:
        from_attributes = True


class EquipmentPackageBase(BaseModel):
    name: str
    description: str
    items: Any


class EquipmentPackageCreate(EquipmentPackageBase):
    pass


class EquipmentPackageResponse(EquipmentPackageBase):
    id: int
    is_active: int
    created_at: datetime

    class Config:
        from_attributes = True


class TimeSlotBase(BaseModel):
    name: str
    start_time: str
    end_time: str


class TimeSlotCreate(TimeSlotBase):
    pass


class TimeSlotResponse(TimeSlotBase):
    id: int
    is_active: int

    class Config:
        from_attributes = True


class TaskHistoryResponse(BaseModel):
    id: int
    action: str
    field_name: Optional[str]
    old_value: Optional[Any]
    new_value: Optional[Any]
    created_by: int
    created_at: datetime

    class Config:
        from_attributes = True


class TaskBase(BaseModel):
    title: str
    meeting_room_id: int
    template_id: int
    equipment_package_id: int
    time_slot_id: int
    meeting_date: str
    seats: int
    remarks: Optional[str] = None
    priority: Optional[TaskPriority] = TaskPriority.NORMAL
    deadline: Optional[datetime] = None


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    meeting_room_id: Optional[int] = None
    template_id: Optional[int] = None
    equipment_package_id: Optional[int] = None
    time_slot_id: Optional[int] = None
    meeting_date: Optional[str] = None
    seats: Optional[int] = None
    remarks: Optional[str] = None
    priority: Optional[TaskPriority] = None
    deadline: Optional[datetime] = None


class TaskStatusUpdate(BaseModel):
    status: TaskStatus
    rework_reason: Optional[str] = None


class TaskResponse(TaskBase):
    id: int
    status: TaskStatus
    applicant_id: int
    staff_id: Optional[int]
    rework_reason: Optional[str]
    priority: TaskPriority
    deadline: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    meeting_room: Optional[MeetingRoomResponse] = None
    template: Optional[SetupTemplateResponse] = None
    equipment_package: Optional[EquipmentPackageResponse] = None
    time_slot: Optional[TimeSlotResponse] = None
    applicant: Optional[UserResponse] = None
    staff: Optional[UserResponse] = None
    history: List[TaskHistoryResponse] = []

    class Config:
        from_attributes = True


class UndoResponse(BaseModel):
    success: bool
    message: str
    task: TaskResponse


class DashboardStats(BaseModel):
    room_occupancy: List[dict]
    completion_rate: dict
    rework_reasons: List[dict]
    equipment_demand: List[dict]

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from datetime import timedelta, datetime
from typing import List
import os
import pandas as pd

from database import engine, get_db, Base
from models import User, MeetingRoom, SetupTemplate, EquipmentPackage, TimeSlot, Task, TaskHistory, TaskStatus, TaskPriority, UserRole
from schemas import (
    Token, UserCreate, UserResponse, MeetingRoomCreate, MeetingRoomResponse,
    SetupTemplateCreate, SetupTemplateResponse, EquipmentPackageCreate,
    EquipmentPackageResponse, TimeSlotCreate, TimeSlotResponse,
    TaskCreate, TaskResponse, TaskUpdate, TaskStatusUpdate,
    UndoResponse, DashboardStats
)
from auth import (
    authenticate_user, create_access_token, get_password_hash,
    get_current_user, require_role, ACCESS_TOKEN_EXPIRE_MINUTES
)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="会议室布置任务平台")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def init_db():
    db = next(get_db())
    if not db.query(User).filter(User.username == "admin").first():
        admin = User(
            username="admin",
            hashed_password=get_password_hash("admin123"),
            full_name="系统管理员",
            role=UserRole.ADMIN
        )
        db.add(admin)

    if not db.query(User).filter(User.username == "staff").first():
        staff = User(
            username="staff",
            hashed_password=get_password_hash("staff123"),
            full_name="会务人员",
            role=UserRole.STAFF
        )
        db.add(staff)

    if not db.query(User).filter(User.username == "applicant").first():
        applicant = User(
            username="applicant",
            hashed_password=get_password_hash("app123"),
            full_name="申请人",
            role=UserRole.APPLICANT
        )
        db.add(applicant)
    db.commit()


init_db()


@app.post("/token", response_model=Token)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_role": user.role,
        "user_id": user.id
    }


@app.post("/users/", response_model=UserResponse)
def create_user(
    user: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN]))
):
    db_user = db.query(User).filter(User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    hashed_password = get_password_hash(user.password)
    db_user = User(
        username=user.username,
        hashed_password=hashed_password,
        full_name=user.full_name,
        role=user.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@app.get("/users/", response_model=List[UserResponse])
def list_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN]))
):
    return db.query(User).all()


@app.post("/meeting-rooms/", response_model=MeetingRoomResponse)
def create_meeting_room(
    room: MeetingRoomCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN]))
):
    db_room = MeetingRoom(**room.dict())
    db.add(db_room)
    db.commit()
    db.refresh(db_room)
    return db_room


@app.get("/meeting-rooms/", response_model=List[MeetingRoomResponse])
def list_meeting_rooms(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.query(MeetingRoom).filter(MeetingRoom.is_active == 1).all()


@app.put("/meeting-rooms/{room_id}", response_model=MeetingRoomResponse)
def update_meeting_room(
    room_id: int,
    room: MeetingRoomCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN]))
):
    db_room = db.query(MeetingRoom).filter(MeetingRoom.id == room_id).first()
    if not db_room:
        raise HTTPException(status_code=404, detail="Room not found")
    for key, value in room.dict().items():
        setattr(db_room, key, value)
    db.commit()
    db.refresh(db_room)
    return db_room


@app.delete("/meeting-rooms/{room_id}")
def delete_meeting_room(
    room_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN]))
):
    db_room = db.query(MeetingRoom).filter(MeetingRoom.id == room_id).first()
    if not db_room:
        raise HTTPException(status_code=404, detail="Room not found")
    db_room.is_active = 0
    db.commit()
    return {"message": "Room deleted"}


@app.post("/setup-templates/", response_model=SetupTemplateResponse)
def create_setup_template(
    template: SetupTemplateCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN]))
):
    db_template = SetupTemplate(**template.dict())
    db.add(db_template)
    db.commit()
    db.refresh(db_template)
    return db_template


@app.get("/setup-templates/", response_model=List[SetupTemplateResponse])
def list_setup_templates(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.query(SetupTemplate).filter(SetupTemplate.is_active == 1).all()


@app.put("/setup-templates/{template_id}", response_model=SetupTemplateResponse)
def update_setup_template(
    template_id: int,
    template: SetupTemplateCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN]))
):
    db_template = db.query(SetupTemplate).filter(SetupTemplate.id == template_id).first()
    if not db_template:
        raise HTTPException(status_code=404, detail="Template not found")
    for key, value in template.dict().items():
        setattr(db_template, key, value)
    db.commit()
    db.refresh(db_template)
    return db_template


@app.delete("/setup-templates/{template_id}")
def delete_setup_template(
    template_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN]))
):
    db_template = db.query(SetupTemplate).filter(SetupTemplate.id == template_id).first()
    if not db_template:
        raise HTTPException(status_code=404, detail="Template not found")
    db_template.is_active = 0
    db.commit()
    return {"message": "Template deleted"}


@app.post("/equipment-packages/", response_model=EquipmentPackageResponse)
def create_equipment_package(
    package: EquipmentPackageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN]))
):
    db_package = EquipmentPackage(**package.dict())
    db.add(db_package)
    db.commit()
    db.refresh(db_package)
    return db_package


@app.get("/equipment-packages/", response_model=List[EquipmentPackageResponse])
def list_equipment_packages(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.query(EquipmentPackage).filter(EquipmentPackage.is_active == 1).all()


@app.put("/equipment-packages/{package_id}", response_model=EquipmentPackageResponse)
def update_equipment_package(
    package_id: int,
    package: EquipmentPackageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN]))
):
    db_package = db.query(EquipmentPackage).filter(EquipmentPackage.id == package_id).first()
    if not db_package:
        raise HTTPException(status_code=404, detail="Package not found")
    for key, value in package.dict().items():
        setattr(db_package, key, value)
    db.commit()
    db.refresh(db_package)
    return db_package


@app.delete("/equipment-packages/{package_id}")
def delete_equipment_package(
    package_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN]))
):
    db_package = db.query(EquipmentPackage).filter(EquipmentPackage.id == package_id).first()
    if not db_package:
        raise HTTPException(status_code=404, detail="Package not found")
    db_package.is_active = 0
    db.commit()
    return {"message": "Package deleted"}


@app.post("/time-slots/", response_model=TimeSlotResponse)
def create_time_slot(
    slot: TimeSlotCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN]))
):
    db_slot = TimeSlot(**slot.dict())
    db.add(db_slot)
    db.commit()
    db.refresh(db_slot)
    return db_slot


@app.get("/time-slots/", response_model=List[TimeSlotResponse])
def list_time_slots(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.query(TimeSlot).filter(TimeSlot.is_active == 1).all()


@app.put("/time-slots/{slot_id}", response_model=TimeSlotResponse)
def update_time_slot(
    slot_id: int,
    slot: TimeSlotCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN]))
):
    db_slot = db.query(TimeSlot).filter(TimeSlot.id == slot_id).first()
    if not db_slot:
        raise HTTPException(status_code=404, detail="Slot not found")
    for key, value in slot.dict().items():
        setattr(db_slot, key, value)
    db.commit()
    db.refresh(db_slot)
    return db_slot


@app.delete("/time-slots/{slot_id}")
def delete_time_slot(
    slot_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN]))
):
    db_slot = db.query(TimeSlot).filter(TimeSlot.id == slot_id).first()
    if not db_slot:
        raise HTTPException(status_code=404, detail="Slot not found")
    db_slot.is_active = 0
    db.commit()
    return {"message": "Slot deleted"}


@app.post("/tasks/", response_model=TaskResponse)
def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.APPLICANT, UserRole.ADMIN]))
):
    room = db.query(MeetingRoom).filter(
        MeetingRoom.id == task.meeting_room_id, MeetingRoom.is_active == 1
    ).first()
    if not room:
        raise HTTPException(status_code=400, detail="所选会议室不存在或已停用")

    template = db.query(SetupTemplate).filter(
        SetupTemplate.id == task.template_id, SetupTemplate.is_active == 1
    ).first()
    if not template:
        raise HTTPException(status_code=400, detail="所选布置模板不存在或已停用")

    package = db.query(EquipmentPackage).filter(
        EquipmentPackage.id == task.equipment_package_id, EquipmentPackage.is_active == 1
    ).first()
    if not package:
        raise HTTPException(status_code=400, detail="所选设备包不存在或已停用")

    slot = db.query(TimeSlot).filter(
        TimeSlot.id == task.time_slot_id, TimeSlot.is_active == 1
    ).first()
    if not slot:
        raise HTTPException(status_code=400, detail="所选时段不存在或已停用")

    db_task = Task(
        **task.dict(),
        applicant_id=current_user.id,
        status=TaskStatus.PENDING_CONFIRM
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)

    history = TaskHistory(
        task_id=db_task.id,
        action="create",
        field_name=None,
        old_value=None,
        new_value=task.dict(),
        created_by=current_user.id
    )
    db.add(history)
    db.commit()

    return db_task


@app.get("/tasks/", response_model=List[TaskResponse])
def list_tasks(
    status: TaskStatus = None,
    priority: TaskPriority = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Task)
    if current_user.role == UserRole.APPLICANT:
        query = query.filter(Task.applicant_id == current_user.id)
    elif current_user.role == UserRole.STAFF:
        query = query.filter(
            or_(
                Task.staff_id == current_user.id,
                and_(Task.staff_id.is_(None), Task.status == TaskStatus.PENDING_CONFIRM)
            )
        )
    if status:
        query = query.filter(Task.status == status)
    if priority:
        query = query.filter(Task.priority == priority)
    return query.order_by(Task.created_at.desc()).all()


@app.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if current_user.role == UserRole.APPLICANT and task.applicant_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    if current_user.role == UserRole.STAFF:
        is_assigned_to_me = task.staff_id == current_user.id
        is_open_for_pickup = task.staff_id is None and task.status == TaskStatus.PENDING_CONFIRM
        if not is_assigned_to_me and not is_open_for_pickup:
            raise HTTPException(status_code=403, detail="Access denied")
    return task


@app.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    task_update: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.APPLICANT, UserRole.ADMIN]))
):
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    if current_user.role == UserRole.APPLICANT and db_task.applicant_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    if current_user.role == UserRole.APPLICANT and db_task.status not in [
        TaskStatus.PENDING_CONFIRM, TaskStatus.PENDING_SETUP
    ]:
        raise HTTPException(status_code=400, detail="当前状态不可编辑任务信息")

    update_data = task_update.dict(exclude_unset=True)

    if "meeting_room_id" in update_data:
        room = db.query(MeetingRoom).filter(
            MeetingRoom.id == update_data["meeting_room_id"], MeetingRoom.is_active == 1
        ).first()
        if not room:
            raise HTTPException(status_code=400, detail="所选会议室不存在或已停用")

    if "template_id" in update_data:
        tpl = db.query(SetupTemplate).filter(
            SetupTemplate.id == update_data["template_id"], SetupTemplate.is_active == 1
        ).first()
        if not tpl:
            raise HTTPException(status_code=400, detail="所选布置模板不存在或已停用")

    if "equipment_package_id" in update_data:
        pkg = db.query(EquipmentPackage).filter(
            EquipmentPackage.id == update_data["equipment_package_id"], EquipmentPackage.is_active == 1
        ).first()
        if not pkg:
            raise HTTPException(status_code=400, detail="所选设备包不存在或已停用")

    if "time_slot_id" in update_data:
        slot = db.query(TimeSlot).filter(
            TimeSlot.id == update_data["time_slot_id"], TimeSlot.is_active == 1
        ).first()
        if not slot:
            raise HTTPException(status_code=400, detail="所选时段不存在或已停用")

    track_fields = ["title", "seats", "equipment_package_id", "time_slot_id", "remarks", "meeting_date", "meeting_room_id", "template_id"]

    for field, new_value in update_data.items():
        old_value = getattr(db_task, field)
        if old_value != new_value:
            if field in track_fields:
                history = TaskHistory(
                    task_id=db_task.id,
                    action="update",
                    field_name=field,
                    old_value=old_value,
                    new_value=new_value,
                    created_by=current_user.id
                )
                db.add(history)
            setattr(db_task, field, new_value)

    db.commit()
    db.refresh(db_task)
    return db_task


@app.post("/tasks/{task_id}/undo", response_model=UndoResponse)
def undo_task_change(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.APPLICANT, UserRole.ADMIN]))
):
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    if current_user.role == UserRole.APPLICANT and db_task.applicant_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    update_histories = db.query(TaskHistory).filter(
        TaskHistory.task_id == task_id,
        TaskHistory.action == "update"
    ).order_by(TaskHistory.created_at.desc()).all()

    if not update_histories:
        raise HTTPException(status_code=400, detail="No changes to undo")

    last_history = update_histories[0]
    field_name = last_history.field_name
    old_value = last_history.old_value

    if field_name and hasattr(db_task, field_name):
        setattr(db_task, field_name, old_value)

    db.delete(last_history)

    undo_history = TaskHistory(
        task_id=db_task.id,
        action="undo",
        field_name=field_name,
        old_value=last_history.new_value,
        new_value=old_value,
        created_by=current_user.id
    )
    db.add(undo_history)

    db.commit()
    db.refresh(db_task)

    return {
        "success": True,
        "message": f"Undo successful: reverted {field_name}",
        "task": db_task
    }


@app.post("/tasks/{task_id}/redo", response_model=UndoResponse)
def redo_task_change(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.APPLICANT, UserRole.ADMIN]))
):
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    if current_user.role == UserRole.APPLICANT and db_task.applicant_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    undo_histories = db.query(TaskHistory).filter(
        TaskHistory.task_id == task_id,
        TaskHistory.action == "undo"
    ).order_by(TaskHistory.created_at.desc()).all()

    if not undo_histories:
        raise HTTPException(status_code=400, detail="No undone changes to redo")

    last_undo = undo_histories[0]
    field_name = last_undo.field_name
    new_value = last_undo.old_value

    if field_name and hasattr(db_task, field_name):
        setattr(db_task, field_name, new_value)

    db.delete(last_undo)

    redo_history = TaskHistory(
        task_id=db_task.id,
        action="update",
        field_name=field_name,
        old_value=last_undo.new_value,
        new_value=new_value,
        created_by=current_user.id
    )
    db.add(redo_history)

    db.commit()
    db.refresh(db_task)

    return {
        "success": True,
        "message": f"Redo successful: restored {field_name}",
        "task": db_task
    }


@app.put("/tasks/{task_id}/status", response_model=TaskResponse)
def update_task_status(
    task_id: int,
    status_update: TaskStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    old_status = db_task.status
    is_rework = status_update.rework_reason is not None
    target_status = TaskStatus.PENDING_SETUP if is_rework else status_update.status

    VALID_TRANSITIONS = {
        TaskStatus.PENDING_CONFIRM: {TaskStatus.PENDING_SETUP, TaskStatus.CANCELLED},
        TaskStatus.PENDING_SETUP: {TaskStatus.SETTING_UP, TaskStatus.CANCELLED},
        TaskStatus.SETTING_UP: {TaskStatus.PENDING_ACCEPT, TaskStatus.CANCELLED},
        TaskStatus.PENDING_ACCEPT: {TaskStatus.COMPLETED, TaskStatus.PENDING_SETUP, TaskStatus.CANCELLED},
        TaskStatus.COMPLETED: set(),
        TaskStatus.CANCELLED: set(),
    }

    if target_status not in VALID_TRANSITIONS.get(old_status, set()):
        raise HTTPException(
            status_code=400,
            detail=f"不允许从 {old_status.value} 状态变更为 {target_status.value} 状态"
        )

    is_admin = current_user.role == UserRole.ADMIN
    is_staff = current_user.role == UserRole.STAFF
    is_applicant = current_user.role == UserRole.APPLICANT

    if target_status == TaskStatus.PENDING_SETUP:
        if is_rework:
            if not is_admin and not (is_applicant and db_task.applicant_id == current_user.id):
                raise HTTPException(status_code=403, detail="仅申请人或管理员可要求返工")
            if old_status != TaskStatus.PENDING_ACCEPT:
                raise HTTPException(status_code=400, detail="仅待验收状态可要求返工")
            db_task.rework_reason = status_update.rework_reason
        else:
            if not is_admin and not is_staff:
                raise HTTPException(status_code=403, detail="仅会务人员或管理员可接单")
            if db_task.staff_id is not None and db_task.staff_id != current_user.id and not is_admin:
                raise HTTPException(status_code=403, detail="该任务已被其他会务人员接单")
            db_task.staff_id = current_user.id

    elif target_status == TaskStatus.SETTING_UP:
        if not is_admin and not is_staff:
            raise HTTPException(status_code=403, detail="仅会务人员或管理员可开始布置")
        if not is_admin and db_task.staff_id != current_user.id:
            raise HTTPException(status_code=403, detail="仅负责该任务的会务人员可操作")

    elif target_status == TaskStatus.PENDING_ACCEPT:
        if not is_admin and not is_staff:
            raise HTTPException(status_code=403, detail="仅会务人员或管理员可提交布置完成")
        if not is_admin and db_task.staff_id != current_user.id:
            raise HTTPException(status_code=403, detail="仅负责该任务的会务人员可操作")

    elif target_status == TaskStatus.COMPLETED:
        if not is_admin and not (is_applicant and db_task.applicant_id == current_user.id):
            raise HTTPException(status_code=403, detail="仅申请人本人或管理员可确认验收")

    elif target_status == TaskStatus.CANCELLED:
        if is_applicant and db_task.applicant_id != current_user.id:
            raise HTTPException(status_code=403, detail="仅可取消自己申请的任务")
        if is_staff:
            raise HTTPException(status_code=403, detail="会务人员不可取消任务")

    db_task.status = target_status

    history = TaskHistory(
        task_id=db_task.id,
        action="status_change",
        field_name="status",
        old_value=old_status.value if isinstance(old_status, TaskStatus) else old_status,
        new_value=target_status.value if isinstance(target_status, TaskStatus) else target_status,
        created_by=current_user.id
    )
    db.add(history)

    db.commit()
    db.refresh(db_task)
    return db_task


@app.get("/dashboard/stats", response_model=DashboardStats)
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    rooms = db.query(MeetingRoom).all()
    room_occupancy = []
    for room in rooms:
        tasks_count = db.query(Task).filter(
            Task.meeting_room_id == room.id,
            Task.status != TaskStatus.CANCELLED
        ).count()
        room_occupancy.append({"name": room.name, "count": tasks_count})

    total_tasks = db.query(Task).count()
    completed_tasks = db.query(Task).filter(Task.status == TaskStatus.COMPLETED).count()
    completion_rate = {
        "total": total_tasks,
        "completed": completed_tasks,
        "rate": round(completed_tasks / total_tasks * 100, 2) if total_tasks > 0 else 0
    }

    rework_reasons = []
    rework_tasks = db.query(Task).filter(Task.rework_reason.isnot(None)).all()
    reason_counts = {}
    for task in rework_tasks:
        reason = task.rework_reason or "未说明"
        reason_counts[reason] = reason_counts.get(reason, 0) + 1
    for reason, count in reason_counts.items():
        rework_reasons.append({"name": reason[:20], "value": count})

    equipment_demand = []
    packages = db.query(EquipmentPackage).all()
    for pkg in packages:
        count = db.query(Task).filter(Task.equipment_package_id == pkg.id).count()
        equipment_demand.append({"name": pkg.name, "value": count})

    return {
        "room_occupancy": room_occupancy,
        "completion_rate": completion_rate,
        "rework_reasons": rework_reasons,
        "equipment_demand": equipment_demand
    }


@app.get("/export/tasks")
def export_tasks(
    format: str = "xlsx",
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.STAFF]))
):
    tasks = db.query(Task).all()
    data = []
    for task in tasks:
        data.append({
            "ID": task.id,
            "标题": task.title,
            "会议室": task.meeting_room.name if task.meeting_room else "",
            "布置模板": task.template.name if task.template else "",
            "设备包": task.equipment_package.name if task.equipment_package else "",
            "时段": task.time_slot.name if task.time_slot else "",
            "会议日期": task.meeting_date,
            "座位数": task.seats,
            "状态": task.status,
            "申请人": task.applicant.full_name if task.applicant else "",
            "会务人员": task.staff.full_name if task.staff else "",
            "创建时间": task.created_at.strftime("%Y-%m-%d %H:%M:%S")
        })

    df = pd.DataFrame(data)
    filename = f"tasks_export_{datetime.now().strftime('%Y%m%d%H%M%S')}.{format}"
    filepath = f"/tmp/{filename}"

    if format == "xlsx":
        df.to_excel(filepath, index=False, engine="openpyxl")
    else:
        df.to_csv(filepath, index=False, encoding="utf-8-sig")

    return FileResponse(
        filepath,
        media_type="application/octet-stream",
        filename=filename
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8010)

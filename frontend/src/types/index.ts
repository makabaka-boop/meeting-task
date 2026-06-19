export interface User {
  id: number
  username: string
  full_name: string
  role: 'admin' | 'staff' | 'applicant'
  created_at: string
}

export interface MeetingRoom {
  id: number
  name: string
  location: string
  capacity: number
  description: string
  is_active: number
  created_at: string
}

export interface SetupTemplate {
  id: number
  name: string
  description: string
  default_seats: number
  layout_config: any
  is_active: number
  created_at: string
}

export interface EquipmentPackage {
  id: number
  name: string
  description: string
  items: any
  is_active: number
  created_at: string
}

export interface TimeSlot {
  id: number
  name: string
  start_time: string
  end_time: string
  is_active: number
}

export interface TaskHistory {
  id: number
  action: string
  field_name: string | null
  old_value: any
  new_value: any
  created_by: number
  created_at: string
}

export interface Task {
  id: number
  title: string
  meeting_room_id: number
  template_id: number
  equipment_package_id: number
  time_slot_id: number
  meeting_date: string
  seats: number
  remarks: string | null
  status: TaskStatus
  applicant_id: number
  staff_id: number | null
  rework_reason: string | null
  priority: TaskPriority
  deadline: string | null
  created_at: string
  updated_at: string
  meeting_room: MeetingRoom
  template: SetupTemplate
  equipment_package: EquipmentPackage
  time_slot: TimeSlot
  applicant: User
  staff: User | null
  history: TaskHistory[]
}

export type TaskStatus = 'pending_confirm' | 'pending_setup' | 'setting_up' | 'pending_accept' | 'completed' | 'cancelled'

export type TaskPriority = 'normal' | 'urgent'

export interface DashboardStats {
  room_occupancy: Array<{ name: string; count: number }>
  completion_rate: { total: number; completed: number; rate: number }
  rework_reasons: Array<{ name: string; value: number }>
  equipment_demand: Array<{ name: string; value: number }>
}

export const statusMap: Record<TaskStatus, string> = {
  pending_confirm: '待确认',
  pending_setup: '待布置',
  setting_up: '布置中',
  pending_accept: '待验收',
  completed: '已完成',
  cancelled: '已取消'
}

export const roleMap: Record<string, string> = {
  admin: '管理员',
  staff: '会务人员',
  applicant: '申请人'
}

export const priorityMap: Record<TaskPriority, string> = {
  normal: '普通',
  urgent: '紧急'
}

export const priorityTypeMap: Record<TaskPriority, string> = {
  normal: 'info',
  urgent: 'danger'
}

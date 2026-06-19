import request from '@/utils/request'
import type {
  MeetingRoom, SetupTemplate, EquipmentPackage, TimeSlot, Task, DashboardStats, User
} from '@/types'

export const login = (username: string, password: string) => {
  const formData = new FormData()
  formData.append('username', username)
  formData.append('password', password)
  return request.post('/token', formData)
}

export const getUsers = () => request.get<User[]>('/users')
export const createUser = (data: any) => request.post('/users', data)

export const getMeetingRooms = () => request.get<MeetingRoom[]>('/meeting-rooms')
export const createMeetingRoom = (data: any) => request.post('/meeting-rooms', data)
export const updateMeetingRoom = (id: number, data: any) => request.put(`/meeting-rooms/${id}`, data)
export const deleteMeetingRoom = (id: number) => request.delete(`/meeting-rooms/${id}`)

export const getSetupTemplates = () => request.get<SetupTemplate[]>('/setup-templates')
export const createSetupTemplate = (data: any) => request.post('/setup-templates', data)
export const updateSetupTemplate = (id: number, data: any) => request.put(`/setup-templates/${id}`, data)
export const deleteSetupTemplate = (id: number) => request.delete(`/setup-templates/${id}`)

export const getEquipmentPackages = () => request.get<EquipmentPackage[]>('/equipment-packages')
export const createEquipmentPackage = (data: any) => request.post('/equipment-packages', data)
export const updateEquipmentPackage = (id: number, data: any) => request.put(`/equipment-packages/${id}`, data)
export const deleteEquipmentPackage = (id: number) => request.delete(`/equipment-packages/${id}`)

export const getTimeSlots = () => request.get<TimeSlot[]>('/time-slots')
export const createTimeSlot = (data: any) => request.post('/time-slots', data)
export const updateTimeSlot = (id: number, data: any) => request.put(`/time-slots/${id}`, data)
export const deleteTimeSlot = (id: number) => request.delete(`/time-slots/${id}`)

export const getTasks = (status?: string, priority?: string) => {
  const params: Record<string, string> = {}
  if (status) params.status = status
  if (priority) params.priority = priority
  return request.get<Task[]>('/tasks', { params })
}
export const getTask = (id: number) => request.get<Task>(`/tasks/${id}`)
export const createTask = (data: any) => request.post('/tasks', data)
export const updateTask = (id: number, data: any) => request.put(`/tasks/${id}`, data)
export const updateTaskStatus = (id: number, data: any) => request.put(`/tasks/${id}/status`, data)
export const undoTask = (id: number) => request.post(`/tasks/${id}/undo`)
export const redoTask = (id: number) => request.post(`/tasks/${id}/redo`)

export const getDashboardStats = () => request.get<DashboardStats>('/dashboard/stats')
export const exportTasks = (format: string = 'xlsx') => {
  return request.get('/export/tasks', {
    params: { format },
    responseType: 'blob'
  })
}

<template>
  <div class="task-detail">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>任务详情</span>
          <div>
            <el-button v-if="canEdit" type="primary" @click="$router.push(`/tasks/${task.id}/edit`)">编辑</el-button>
            <el-button v-if="canUndo" :disabled="!hasUpdateHistory" @click="handleUndo">
              <el-icon><RefreshLeft /></el-icon>撤销
            </el-button>
            <el-button v-if="canRedo" :disabled="!hasUndoHistory" @click="handleRedo">
              <el-icon><RefreshRight /></el-icon>重做
            </el-button>
            <el-button @click="$router.back()">返回</el-button>
          </div>
        </div>
      </template>

      <el-descriptions :column="2" border>
        <el-descriptions-item label="任务标题">{{ task.title }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(task.status)">{{ statusMap[task.status] }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="优先级">
          <el-tag :type="task.priority === 'urgent' ? 'danger' : 'info'">{{ task.priority === 'urgent' ? '紧急' : '普通' }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="会议室">{{ task.meeting_room?.name }}</el-descriptions-item>
        <el-descriptions-item label="布置模板">{{ task.template?.name }}</el-descriptions-item>
        <el-descriptions-item label="设备包">{{ task.equipment_package?.name }}</el-descriptions-item>
        <el-descriptions-item label="时段">{{ task.time_slot?.name }}</el-descriptions-item>
        <el-descriptions-item label="会议日期">{{ task.meeting_date }}</el-descriptions-item>
        <el-descriptions-item label="座位数">{{ task.seats }}</el-descriptions-item>
        <el-descriptions-item label="最晚完成时间">{{ task.deadline || '-' }}</el-descriptions-item>
        <el-descriptions-item label="申请人">{{ task.applicant?.full_name }}</el-descriptions-item>
        <el-descriptions-item label="会务人员">{{ task.staff?.full_name || '-' }}</el-descriptions-item>
        <el-descriptions-item v-if="task.rework_reason" label="返工原因" :span="2">
          <span style="color: #e6a23c">{{ task.rework_reason }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ task.remarks || '-' }}</el-descriptions-item>
      </el-descriptions>

      <el-divider content-position="left">状态流转</el-divider>
      <div class="status-actions">
        <el-button v-if="canAccept" type="primary" @click="handleStatusChange('pending_setup')">接单</el-button>
        <el-button v-if="canStart" type="warning" @click="handleStatusChange('setting_up')">开始布置</el-button>
        <el-button v-if="canFinish" type="success" @click="handleStatusChange('pending_accept')">布置完成</el-button>
        <el-button v-if="canAcceptComplete" type="success" @click="handleStatusChange('completed')">验收通过</el-button>
        <el-button v-if="canRework" type="warning" @click="showReworkDialog = true">要求返工</el-button>
        <el-button v-if="canCancel" type="danger" @click="handleStatusChange('cancelled')">取消</el-button>
      </div>

      <el-divider content-position="left">操作历史</el-divider>
      <el-timeline>
        <el-timeline-item
          v-for="item in task.history"
          :key="item.id"
          :timestamp="item.created_at"
          placement="top"
        >
          <el-card>
            <h4>{{ getActionText(item.action) }}</h4>
            <p v-if="item.field_name">字段: {{ item.field_name }}</p>
            <p v-if="item.old_value !== null && item.old_value !== undefined">原值: {{ formatValue(item.old_value) }}</p>
            <p v-if="item.new_value !== null && item.new_value !== undefined">新值: {{ formatValue(item.new_value) }}</p>
          </el-card>
        </el-timeline-item>
      </el-timeline>
    </el-card>

    <el-dialog v-model="showReworkDialog" title="返工原因" width="500px">
      <el-form label-width="80px">
        <el-form-item label="原因">
          <el-input v-model="reworkReason" type="textarea" :rows="4" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showReworkDialog = false">取消</el-button>
        <el-button type="primary" @click="handleRework">确认</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getTask, updateTaskStatus, undoTask, redoTask } from '@/api'
import { useUserStore } from '@/stores/user'
import { statusMap, type Task, type TaskStatus } from '@/types'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const taskId = Number(route.params.id)

const task = ref<Task>({} as Task)
const showReworkDialog = ref(false)
const reworkReason = ref('')

const userRole = computed(() => userStore.userRole)
const userId = computed(() => userStore.userId)

const hasUpdateHistory = computed(() => {
  return task.value.history?.some(h => h.action === 'update')
})

const hasUndoHistory = computed(() => {
  return task.value.history?.some(h => h.action === 'undo')
})

const canUndo = computed(() => {
  return userRole.value === 'admin' || userRole.value === 'applicant'
})

const canRedo = computed(() => {
  return userRole.value === 'admin' || userRole.value === 'applicant'
})

const canEdit = computed(() => {
  if (userRole.value === 'admin') return true
  if (userRole.value === 'applicant' && task.value.applicant_id === userId.value) {
    return ['pending_confirm', 'pending_setup'].includes(task.value.status)
  }
  return false
})

const canAccept = computed(() => {
  return task.value.status === 'pending_confirm' &&
    (userRole.value === 'admin' || userRole.value === 'staff')
})

const canStart = computed(() => {
  return task.value.status === 'pending_setup' &&
    (userRole.value === 'admin' || 
     (userRole.value === 'staff' && task.value.staff_id === userId.value))
})

const canFinish = computed(() => {
  return task.value.status === 'setting_up' &&
    (userRole.value === 'admin' || 
     (userRole.value === 'staff' && task.value.staff_id === userId.value))
})

const canAcceptComplete = computed(() => {
  return task.value.status === 'pending_accept' &&
    (userRole.value === 'admin' || (userRole.value === 'applicant' && task.value.applicant_id === userId.value))
})

const canRework = computed(() => {
  return task.value.status === 'pending_accept' &&
    (userRole.value === 'admin' || (userRole.value === 'applicant' && task.value.applicant_id === userId.value))
})

const canCancel = computed(() => {
  if (task.value.status === 'completed' || task.value.status === 'cancelled') return false
  if (userRole.value === 'admin') return true
  if (userRole.value === 'applicant' && task.value.applicant_id === userId.value) return true
  return false
})

const getStatusType = (status: TaskStatus) => {
  const typeMap: Record<TaskStatus, string> = {
    pending_confirm: 'warning',
    pending_setup: 'info',
    setting_up: 'primary',
    pending_accept: 'warning',
    completed: 'success',
    cancelled: 'danger'
  }
  return typeMap[status]
}

const getActionText = (action: string) => {
  const map: Record<string, string> = {
    create: '创建任务',
    update: '更新信息',
    undo: '撤销操作',
    status_change: '状态变更',
    rework_request: '要求返工'
  }
  return map[action] || action
}

const formatValue = (val: any) => {
  if (typeof val === 'object') return JSON.stringify(val)
  return String(val)
}

const loadTask = async () => {
  try {
    const res: any = await getTask(taskId)
    task.value = res
  } catch (error: any) {
    console.error(error)
    const errorMsg = error?.response?.data?.detail || '加载失败'
    ElMessage.error(errorMsg)
  }
}

const handleStatusChange = async (status: TaskStatus) => {
  try {
    await updateTaskStatus(taskId, { status })
    ElMessage.success('操作成功')
    loadTask()
  } catch (error: any) {
    console.error(error)
    const errorMsg = error?.response?.data?.detail || '操作失败'
    ElMessage.error(errorMsg)
  }
}

const handleRework = async () => {
  if (!reworkReason.value) {
    ElMessage.warning('请填写返工原因')
    return
  }
  try {
    await updateTaskStatus(taskId, { status: 'pending_setup', rework_reason: reworkReason.value })
    ElMessage.success('已要求返工')
    showReworkDialog.value = false
    reworkReason.value = ''
    loadTask()
  } catch (error: any) {
    console.error(error)
    const errorMsg = error?.response?.data?.detail || '操作失败'
    ElMessage.error(errorMsg)
  }
}

const handleUndo = async () => {
  try {
    await undoTask(taskId)
    ElMessage.success('撤销成功')
    loadTask()
  } catch (error: any) {
    console.error(error)
    const errorMsg = error?.response?.data?.detail || '撤销失败'
    ElMessage.error(errorMsg)
  }
}

const handleRedo = async () => {
  try {
    await redoTask(taskId)
    ElMessage.success('重做成功')
    loadTask()
  } catch (error: any) {
    console.error(error)
    const errorMsg = error?.response?.data?.detail || '重做失败'
    ElMessage.error(errorMsg)
  }
}

onMounted(() => {
  loadTask()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.status-actions {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.el-timeline {
  margin-top: 20px;
}

.el-card h4 {
  margin: 0 0 10px 0;
  font-size: 14px;
}

.el-card p {
  margin: 5px 0;
  font-size: 12px;
  color: #666;
  word-break: break-all;
}
</style>

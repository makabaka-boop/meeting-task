<template>
  <div class="tasks-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>任务列表</span>
          <div class="header-actions">
            <el-select v-model="filterStatus" placeholder="筛选状态" style="width: 150px; margin-right: 10px" @change="loadTasks">
              <el-option label="全部" value="" />
              <el-option v-for="(label, value) in statusMap" :key="value" :label="label" :value="value" />
            </el-select>
            <el-select v-model="filterPriority" placeholder="筛选优先级" style="width: 150px; margin-right: 10px" @change="loadTasks">
              <el-option label="全部" value="" />
              <el-option v-for="(label, value) in priorityMap" :key="value" :label="label" :value="value" />
            </el-select>
            <el-button v-if="userRole === 'admin' || userRole === 'staff'" type="success" @click="handleExport">导出</el-button>
            <el-button v-if="userRole === 'admin' || userRole === 'applicant'" type="primary" @click="$router.push('/tasks/create')">创建任务</el-button>
          </div>
        </div>
      </template>
      <el-table :data="tasks" stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="title" label="任务标题" min-width="150">
          <template #default="{ row }">
            <div class="task-title-cell">
              <span>{{ row.title }}</span>
              <el-tag v-if="isOverdue(row)" type="danger" size="small" style="margin-left: 8px">已逾期</el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="优先级" width="90">
          <template #default="{ row }">
            <el-tag :type="priorityTypeMap[row.priority]">{{ priorityMap[row.priority] }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="meeting_room.name" label="会议室" width="120" />
        <el-table-column prop="meeting_date" label="会议日期" width="120" />
        <el-table-column prop="time_slot.name" label="时段" width="120" />
        <el-table-column label="最晚完成时间" width="170">
          <template #default="{ row }">
            <span :class="{ 'overdue-text': isOverdue(row) }">
              {{ row.deadline || '-' }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ statusMap[row.status] }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="applicant.full_name" label="申请人" width="100" />
        <el-table-column prop="staff.full_name" label="会务人员" width="100">
          <template #default="{ row }">
            {{ row.staff?.full_name || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="$router.push(`/tasks/${row.id}`)">详情</el-button>
            <el-button
              v-if="canEditTask(row)"
              type="warning"
              link
              @click="$router.push(`/tasks/${row.id}/edit`)"
            >编辑</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getTasks, exportTasks } from '@/api'
import { useUserStore } from '@/stores/user'
import { statusMap, priorityMap, priorityTypeMap, type Task, type TaskStatus, type TaskPriority } from '@/types'

const router = useRouter()
const userStore = useUserStore()
const tasks = ref<Task[]>([])
const filterStatus = ref<string>('')
const filterPriority = ref<string>('')

const userRole = computed(() => userStore.userRole)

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

const loadTasks = async () => {
  try {
    const res: any = await getTasks(
      filterStatus.value || undefined,
      filterPriority.value || undefined
    )
    tasks.value = res
  } catch (error) {
    console.error(error)
  }
}

const isOverdue = (task: Task): boolean => {
  if (!task.deadline) return false
  const overdueStatuses: TaskStatus[] = ['pending_confirm', 'pending_setup', 'setting_up']
  if (!overdueStatuses.includes(task.status)) return false
  const now = new Date()
  const deadline = new Date(task.deadline)
  return now > deadline
}

const canEditTask = (task: Task): boolean => {
  if (userRole.value === 'admin') return true
  if (userRole.value === 'applicant' && task.applicant_id === userStore.userId) {
    return task.status === 'pending_confirm' || task.status === 'pending_setup'
  }
  return false
}

const handleExport = async () => {
  try {
    const blob: any = await exportTasks('xlsx')
    const url = window.URL.createObjectURL(new Blob([blob]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `tasks_${Date.now()}.xlsx`)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    ElMessage.success('导出成功')
  } catch (error) {
    console.error(error)
  }
}

onMounted(() => {
  loadTasks()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  align-items: center;
}

.task-title-cell {
  display: flex;
  align-items: center;
}

.overdue-text {
  color: #f56c6c;
  font-weight: bold;
}
</style>

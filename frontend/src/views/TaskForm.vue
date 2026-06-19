<template>
  <div class="task-form">
    <el-card>
      <template #header>
        <span>{{ isEdit ? '编辑布置任务' : '创建布置任务' }}</span>
      </template>
      <el-form :model="form" :rules="rules" ref="formRef" label-width="120px">
        <el-form-item label="任务标题" prop="title">
          <el-input v-model="form.title" placeholder="请输入任务标题" />
        </el-form-item>
        <el-form-item label="会议室" prop="meeting_room_id">
          <el-select v-model="form.meeting_room_id" placeholder="请选择会议室" style="width: 100%">
            <el-option v-for="room in rooms" :key="room.id" :label="room.name" :value="room.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="布置模板" prop="template_id">
          <el-select v-model="form.template_id" placeholder="请选择布置模板" style="width: 100%">
            <el-option v-for="tpl in templates" :key="tpl.id" :label="tpl.name" :value="tpl.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="设备包" prop="equipment_package_id">
          <el-select v-model="form.equipment_package_id" placeholder="请选择设备包" style="width: 100%">
            <el-option v-for="pkg in packages" :key="pkg.id" :label="pkg.name" :value="pkg.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="会议日期" prop="meeting_date">
          <el-date-picker v-model="form.meeting_date" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="时段" prop="time_slot_id">
          <el-select v-model="form.time_slot_id" placeholder="请选择时段" style="width: 100%">
            <el-option v-for="slot in slots" :key="slot.id" :label="`${slot.name} (${slot.start_time}-${slot.end_time})`" :value="slot.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="座位数" prop="seats">
          <el-input-number v-model="form.seats" :min="1" :max="1000" />
        </el-form-item>
        <el-form-item label="优先级" prop="priority">
          <el-select v-model="form.priority" placeholder="请选择优先级" style="width: 200px">
            <el-option label="普通" value="normal" />
            <el-option label="紧急" value="urgent" />
          </el-select>
        </el-form-item>
        <el-form-item label="最晚完成时间" prop="deadline">
          <el-date-picker v-model="form.deadline" type="datetime" placeholder="选择截止时间" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" />
        </el-form-item>
        <el-form-item label="备注" prop="remarks">
          <el-input v-model="form.remarks" type="textarea" :rows="4" placeholder="请输入备注" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSubmit" :loading="loading">{{ isEdit ? '保存修改' : '提交' }}</el-button>
          <el-button @click="$router.back()">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import {
  createTask,
  updateTask,
  getTask,
  getMeetingRooms,
  getSetupTemplates,
  getEquipmentPackages,
  getTimeSlots
} from '@/api'
import type { MeetingRoom, SetupTemplate, EquipmentPackage, TimeSlot } from '@/types'

const route = useRoute()
const router = useRouter()
const formRef = ref<FormInstance>()
const loading = ref(false)

const isEdit = computed(() => !!route.params.id)
const taskId = computed(() => Number(route.params.id))

const rooms = ref<MeetingRoom[]>([])
const templates = ref<SetupTemplate[]>([])
const packages = ref<EquipmentPackage[]>([])
const slots = ref<TimeSlot[]>([])

const form = reactive({
  title: '',
  meeting_room_id: null as unknown as number,
  template_id: null as unknown as number,
  equipment_package_id: null as unknown as number,
  time_slot_id: null as unknown as number,
  meeting_date: '',
  seats: 10,
  priority: 'normal' as 'normal' | 'urgent',
  deadline: null as string | null,
  remarks: ''
})

const rules: FormRules = {
  title: [{ required: true, message: '请输入任务标题', trigger: 'blur' }],
  meeting_room_id: [{ required: true, message: '请选择会议室', trigger: 'change' }],
  template_id: [{ required: true, message: '请选择布置模板', trigger: 'change' }],
  equipment_package_id: [{ required: true, message: '请选择设备包', trigger: 'change' }],
  time_slot_id: [{ required: true, message: '请选择时段', trigger: 'change' }],
  meeting_date: [{ required: true, message: '请选择会议日期', trigger: 'change' }],
  seats: [{ required: true, message: '请输入座位数', trigger: 'blur' }]
}

const loadOptions = async () => {
  const [roomsRes, templatesRes, packagesRes, slotsRes] = await Promise.all([
    getMeetingRooms(),
    getSetupTemplates(),
    getEquipmentPackages(),
    getTimeSlots()
  ]) as any
  rooms.value = roomsRes
  templates.value = templatesRes
  packages.value = packagesRes
  slots.value = slotsRes
}

const loadTaskData = async () => {
  if (!isEdit.value) return
  try {
    const task: any = await getTask(taskId.value)
    form.title = task.title
    form.meeting_room_id = task.meeting_room_id
    form.template_id = task.template_id
    form.equipment_package_id = task.equipment_package_id
    form.time_slot_id = task.time_slot_id
    form.meeting_date = task.meeting_date
    form.seats = task.seats
    form.priority = task.priority
    form.deadline = task.deadline
    form.remarks = task.remarks || ''
  } catch (error) {
    console.error(error)
    ElMessage.error('加载任务数据失败')
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        const submitData = { ...form }
        if (isEdit.value) {
          await updateTask(taskId.value, submitData)
          ElMessage.success('修改成功')
        } else {
          await createTask(submitData)
          ElMessage.success('创建成功')
        }
        router.push('/tasks')
      } catch (error: any) {
        console.error(error)
        const errorMsg = error?.response?.data?.detail || '操作失败'
        ElMessage.error(errorMsg)
      } finally {
        loading.value = false
      }
    }
  })
}

onMounted(async () => {
  await loadOptions()
  await loadTaskData()
})
</script>

<style scoped>
.task-form {
  max-width: 800px;
}
</style>

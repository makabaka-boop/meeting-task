<template>
  <div class="task-form">
    <el-card>
      <template #header>
        <span>创建布置任务</span>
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
        <el-form-item label="备注" prop="remarks">
          <el-input v-model="form.remarks" type="textarea" :rows="4" placeholder="请输入备注" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSubmit" :loading="loading">提交</el-button>
          <el-button @click="$router.back()">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import {
  createTask,
  getMeetingRooms,
  getSetupTemplates,
  getEquipmentPackages,
  getTimeSlots
} from '@/api'
import type { MeetingRoom, SetupTemplate, EquipmentPackage, TimeSlot } from '@/types'

const router = useRouter()
const formRef = ref<FormInstance>()
const loading = ref(false)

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

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        await createTask(form)
        ElMessage.success('创建成功')
        router.push('/tasks')
      } catch (error) {
        console.error(error)
      } finally {
        loading.value = false
      }
    }
  })
}

onMounted(() => {
  loadOptions()
})
</script>

<style scoped>
.task-form {
  max-width: 800px;
}
</style>

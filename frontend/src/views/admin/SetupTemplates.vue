<template>
  <div class="setup-templates-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>布置模板管理</span>
          <el-button type="primary" @click="handleAdd">新增</el-button>
        </div>
      </template>
      <el-table :data="templates" stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="名称" width="150" />
        <el-table-column prop="default_seats" label="默认座位数" width="120" />
        <el-table-column prop="description" label="描述" />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="showDialog" :title="isEdit ? '编辑' : '新增' + '模板'" width="600px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input v-model="form.description" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="默认座位数" prop="default_seats">
          <el-input-number v-model="form.default_seats" :min="1" />
        </el-form-item>
        <el-form-item label="布局配置">
          <el-input v-model="layoutConfigStr" type="textarea" :rows="4" placeholder="JSON格式的布局配置" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { getSetupTemplates, createSetupTemplate, updateSetupTemplate, deleteSetupTemplate } from '@/api'
import type { SetupTemplate } from '@/types'

const templates = ref<SetupTemplate[]>([])
const showDialog = ref(false)
const isEdit = ref(false)
const editId = ref<number | null>(null)
const formRef = ref<FormInstance>()

const form = reactive({
  name: '',
  description: '',
  default_seats: 10,
  layout_config: {}
})

const layoutConfigStr = computed({
  get: () => JSON.stringify(form.layout_config, null, 2),
  set: (val) => {
    try {
      form.layout_config = JSON.parse(val)
    } catch {
      form.layout_config = {}
    }
  }
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入名称', trigger: 'blur' }],
  default_seats: [{ required: true, message: '请输入默认座位数', trigger: 'blur' }]
}

const loadData = async () => {
  try {
    const res: any = await getSetupTemplates()
    templates.value = res
  } catch (error) {
    console.error(error)
  }
}

const handleAdd = () => {
  isEdit.value = false
  editId.value = null
  form.name = ''
  form.description = ''
  form.default_seats = 10
  form.layout_config = {}
  showDialog.value = true
}

const handleEdit = (row: SetupTemplate) => {
  isEdit.value = true
  editId.value = row.id
  form.name = row.name
  form.description = row.description
  form.default_seats = row.default_seats
  form.layout_config = row.layout_config || {}
  showDialog.value = true
}

const handleDelete = async (row: SetupTemplate) => {
  try {
    await ElMessageBox.confirm('确定要删除吗?', '提示', { type: 'warning' })
    await deleteSetupTemplate(row.id)
    ElMessage.success('删除成功')
    loadData()
  } catch (error) {
    console.error(error)
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (valid) {
      try {
        if (isEdit.value && editId.value) {
          await updateSetupTemplate(editId.value, form)
          ElMessage.success('更新成功')
        } else {
          await createSetupTemplate(form)
          ElMessage.success('创建成功')
        }
        showDialog.value = false
        loadData()
      } catch (error) {
        console.error(error)
      }
    }
  })
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>

<template>
  <div class="equipment-packages-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>设备包管理</span>
          <el-button type="primary" @click="handleAdd">新增</el-button>
        </div>
      </template>
      <el-table :data="packages" stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="名称" width="150" />
        <el-table-column prop="description" label="描述" />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="showDialog" :title="isEdit ? '编辑' : '新增' + '设备包'" width="600px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input v-model="form.description" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="设备列表">
          <el-input v-model="itemsStr" type="textarea" :rows="6" placeholder="JSON格式的设备列表" />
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
import { getEquipmentPackages, createEquipmentPackage, updateEquipmentPackage, deleteEquipmentPackage } from '@/api'
import type { EquipmentPackage } from '@/types'

const packages = ref<EquipmentPackage[]>([])
const showDialog = ref(false)
const isEdit = ref(false)
const editId = ref<number | null>(null)
const formRef = ref<FormInstance>()

const form = reactive({
  name: '',
  description: '',
  items: []
})

const itemsStr = computed({
  get: () => JSON.stringify(form.items, null, 2),
  set: (val) => {
    try {
      form.items = JSON.parse(val)
    } catch {
      form.items = []
    }
  }
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入名称', trigger: 'blur' }]
}

const loadData = async () => {
  try {
    const res: any = await getEquipmentPackages()
    packages.value = res
  } catch (error) {
    console.error(error)
  }
}

const handleAdd = () => {
  isEdit.value = false
  editId.value = null
  form.name = ''
  form.description = ''
  form.items = []
  showDialog.value = true
}

const handleEdit = (row: EquipmentPackage) => {
  isEdit.value = true
  editId.value = row.id
  form.name = row.name
  form.description = row.description
  form.items = row.items || []
  showDialog.value = true
}

const handleDelete = async (row: EquipmentPackage) => {
  try {
    await ElMessageBox.confirm('确定要删除吗?', '提示', { type: 'warning' })
    await deleteEquipmentPackage(row.id)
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
          await updateEquipmentPackage(editId.value, form)
          ElMessage.success('更新成功')
        } else {
          await createEquipmentPackage(form)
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

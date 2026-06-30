<template>
  <div class="stations-page">
    <div class="page-header">
      <h2>工位管理</h2>
      <el-button type="primary" @click="showAddDialog = true">
        <el-icon><Plus /></el-icon> 新增工位
      </el-button>
    </div>

    <el-table :data="tableData" border stripe style="width: 100%">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="name" label="工位名称" />
      <el-table-column prop="location" label="位置" />
      <el-table-column label="操作" width="200">
        <template #default="scope">
          <el-button size="small" type="primary" @click="editItem(scope.row)">
            编辑
          </el-button>
          <el-button size="small" type="danger" @click="deleteItem(scope.row)">
            删除
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showAddDialog" :title="isEdit ? '编辑工位' : '新增工位'" width="500px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="工位名称">
          <el-input v-model="form.name" placeholder="如: 1#工位" />
        </el-form-item>
        <el-form-item label="位置">
          <el-input v-model="form.location" placeholder="如: A区-01" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getStations, createStation, updateStation, deleteStation } from '@/api'

const tableData = ref([])
const showAddDialog = ref(false)
const isEdit = ref(false)
const form = reactive({
  id: null,
  name: '',
  location: ''
})

const loadData = async () => {
  try {
    const res = await getStations()
    tableData.value = res.data
  } catch (e) {
    ElMessage.error('加载工位数据失败')
  }
}

const editItem = (row) => {
  isEdit.value = true
  form.id = row.id
  form.name = row.name
  form.location = row.location
  showAddDialog.value = true
}

const handleSubmit = async () => {
  if (!form.name) {
    ElMessage.warning('请填写工位名称')
    return
  }
  try {
    if (isEdit.value) {
      await updateStation(form.id, { name: form.name, location: form.location })
      ElMessage.success('更新成功')
    } else {
      await createStation({ name: form.name, location: form.location })
      ElMessage.success('新增成功')
    }
    showAddDialog.value = false
    form.id = null
    form.name = ''
    form.location = ''
    loadData()
  } catch (e) {
    ElMessage.error('操作失败')
  }
}

const deleteItem = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要删除「${row.name}」吗？`, '确认删除', { type: 'warning' })
    await deleteStation(row.id)
    ElMessage.success('删除成功')
    loadData()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('删除失败')
  }
}

onMounted(() => loadData())
</script>

<style scoped>
.stations-page {
  background: #fff;
  padding: 20px;
  border-radius: 8px;
}
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
.page-header h2 {
  font-size: 20px;
  color: #2C3E50;
}
</style>

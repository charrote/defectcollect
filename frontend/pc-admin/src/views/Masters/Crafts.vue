<template>
  <div class="master-page">
    <div class="page-header">
      <h2>工艺卡片管理</h2>
      <el-button type="primary" @click="showAddDialog = true">
        <el-icon><Plus /></el-icon> 新增工艺卡片
      </el-button>
    </div>

    <el-table :data="tableData" border stripe style="width: 100%">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="code" label="工艺代码" width="150" />
      <el-table-column prop="name" label="工艺名称" />
      <el-table-column prop="station_name" label="所属工位" width="120" />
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

    <el-dialog
      v-model="showAddDialog"
      :title="isEdit ? '编辑工艺卡片' : '新增工艺卡片'"
      width="500px"
    >
      <el-form :model="form" label-width="100px">
        <el-form-item label="工艺代码">
          <el-input v-model="form.code" placeholder="如: C001" />
        </el-form-item>
        <el-form-item label="工艺名称">
          <el-input v-model="form.name" placeholder="如: 焊接工艺" />
        </el-form-item>
        <el-form-item label="所属工位">
          <el-select v-model="form.station_id" placeholder="请选择工位" style="width: 100%">
            <el-option
              v-for="item in stationOptions"
              :key="item.id"
              :label="item.name"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="描述">
          <el-input
            v-model="form.description"
            type="textarea"
            placeholder="请输入描述"
            :rows="3"
          />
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
import {
  getCrafts,
  createCraft,
  updateCraft,
  deleteCraft,
  getStations
} from '@/api'

const tableData = ref([])
const stationOptions = ref([])
const showAddDialog = ref(false)
const isEdit = ref(false)
const form = reactive({
  id: null,
  code: '',
  name: '',
  station_id: null,
  description: ''
})

const loadData = async () => {
  try {
    const [craftsRes, stationsRes] = await Promise.all([
      getCrafts(),
      getStations()
    ])
    tableData.value = craftsRes.data
    stationOptions.value = stationsRes.data
  } catch (e) {
    ElMessage.error('加载工艺卡片失败')
  }
}

const editItem = (row) => {
  isEdit.value = true
  form.id = row.id
  form.code = row.code
  form.name = row.name
  form.station_id = row.station_id
  form.description = row.description || ''
  showAddDialog.value = true
}

const handleSubmit = async () => {
  if (!form.code || !form.name || !form.station_id) {
    ElMessage.warning('请填写完整信息')
    return
  }
  try {
    if (isEdit.value) {
      await updateCraft(form.id, {
        code: form.code,
        name: form.name,
        station_id: form.station_id,
        description: form.description
      })
      ElMessage.success('更新成功')
    } else {
      await createCraft({
        code: form.code,
        name: form.name,
        station_id: form.station_id,
        description: form.description
      })
      ElMessage.success('新增成功')
    }
    showAddDialog.value = false
    form.id = null
    form.code = ''
    form.name = ''
    form.station_id = null
    form.description = ''
    loadData()
  } catch (e) {
    ElMessage.error('操作失败')
  }
}

const deleteItem = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要删除「${row.name}」吗？`, '确认删除', {
      type: 'warning'
    })
    await deleteCraft(row.id)
    ElMessage.success('删除成功')
    loadData()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.master-page {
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

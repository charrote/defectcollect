<template>
  <div class="master-page">
    <div class="page-header">
      <h2>产品型号管理</h2>
      <el-button type="primary" @click="showAddDialog = true">
        <el-icon><Plus /></el-icon> 新增型号
      </el-button>
    </div>

    <el-table :data="tableData" border stripe style="width: 100%">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="code" label="型号代码" width="150" />
      <el-table-column prop="name" label="型号名称" />
      <el-table-column prop="description" label="描述" />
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
      :title="isEdit ? '编辑型号' : '新增型号'"
      width="500px"
    >
      <el-form :model="form" label-width="100px">
        <el-form-item label="型号代码">
          <el-input v-model="form.code" placeholder="如: M100" />
        </el-form-item>
        <el-form-item label="型号名称">
          <el-input v-model="form.name" placeholder="如: 多层陶瓷电容器M100" />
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
import { getProductModels, createProductModel, updateProductModel, deleteProductModel } from '@/api'

const tableData = ref([])
const showAddDialog = ref(false)
const isEdit = ref(false)
const form = reactive({
  id: null,
  code: '',
  name: '',
  description: ''
})

const loadData = async () => {
  try {
    const res = await getProductModels()
    tableData.value = res.data
  } catch (e) {
    ElMessage.error('加载产品型号失败')
  }
}

const editItem = (row) => {
  isEdit.value = true
  form.id = row.id
  form.code = row.code
  form.name = row.name
  form.description = row.description
  showAddDialog.value = true
}

const handleSubmit = async () => {
  if (!form.code || !form.name) {
    ElMessage.warning('请填写型号代码和名称')
    return
  }
  try {
    if (isEdit.value) {
      await updateProductModel(form.id, {
        code: form.code,
        name: form.name,
        description: form.description
      })
      ElMessage.success('更新成功')
    } else {
      await createProductModel({
        code: form.code,
        name: form.name,
        description: form.description
      })
      ElMessage.success('新增成功')
    }
    showAddDialog.value = false
    form.id = null
    form.code = ''
    form.name = ''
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
    await deleteProductModel(row.id)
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

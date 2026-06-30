<template>
  <div class="master-page">
    <div class="page-header">
      <h2>操作员管理</h2>
      <el-button type="primary" @click="showAddDialog = true">
        <el-icon><Plus /></el-icon> 新增操作员
      </el-button>
    </div>

    <el-table :data="tableData" border stripe style="width: 100%">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="username" label="用户名" width="150" />
      <el-table-column prop="name" label="姓名" width="120" />
      <el-table-column prop="station_name" label="所属工位" width="120" />
      <el-table-column prop="role" label="角色" width="100">
        <template #default="scope">
          <el-tag :type="scope.row.role === 'admin' ? 'danger' : 'primary'" size="small">
            {{ scope.row.role === 'admin' ? '管理员' : '操作员' }}
          </el-tag>
        </template>
      </el-table-column>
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
      :title="isEdit ? '编辑操作员' : '新增操作员'"
      width="500px"
    >
      <el-form :model="form" label-width="100px">
        <el-form-item label="用户名">
          <el-input v-model="form.username" placeholder="如: operator1" />
        </el-form-item>
        <el-form-item label="姓名">
          <el-input v-model="form.name" placeholder="如: 张三" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="form.role" placeholder="请选择角色" style="width: 100%">
            <el-option label="操作员" value="operator" />
            <el-option label="管理员" value="admin" />
          </el-select>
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
        <el-form-item label="密码">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="留空则不修改密码"
            show-password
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
  getUsers,
  createUser,
  updateUser,
  deleteUser,
  getStations
} from '@/api'

const tableData = ref([])
const stationOptions = ref([])
const showAddDialog = ref(false)
const isEdit = ref(false)
const form = reactive({
  id: null,
  username: '',
  name: '',
  role: 'operator',
  station_id: null,
  password: ''
})

const loadData = async () => {
  try {
    const [usersRes, stationsRes] = await Promise.all([
      getUsers(),
      getStations()
    ])
    tableData.value = usersRes.data
    stationOptions.value = stationsRes.data
  } catch (e) {
    ElMessage.error('加载操作员数据失败')
  }
}

const editItem = (row) => {
  isEdit.value = true
  form.id = row.id
  form.username = row.username
  form.name = row.name
  form.role = row.role
  form.station_id = row.station_id
  form.password = ''
  showAddDialog.value = true
}

const handleSubmit = async () => {
  if (!form.username || !form.name) {
    ElMessage.warning('请填写用户名和姓名')
    return
  }
  try {
    if (isEdit.value) {
      await updateUser(form.id, {
        username: form.username,
        name: form.name,
        role: form.role,
        station_id: form.station_id,
        password: form.password || undefined
      })
      ElMessage.success('更新成功')
    } else {
      if (!form.password) {
        ElMessage.warning('新增用户时必须设置密码')
        return
      }
      await createUser({
        username: form.username,
        name: form.name,
        role: form.role,
        station_id: form.station_id,
        password: form.password
      })
      ElMessage.success('新增成功')
    }
    showAddDialog.value = false
    form.id = null
    form.username = ''
    form.name = ''
    form.role = 'operator'
    form.station_id = null
    form.password = ''
    loadData()
  } catch (e) {
    ElMessage.error('操作失败')
  }
}

const deleteItem = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要删除操作员「${row.name}」吗？`, '确认删除', {
      type: 'warning'
    })
    await deleteUser(row.id)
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

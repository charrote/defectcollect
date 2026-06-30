<template>
  <div class="records-page">
    <div class="page-header">
      <h2>检验记录</h2>
      <el-button type="success" @click="exportExcel">
        <el-icon><Download /></el-icon> 导出 Excel
      </el-button>
    </div>

    <el-table :data="tableData" border stripe style="width: 100%">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="station_name" label="工位" width="120" />
      <el-table-column prop="operator_name" label="操作员" width="120" />
      <el-table-column prop="shift_code" label="班次" width="100" />
      <el-table-column prop="defect_code" label="不良代码" width="120" />
      <el-table-column prop="defect_name" label="不良名称" width="120" />
      <el-table-column prop="created_at" label="时间" width="180" />
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getRecords } from '@/api'

const tableData = ref([])

const loadData = async () => {
  try {
    const res = await getRecords({ limit: 100, offset: 0 })
    tableData.value = res.data
  } catch (e) {
    ElMessage.error('加载记录失败')
  }
}

const exportExcel = () => {
  ElMessage.info('Excel 导出功能将在 Phase 2 实现')
}

onMounted(() => loadData())
</script>

<style scoped>
.records-page {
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

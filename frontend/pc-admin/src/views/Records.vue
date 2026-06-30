<template>
  <div class="records-page">
    <!-- 筛选表单 -->
    <el-card class="filter-card">
      <template #header>
        <span>多维度筛选</span>
        <el-button type="primary" size="small" @click="applyFilters" style="margin-left:10px">
          查询
        </el-button>
        <el-button size="small" @click="resetFilters" style="margin-left:5px">
          重置
        </el-button>
      </template>
      <el-form :inline="true" :model="filters" class="filter-form">
        <el-form-item label="日期区间">
          <el-date-picker
            v-model="filters.start_date"
            type="date"
            placeholder="开始日期"
            value-format="YYYY-MM-DD"
          />
          <span style="margin:0 8px">至</span>
          <el-date-picker
            v-model="filters.end_date"
            type="date"
            placeholder="结束日期"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item label="工位">
          <el-select v-model="filters.station_id" placeholder="全部" clearable>
            <el-option
              v-for="s in stations"
              :key="s.id"
              :label="s.name"
              :value="s.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="班次">
          <el-select v-model="filters.shift_code" placeholder="全部" clearable>
            <el-option label="白班" value="白" />
            <el-option label="夜班" value="夜" />
          </el-select>
        </el-form-item>
        <el-form-item label="不良类型">
          <el-select v-model="filters.defect_type_id" placeholder="全部" clearable>
            <el-option
              v-for="d in defectTypes"
              :key="d.id"
              :label="d.name"
              :value="d.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="批次号">
          <el-input v-model="filters.material_code" placeholder="输入批次号" clearable />
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 统计摘要 -->
    <el-row :gutter="10" class="summary-row">
      <el-col :span="4">
        <el-card shadow="hover" class="summary-card">
          <div class="summary-item">
            <div class="summary-label">总检数</div>
            <div class="summary-value">{{ summary.total }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card shadow="hover" class="summary-card">
          <div class="summary-item">
            <div class="summary-label">良品数</div>
            <div class="summary-value" style="color:#2ECC71">{{ summary.ok }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card shadow="hover" class="summary-card">
          <div class="summary-item">
            <div class="summary-label">不良数</div>
            <div class="summary-value" style="color:#E74C3C">{{ summary.ng }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card shadow="hover" class="summary-card">
          <div class="summary-item">
            <div class="summary-label">良率</div>
            <div class="summary-value">{{ summary.yield_rate }}%</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8" style="text-align:right">
        <el-button type="success" @click="exportExcel" size="default">
          <el-icon><Download /></el-icon> 导出 Excel
        </el-button>
      </el-col>
    </el-row>

    <!-- 数据表格 -->
    <el-table :data="tableData" border stripe style="width: 100%; margin-top: 15px" v-loading="loading">
      <el-table-column type="index" label="序号" width="60" />
      <el-table-column prop="id" label="记录ID" width="80" />
      <el-table-column prop="material_code" label="批次/料号" width="120" />
      <el-table-column prop="station_id" label="工位" width="100">
        <template #default="{ row }">
          {{ getStationName(row.station_id) }}
        </template>
      </el-table-column>
      <el-table-column prop="user_id" label="操作员" width="100">
        <template #default="{ row }">
          {{ row.user_id }}
        </template>
      </el-table-column>
      <el-table-column prop="shift_code" label="班次" width="80" />
      <el-table-column prop="defect_type_id" label="不良类型" width="100">
        <template #default="{ row }">
          <span v-if="row.defect_type_id">{{ getDefectName(row.defect_type_id) }}</span>
          <span v-else style="color:#2ECC71">良品</span>
        </template>
      </el-table-column>
      <el-table-column prop="defect_qty" label="数量" width="80" />
      <el-table-column prop="created_at" label="时间" width="180" />
      <el-table-column label="操作" width="100" fixed="right">
        <template #default="{ row }">
          <el-button type="danger" size="small" @click="deleteRecord(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <el-pagination
      v-model:current-page="pagination.current"
      v-model:page-size="pagination.size"
      :total="pagination.total"
      :page-sizes="[20, 50, 100]"
      layout="total, sizes, prev, pager, next"
      style="margin-top:15px; justify-content: center"
      @size-change="loadData"
      @current-change="loadData"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Download } from '@element-plus/icons-vue'
import { getRecords, getStations, getDefectTypes, getSummaryStats, exportRecords } from '@/api'

const tableData = ref([])
const stations = ref([])
const defectTypes = ref([])
const loading = ref(false)

// 筛选条件
const filters = ref({
  station_id: null,
  shift_code: null,
  defect_type_id: null,
  material_code: null,
  start_date: null,
  end_date: null,
})

// 统计摘要
const summary = ref({ total: 0, ok: 0, ng: 0, yield_rate: 0 })

// 分页
const pagination = ref({
  current: 1,
  size: 50,
  total: 0,
})

// 加载数据
const loadData = async () => {
  loading.value = true
  try {
    const params = {
      ...filters.value,
      offset: (pagination.value.current - 1) * pagination.value.size,
      limit: pagination.value.size,
    }
    const res = await getRecords(params)
    tableData.value = res.data
    pagination.value.total = res.data.length > 0 ? (pagination.value.current - 1) * pagination.value.size + res.data.length : 0
    // 注意：实际后端需要返回总记录数，这里简化处理
    // 如果返回的数据等于 limit，说明还有更多数据
    if (res.data.length >= pagination.value.size) {
      pagination.value.total = (pagination.value.current) * pagination.value.size + 1
    }
  } catch (e) {
    ElMessage.error('加载记录失败')
  }
  loading.value = false
}

// 加载统计数据
const loadSummary = async () => {
  try {
    const params = { ...filters.value }
    const res = await getSummaryStats(params)
    summary.value = res.data
  } catch (e) {
    // 忽略错误，保持默认值
  }
}

// 加载基础数据
const loadBaseData = async () => {
  try {
    const [stationsRes, defectTypesRes] = await Promise.all([
      getStations(),
      getDefectTypes(),
    ])
    stations.value = stationsRes.data
    defectTypes.value = defectTypesRes.data
  } catch (e) {
    ElMessage.error('加载基础数据失败')
  }
}

// 应用筛选
const applyFilters = () => {
  pagination.value.current = 1
  loadData()
  loadSummary()
}

// 重置筛选
const resetFilters = () => {
  filters.value = {
    station_id: null,
    shift_code: null,
    defect_type_id: null,
    material_code: null,
    start_date: null,
    end_date: null,
  }
  applyFilters()
}

// 获取工位名称
const getStationName = (stationId) => {
  const s = stations.value.find(s => s.id === stationId)
  return s ? s.name : '-'
}

// 获取不良类型名称
const getDefectName = (defectTypeId) => {
  const d = defectTypes.value.find(d => d.id === defectTypeId)
  return d ? d.name : '-'
}

// 导出 Excel
const exportExcel = async () => {
  try {
    const params = { ...filters.value }
    const res = await exportRecords(params)
    // 创建下载链接
    const blob = new Blob([res.data], {
      type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `检验记录_${new Date().toISOString().slice(0,10)}.xlsx`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (e) {
    ElMessage.error('导出失败')
  }
}

// 删除记录
const deleteRecord = async (id) => {
  try {
    await ElMessageBox.confirm('确定删除这条记录吗？', '确认删除', {
      type: 'warning',
    })
    // 暂时不实现删除，后续添加
    ElMessage.info('删除功能待实现')
  } catch {
    // 用户取消
  }
}

onMounted(async () => {
  await loadBaseData()
  await loadData()
  await loadSummary()
})
</script>

<style scoped>
.records-page {
  background: #fff;
  padding: 20px;
  border-radius: 8px;
}
.filter-card {
  margin-bottom: 15px;
}
.filter-form {
  flex-wrap: wrap;
}
.summary-row {
  margin-bottom: 10px;
}
.summary-card {
  text-align: center;
}
.summary-item {
  padding: 10px 0;
}
.summary-label {
  color: #95A5A6;
  font-size: 14px;
  margin-bottom: 5px;
}
.summary-value {
  font-size: 24px;
  font-weight: 700;
  color: #2C3E50;
}
</style>

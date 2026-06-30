<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background:#409EFF">
              <el-icon :size="32"><Box /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-label">总检验数</div>
              <div class="stat-value">{{ stats.total }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background:#2ECC71">
              <el-icon :size="32"><CircleCheck /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-label">良品数</div>
              <div class="stat-value">{{ stats.ok }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background:#E74C3C">
              <el-icon :size="32"><CircleClose /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-label">不良数</div>
              <div class="stat-value">{{ stats.ng }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background:#E67E22">
              <el-icon :size="32"><TrendCharts /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-label">良率</div>
              <div class="stat-value">{{ stats.yield_rate }}%</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top:20px">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>快捷导航</template>
          <el-row :gutter="10">
            <el-col :span="8" v-for="item in navItems" :key="item.name">
              <el-button type="primary" text style="width:100%" @click="router.push(item.path)">
                {{ item.icon }} {{ item.name }}
              </el-button>
            </el-col>
          </el-row>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>系统信息</template>
          <div class="system-info">
            <p>系统版本: v1.0.0</p>
            <p>运行状态: <el-tag type="success">运行中</el-tag></p>
            <p>后端地址: http://localhost:8101</p>
            <p>管理端地址: http://localhost:8300</p>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getStats } from '@/api'

const router = useRouter()
const stats = ref({ total: 0, ok: 0, ng: 0, yield_rate: 0 })

const navItems = [
  { name: '不良类型管理', path: '/defect-types', icon: '⚠️' },
  { name: '工位管理', path: '/stations', icon: '🏭' },
  { name: '检验记录', path: '/records', icon: '📋' }
]

onMounted(async () => {
  try {
    // 获取最新统计（使用一个默认sessionID，实际可能从后端获取）
    const res = await getStats('default')
    stats.value = res.data
  } catch (e) {
    // 没有session数据时显示默认值
    stats.value = { total: 0, ok: 0, ng: 0, yield_rate: 0 }
  }
})
</script>

<style scoped>
.stat-card {
  margin-bottom: 10px;
}
.stat-content {
  display: flex;
  align-items: center;
  gap: 15px;
}
.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}
.stat-info {
  flex: 1;
}
.stat-label {
  color: #95A5A6;
  font-size: 14px;
  margin-bottom: 5px;
}
.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #2C3E50;
}
.system-info p {
  margin: 8px 0;
  color: #2C3E50;
}
</style>

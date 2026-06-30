<template>
  <div class="min-h-screen flex flex-col" style="background-color: var(--bg-main);">
    <!-- 顶部标题 -->
    <div class="pt-10 px-6 pb-6 text-center">
      <h1 class="page-title">检测采集数字化系统</h1>
      <p class="page-subtitle">{{ currentDate }}</p>
    </div>

    <!-- 中间表单区 -->
    <div class="flex-1 px-6">
      <div class="bg-white rounded-2xl card-shadow p-6 space-y-6">
        <!-- 工位选择 -->
        <div>
          <label class="form-label">工位选择</label>
          <select v-model="stationId" class="station-select">
            <option value="" disabled>请选择工位</option>
            <option v-for="s in stations" :key="s.id" :value="s.id">
              {{ s.name }}
            </option>
          </select>
        </div>

        <!-- 班次选择 - 双按钮 -->
        <div>
          <label class="form-label">班次</label>
          <div class="flex gap-3">
            <button
              v-for="s in shiftList"
              :key="s.code"
              @click="shiftCode = s.code"
              :class="['shift-btn', shiftCode === s.code ? 'active' : '']"
            >
              {{ s.label }}
            </button>
          </div>
        </div>

        <!-- 操作员 -->
        <div>
          <label class="form-label">操作员</label>
          <input
            v-model="operatorName"
            type="text"
            class="operator-input"
            placeholder="请输入操作员姓名或扫码"
          />
        </div>
      </div>
    </div>

    <!-- 底部开始作业按钮 -->
    <div class="p-6">
      <button
        @click="startJob"
        :disabled="!canStart"
        class="start-btn"
      >
        {{ loading ? '启动中...' : '开始作业' }}
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showToast, showLoadingToast, closeToast } from 'vant'

const router = useRouter()
const API_BASE = 'http://localhost:8101/api/v1'

// 日期
const currentDate = ref('')

// 工位列表 - 后端无数据时使用预设
const stations = ref([
  { id: 1, name: '工位 1' },
  { id: 2, name: '工位 2' },
  { id: 3, name: '工位 3' },
  { id: 4, name: '工位 4' },
  { id: 5, name: '工位 5' }
])
const stationId = ref('')

// 班次
const shiftList = [
  { code: 'Day', label: '白班' },
  { code: 'Night', label: '夜班' }
]
const shiftCode = ref('Day')

// 操作员
const operatorName = ref('')

// 状态
const loading = ref(false)

const canStart = computed(() => {
  return stationId.value && shiftCode.value && operatorName.value.trim()
})

// 获取当前日期
const updateDate = () => {
  const now = new Date()
  const options = { year: 'numeric', month: 'long', day: 'numeric', weekday: 'long' }
  currentDate.value = now.toLocaleDateString('zh-CN', options)
}

// 加载工位列表（尝试从后端加载，失败使用预设）
const fetchStations = async () => {
  try {
    const res = await fetch(`${API_BASE}/stations`)
    if (res.ok) {
      const data = await res.json()
      if (Array.isArray(data) && data.length > 0) {
        stations.value = data
      }
      // 如果为空，保留预设数据
    }
  } catch (err) {
    console.error('加载工位失败，使用预设数据:', err)
  }
}

const startJob = async () => {
  if (!operatorName.value.trim()) {
    showToast('请输入操作员姓名')
    return
  }

  loading.value = true
  showLoadingToast({
    message: '启动中...',
    forbidClick: true,
    duration: 0
  })

  try {
    const res = await fetch(`${API_BASE}/sessions`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        operator_name: operatorName.value.trim(),
        shift_code: shiftCode.value,
        station_id: stationId.value ? parseInt(stationId.value) : null
      })
    })

    if (res.ok) {
      closeToast()
      showToast('作业启动成功')
      const result = await res.json()
      localStorage.setItem('currentSession', JSON.stringify({
        sessionId: result.id,
        operatorId: result.operator_id || 1,
        operatorName: operatorName.value.trim(),
        shiftCode: shiftCode.value,
        stationId: stationId.value ? parseInt(stationId.value) : null
      }))
      setTimeout(() => {
        router.push('/records')
      }, 500)
    } else {
      closeToast()
      const data = await res.json().catch(() => ({}))
      showToast(data.detail || '启动失败')
    }
  } catch (err) {
    closeToast()
    showToast('网络错误: ' + err.message)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  updateDate()
  setInterval(updateDate, 60000)
  fetchStations()
})
</script>

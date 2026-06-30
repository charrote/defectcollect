<template>
  <div class="records-page">
    <!-- 顶部状态栏 -->
    <div class="status-bar">
      <div class="left">
        <span class="operator">{{ sessionData.operatorName }}</span>
        <span class="separator">|</span>
        <span class="shift" :class="'shift-' + sessionData.shiftCode">
          {{ sessionData.shiftLabel }}
        </span>
        <span class="separator">|</span>
        <span class="station">{{ stationName }}</span>
      </div>
      <button @click="logout" class="btn-logout">返回</button>
    </div>

    <!-- 生产统计栏 - 总检数 | 良品数 | 不良数 | 实时良率 -->
    <div class="stats-bar">
      <div class="stat-item">
        <div class="stat-number">{{ stats.total }}</div>
        <div class="stat-label">总检数</div>
      </div>
      <div class="stat-item">
        <div class="stat-number" style="color: var(--primary-success)">{{ stats.ok }}</div>
        <div class="stat-label">良品数</div>
      </div>
      <div class="stat-item">
        <div class="stat-number" :class="{ 'yield-warn': stats.yieldRate < 95 }" style="color: var(--primary-danger)">
          {{ stats.ng }}
        </div>
        <div class="stat-label">不良数</div>
      </div>
      <div class="stat-item">
        <div class="stat-number" :class="{ 'yield-warn': stats.yieldRate < 95 }">
          {{ stats.yieldRate }}%
        </div>
        <div class="stat-label">实时良率</div>
      </div>
    </div>

    <!-- 底部工具栏 - 批次号输入 + 拍照 + 暂停 + 重置 -->
    <div class="toolbelt">
      <input
        v-model="batchNo"
        type="text"
        placeholder="批次号 / 料号"
        class="batch-input"
      />
      <button @click="capturePhoto" class="camera-btn">📷</button>
      <button @click="togglePause" :class="['btn-base', 'btn-warning', 'btn-tool']">
        {{ isPaused ? '继续' : '暂停' }}
      </button>
      <button @click="resetForm" class="btn-base btn-gray btn-tool">重置</button>
    </div>

    <!-- 照片预览区 -->
    <div class="action-card" v-if="photoUrl">
      <div class="photo-preview">
        <img :src="photoUrl" alt="缺陷照片" />
        <button @click="removePhoto" class="photo-remove">✕</button>
      </div>
    </div>

    <!-- 中央控制区 - OK 按钮 65% 宽，NG 按钮 35% 宽 -->
    <div class="action-buttons">
      <button @click="submitRecord('OK')" class="btn-base btn-ok btn-action" style="flex: 65;">
        <span class="btn-icon">✓</span>
        <span>OK</span>
      </button>
      <button @click="openDefectModal" class="btn-base btn-ng btn-action" style="flex: 35;">
        <span class="btn-icon">✕</span>
        <span>NG</span>
      </button>
    </div>

    <!-- 不良录入弹窗 -->
    <div class="modal-overlay" v-if="showDefectModal" @click.self="closeDefectModal">
      <div class="modal-content">
        <div class="modal-title">请选择不良类型</div>
        <div class="defect-grid">
          <button
            v-for="dt in defectTypes"
            :key="dt.id"
            @click="selectDefect(dt)"
            class="defect-type-btn"
          >
            {{ dt.name }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showToast, showLoadingToast, closeToast } from 'vant'

const router = useRouter()
const API_BASE = 'http://localhost:8101/api/v1'

// Session 数据
const sessionData = ref({
  sessionId: null,
  operatorName: '',
  stationId: null,
  stationName: '',
  shiftCode: 'Day',
  shiftLabel: '白班'
})

// 统计数据
const stats = ref({
  total: 0,
  ok: 0,
  ng: 0,
  yieldRate: 100
})

// 表单数据
const batchNo = ref('')
const photoUrl = ref('')
const defectTypes = ref([])
const isPaused = ref(false)
const showDefectModal = ref(false)

// 班次标签
const shiftMap = {
  'Day': '白班',
  'Night': '夜班'
}

const stationName = computed(() => {
  return sessionData.value.stationName || `工位 ${sessionData.value.stationId}`
})

// 加载 Session
const loadSession = () => {
  try {
    const saved = localStorage.getItem('currentSession')
    if (saved) {
      const data = JSON.parse(saved)
      sessionData.value = {
        ...data,
        shiftLabel: shiftMap[data.shiftCode] || data.shiftCode
      }
    } else {
      router.push('/')
    }
  } catch (err) {
    console.error('加载 Session 失败:', err)
    router.push('/')
  }
}

// 加载不良类型
const fetchDefectTypes = async () => {
  try {
    const res = await fetch(`${API_BASE}/defect-types`)
    if (res.ok) {
      defectTypes.value = await res.json()
    }
  } catch (err) {
    console.error('加载不良类型失败:', err)
  }
}

// 加载实时统计数据
const fetchStats = async () => {
  try {
    const res = await fetch(`${API_BASE}/records/stats/${sessionData.value.sessionId}`)
    if (res.ok) {
      const data = await res.json()
      stats.value = {
        total: data.total || 0,
        ok: data.ok || 0,
        ng: data.ng || 0,
        yieldRate: data.yield_rate != null ? data.yield_rate.toFixed(1) : 100
      }
    }
  } catch (err) {
    console.error('加载统计数据失败:', err)
  }
}

// 提交记录
const submitRecord = async (result) => {
  if (result === 'OK') {
    await submitOK()
  } else {
    // NG 打开弹窗
    openDefectModal()
  }
}

const submitOK = async () => {
  if (isPaused.value) {
    showToast('当前已暂停，无法提交')
    return
  }

  showLoadingToast({
    message: '记录 OK...',
    forbidClick: true,
    duration: 0
  })

  try {
    const payload = {
      user_id: parseInt(sessionData.value.operatorId || 1),
      station_id: sessionData.value.stationId ? parseInt(sessionData.value.stationId) : null,
      shift_code: sessionData.value.shiftCode,
      batch_no: batchNo.value || null,
      defect_type_id: null,
      defect_qty: 1,
      photo_url: photoUrl.value || null
    }
    
    const res = await fetch(`${API_BASE}/records/ok`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })
    
    if (res.ok) {
      closeToast()
      showToast('OK 已记录')
      resetForm()
      await fetchStats()
    } else {
      closeToast()
      showToast('OK 记录失败')
    }
  } catch (err) {
    closeToast()
    showToast('网络错误: ' + err.message)
  }
}

// 提交 NG 记录（含不良类型）
const submitNG = async (defectTypeId) => {
  if (isPaused.value) {
    showToast('当前已暂停，无法提交')
    return
  }

  if (!batchNo.value.trim()) {
    showToast('请输入批次号')
    return
  }

  showLoadingToast({
    message: '提交 NG...',
    forbidClick: true,
    duration: 0
  })

  try {
    const payload = {
      user_id: parseInt(sessionData.value.operatorId || 1),
      station_id: sessionData.value.stationId ? parseInt(sessionData.value.stationId) : null,
      shift_code: sessionData.value.shiftCode,
      batch_no: batchNo.value || null,
      defect_type_id: defectTypeId,
      defect_qty: 1,
      photo_url: photoUrl.value || null
    }
    
    const res = await fetch(`${API_BASE}/records`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })
    
    if (res.ok) {
      closeToast()
      showToast('NG 已记录')
      resetForm()
      await fetchStats()
    } else {
      closeToast()
      showToast('NG 记录失败')
    }
  } catch (err) {
    closeToast()
    showToast('网络错误: ' + err.message)
  }
}

// 拍照
const capturePhoto = async () => {
  // TODO: 集成摄像头
  showToast('拍照功能开发中')
}

const removePhoto = () => {
  photoUrl.value = ''
}

// 暂停/继续
const togglePause = () => {
  isPaused.value = !isPaused.value
  showToast(isPaused.value ? '已暂停' : '已恢复')
}

// 重置表单
const resetForm = () => {
  batchNo.value = ''
  photoUrl.value = ''
}

// 不良弹窗
const openDefectModal = () => {
  showDefectModal.value = true
}

const closeDefectModal = () => {
  showDefectModal.value = false
}

const selectDefect = (defectType) => {
  closeDefectModal()
  submitNG(defectType.id)
}

// 退出
const logout = () => {
  localStorage.removeItem('currentSession')
  router.push('/')
}

onMounted(() => {
  loadSession()
  fetchDefectTypes()
  fetchStats()
  // 定时刷新统计
  setInterval(fetchStats, 10000)
})
</script>

<style scoped>
.records-page {
  min-height: 100vh;
  background: var(--bg-main);
  padding-bottom: 80px;
}

.status-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: #fff;
  border-bottom: 2px solid #e8e8e8;
}

.status-bar .left {
  display: flex;
  gap: 8px;
  align-items: center;
  flex: 1;
}

.operator {
  font-weight: 700;
  color: var(--text-main);
  font-size: 15px;
}

.separator {
  color: #d0d0d0;
  font-size: 14px;
}

.shift {
  padding: 3px 10px;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 600;
}

.shift-shift-Day {
  background: #e6f7ff;
  color: #1890ff;
}

.shift-shift-Night {
  background: #f0f0f0;
  color: #666;
}

.station {
  color: #666;
  font-size: 13px;
}

.btn-logout {
  padding: 8px 16px;
  background: #f5f5f5;
  border: 1px solid #d9d9d9;
  border-radius: 8px;
  color: #666;
  font-size: 14px;
  cursor: pointer;
}

.btn-logout:active {
  background: #e8e8e8;
}

/* 统计栏 */
.stats-bar {
  display: flex;
  justify-content: space-around;
  padding: 16px;
  background: #fff;
  border-bottom: 2px solid #e8e8e8;
}

.stat-item {
  text-align: center;
}

.stat-number {
  font-size: 28px;
  font-weight: 800;
  line-height: 1;
}

.stat-label {
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 4px;
}

/* 工具栏 */
.toolbelt {
  display: flex;
  gap: 8px;
  padding: 10px 16px;
  background: #fff;
  border-top: 2px solid #e8e8e8;
  align-items: center;
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  z-index: 10;
}

.batch-input {
  flex: 1;
  height: 52px;
  border-radius: 12px;
  border: 2px solid #e0e0e0;
  padding: 0 14px;
  font-size: 15px;
  background: #f8f9fa;
}

.batch-input:focus {
  outline: none;
  border-color: var(--primary-success);
}

.camera-btn {
  width: 52px;
  height: 52px;
  border-radius: 12px;
  background: var(--primary-success);
  color: #fff;
  border: none;
  font-size: 24px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 12px rgba(46,204,113,0.3);
}

.camera-btn:active {
  transform: scale(0.95);
}

.btn-tool {
  width: 52px;
  height: 52px;
  border-radius: 12px;
  font-size: 14px;
  padding: 0;
}

/* 照片预览 */
.action-card {
  background: #fff;
  border-radius: 16px;
  padding: 16px;
  box-shadow: var(--card-shadow);
  margin: 12px 16px;
}

.photo-preview {
  position: relative;
  border-radius: 12px;
  overflow: hidden;
}

.photo-preview img {
  width: 100%;
  display: block;
}

.photo-remove {
  position: absolute;
  top: 8px;
  right: 8px;
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: rgba(0,0,0,0.6);
  color: #fff;
  border: none;
  font-size: 16px;
  cursor: pointer;
}

/* 中央控制区 - OK 65% 宽，NG 35% 宽 */
.action-buttons {
  display: flex;
  gap: 12px;
  margin: 20px 16px;
}

.btn-action {
  padding: 24px 16px;
  font-size: 22px;
  border-radius: 16px;
  box-shadow: 0 6px 16px rgba(0,0,0,0.12);
}

.btn-icon {
  font-size: 28px;
  margin-right: 8px;
}

/* 模态弹窗 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: #fff;
  border-radius: 20px;
  padding: 24px;
  width: 90%;
  max-width: 400px;
  max-height: 80vh;
  overflow-y: auto;
}

.modal-title {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-main);
  margin-bottom: 16px;
  text-align: center;
}

.defect-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}

.defect-type-btn {
  padding: 14px 8px;
  border-radius: 12px;
  background: #fff;
  border: 2px solid #e0e0e0;
  font-size: 14px;
  font-weight: 600;
  color: var(--text-main);
  transition: all 0.15s;
  cursor: pointer;
  text-align: center;
}

.defect-type-btn:active {
  transform: scale(0.93);
  background: #fff5f5;
  border-color: var(--primary-danger);
  color: var(--primary-danger);
}

/* 良率预警闪烁 */
.yield-warn {
  color: var(--primary-danger);
  animation: blink 1s ease-in-out infinite;
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.6; }
}

/* 响应式 */
@media (min-width: 768px) {
  .records-page {
    max-width: 600px;
    margin: 0 auto;
  }
}
</style>

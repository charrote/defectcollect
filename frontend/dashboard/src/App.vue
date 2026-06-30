<template>
  <div class="dashboard-container">
    <!-- 顶部标题栏 -->
    <header class="header">
      <h1 class="title">检测采集数字化系统 - 实时监控大屏</h1>
      <div class="datetime">{{ currentTime }}</div>
    </header>

    <!-- 核心 KPI 区域 -->
    <section class="kpi-section">
      <div class="kpi-card" :class="{ 'yield-warn': yieldRate < 95 }">
        <div class="kpi-value">{{ total }}</div>
        <div class="kpi-label">总检数</div>
      </div>
      <div class="kpi-card kpi-ok">
        <div class="kpi-value">{{ ok }}</div>
        <div class="kpi-label">良品数</div>
      </div>
      <div class="kpi-card kpi-ng">
        <div class="kpi-value">{{ ng }}</div>
        <div class="kpi-label">不良数</div>
      </div>
      <div class="kpi-card kpi-yield">
        <div class="kpi-value">{{ yieldRate }}%</div>
        <div class="kpi-label">实时良率</div>
      </div>
    </section>

    <!-- 图表区域 -->
    <section class="chart-section">
      <div class="chart-card">
        <h3 class="chart-title">良率趋势</h3>
        <div ref="yieldChart" class="chart-box" style="height: 300px;"></div>
      </div>
      <div class="chart-card">
        <h3 class="chart-title">不良类型分布</h3>
        <div ref="paretoChart" class="chart-box" style="height: 300px;"></div>
      </div>
    </section>

    <!-- 底部滚动文字流 -->
    <section class="scroll-section">
      <div class="scroll-title">实时流水</div>
      <div class="scroll-content" ref="scrollBox">
        <div class="scroll-item" v-for="(item, index) in scrollList" :key="index">
          <span class="time">{{ item.time }}</span>
          <span class="operator">{{ item.operator }}</span>
          <span class="station">{{ item.station }}</span>
          <span class="result" :class="item.result === 'OK' ? 'ok' : 'ng'">{{ item.result }}</span>
          <span class="batch">{{ item.batch }}</span>
          <span class="defect" v-if="item.result === 'NG'">{{ item.defect }}</span>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'

const total = ref(0)
const ok = ref(0)
const ng = ref(0)
const yieldRate = ref(100)
const currentTime = ref('')

const yieldChart = ref(null)
const paretoChart = ref(null)
const scrollBox = ref(null)

const scrollList = ref([])

// 定时更新
let timer = null

// 更新时钟
const updateClock = () => {
  const now = new Date()
  currentTime.value = now.toLocaleString('zh-CN', {
    year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', minute: '2-digit', second: '2-digit'
  })
}

// 获取统计数据
const fetchStats = async () => {
  try {
    const res = await fetch('/api/v1/records/stats/1')
    const data = await res.json()
    total.value = data.total
    ok.value = data.ok
    ng.value = data.ng
    yieldRate.value = data.yield_rate
  } catch (err) {
    console.error('Failed to fetch stats:', err)
  }
}

// 初始化良率趋势图
const initYieldChart = () => {
  const chart = echarts.init(yieldChart.value)
  const option = {
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'category',
      data: [],
      axisLine: { lineStyle: { color: '#888' } },
      axisLabel: { color: '#aaa' }
    },
    yAxis: {
      type: 'value',
      min: 0, max: 100,
      axisLine: { lineStyle: { color: '#888' } },
      axisLabel: { color: '#aaa', formatter: '{value}%' },
      splitLine: { lineStyle: { color: '#333' } }
    },
    series: [{
      name: '良率',
      type: 'line',
      smooth: true,
      data: [],
      lineStyle: { color: '#2ECC71', width: 3 },
      itemStyle: { color: '#2ECC71' },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(46,204,113,0.3)' },
            { offset: 1, color: 'rgba(46,204,113,0)' }
          ]
        }
      }
    }]
  }
  chart.setOption(option)
  return chart
}

// 初始化帕累托图
const initParetoChart = () => {
  const chart = echarts.init(paretoChart.value)
  const option = {
    backgroundColor: 'transparent',
    tooltip: { trigger: 'item' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'category',
      data: [],
      axisLine: { lineStyle: { color: '#888' } },
      axisLabel: { color: '#aaa', rotate: 30 }
    },
    yAxis: {
      type: 'value',
      axisLine: { lineStyle: { color: '#888' } },
      axisLabel: { color: '#aaa' },
      splitLine: { lineStyle: { color: '#333' } }
    },
    series: [{
      name: '不良数',
      type: 'bar',
      data: [],
      itemStyle: {
        color: function(params) {
          const colors = ['#E74C3C', '#E67E22', '#F39C12', '#F1C40F', '#95A5A6']
          return colors[params.dataIndex % colors.length]
        }
      }
    }]
  }
  chart.setOption(option)
  return chart
}

// 模拟数据生成
const generateMockData = () => {
  const defectTypes = ['裂纹', '缺口', '破损', '氧化', '尺寸超差', '颜色异常', '电极缺陷', '脏污']
  const operators = ['张三', '李四', '王五']
  const stations = ['外观检 1号机', '外观检 2号机', '外观检 3号机']

  // 添加一条记录
  const now = new Date()
  const time = now.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
  const isOk = Math.random() > 0.3

  scrollList.value.unshift({
    time,
    operator: operators[Math.floor(Math.random() * operators.length)],
    station: stations[Math.floor(Math.random() * stations.length)],
    result: isOk ? 'OK' : 'NG',
    batch: 'B' + String(Math.floor(Math.random() * 1000)).padStart(3, '0'),
    defect: isOk ? '' : defectTypes[Math.floor(Math.random() * defectTypes.length)]
  })

  // 保持最多 50 条
  if (scrollList.value.length > 50) scrollList.value.pop()
}

// 更新图表数据
const updateCharts = () => {
  // 良率趋势图 - 模拟 20 个点
  const labels = Array.from({ length: 20 }, (_, i) => `${i * 3}s`)
  const data = Array.from({ length: 20 }, () => 85 + Math.random() * 12)
  const yieldChartInstance = echarts.getInstanceByDom(yieldChart.value)
  if (yieldChartInstance) {
    yieldChartInstance.setOption({
      xAxis: { data: labels },
      series: [{ data }]
    })
  }

  // 帕累托图
  const defectTypes = ['裂纹', '缺口', '破损', '氧化', '尺寸超差', '颜色异常', '电极缺陷', '脏污']
  const paretoData = defectTypes.map(() => Math.floor(Math.random() * 10))
  const paretoChartInstance = echarts.getInstanceByDom(paretoChart.value)
  if (paretoChartInstance) {
    paretoChartInstance.setOption({
      xAxis: { data: defectTypes },
      series: [{ data: paretoData }]
    })
  }
}

onMounted(() => {
  updateClock()
  setInterval(updateClock, 1000)

  fetchStats()
  setInterval(fetchStats, 10000)

  // 初始化图表
  initYieldChart()
  initParetoChart()

  // 生成初始滚动数据
  for (let i = 0; i < 10; i++) generateMockData()

  // 定时生成新记录
  setInterval(() => {
    generateMockData()
    updateCharts()
  }, 3000)
})

onUnmounted(() => {
  clearInterval(timer)
})
</script>

<style scoped>
.dashboard-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #0a0e27 0%, #1a1f3a 100%);
  color: #fff;
  padding: 20px;
  font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 0 20px;
  border-bottom: 1px solid rgba(255,255,255,0.1);
  margin-bottom: 20px;
}

.title {
  font-size: 32px;
  font-weight: 700;
  background: linear-gradient(90deg, #2ECC71, #27AE60);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin: 0;
}

.datetime {
  font-size: 18px;
  color: #aaa;
}

.kpi-section {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
}

.kpi-card {
  flex: 1;
  background: rgba(255,255,255,0.05);
  border-radius: 12px;
  padding: 20px;
  text-align: center;
  border: 1px solid rgba(255,255,255,0.1);
  transition: all 0.3s;
}

.kpi-card.yield-warn {
  animation: blink 1s infinite;
}

.kpi-card.kpi-ok {
  border-color: rgba(46,204,113,0.3);
}

.kpi-card.kpi-ng {
  border-color: rgba(231,76,60,0.3);
}

.kpi-card.kpi-yield {
  border-color: rgba(46,204,113,0.3);
}

.kpi-value {
  font-size: 48px;
  font-weight: 700;
  margin-bottom: 5px;
}

.kpi-card.kpi-ok .kpi-value {
  color: #2ECC71;
}

.kpi-card.kpi-ng .kpi-value {
  color: #E74C3C;
}

.kpi-card.kpi-yield .kpi-value {
  color: #2ECC71;
}

.kpi-label {
  font-size: 14px;
  color: #aaa;
}

.chart-section {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
}

.chart-card {
  flex: 1;
  background: rgba(255,255,255,0.05);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid rgba(255,255,255,0.1);
}

.chart-title {
  font-size: 16px;
  font-weight: 600;
  color: #ccc;
  margin: 0 0 10px;
}

.chart-box {
  width: 100%;
}

.scroll-section {
  background: rgba(255,255,255,0.05);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid rgba(255,255,255,0.1);
}

.scroll-title {
  font-size: 16px;
  font-weight: 600;
  color: #ccc;
  margin: 0 0 10px;
}

.scroll-content {
  height: 120px;
  overflow: hidden;
  position: relative;
}

.scroll-item {
  display: flex;
  gap: 15px;
  padding: 8px 0;
  border-bottom: 1px solid rgba(255,255,255,0.05);
  font-size: 14px;
}

.time { color: #888; min-width: 70px; }
.operator { color: #aaa; min-width: 60px; }
.station { color: #aaa; min-width: 100px; }
.result.ok { color: #2ECC71; font-weight: 600; }
.result.ng { color: #E74C3C; font-weight: 600; }
.batch { color: #ccc; min-width: 80px; }
.defect { color: #F39C12; }

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.6; }
}
</style>
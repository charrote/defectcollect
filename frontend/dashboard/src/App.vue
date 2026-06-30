<template>
  <div class="dashboard-container">
    <!-- 顶部标题栏 -->
    <header class="header">
      <h1 class="title">MLCC 外观检数字化系统 - 实时监控大屏</h1>
      <div class="datetime">{{ currentTime }}</div>
    </header>

    <!-- 核心 KPI 区域 -->
    <section class="kpi-section">
      <div class="kpi-card">
        <div class="kpi-value">{{ total }}</div>
        <div class="kpi-label">今日总检</div>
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
      <!-- 左侧：帕累托图 -->
      <div class="chart-card">
        <h3 class="chart-title">不良帕累托图 (Pareto)</h3>
        <div ref="paretoChart" class="chart-box"></div>
      </div>
      <!-- 右侧：实时趋势图 -->
      <div class="chart-card">
        <h3 class="chart-title">实时良率趋势</h3>
        <div ref="trendChart" class="chart-box"></div>
      </div>
    </section>

    <!-- 底部滚动文字流 -->
    <section class="scroll-section">
      <div class="scroll-title">实时流水</div>
      <div class="scroll-content" ref="scrollBox">
        <div class="scroll-item" v-for="(item, index) in scrollList" :key="index">
          <span class="time">[{{ item.time }}]</span>
          <span class="station">{{ item.station }}</span>
          <span class="operator">{{ item.operator }}</span>
          <span class="result" :class="item.result === 'OK' ? 'ok' : 'ng'">
            {{ item.result }}
            <span v-if="item.result === 'NG'">{{ item.defect }}</span>
          </span>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'

// KPI 数据
const total = ref(0)
const ok = ref(0)
const ng = ref(0)
const yieldRate = ref(100)
const currentTime = ref('')

// 图表实例
const paretoChart = ref(null)
const trendChart = ref(null)
let paretoInstance = null
let trendInstance = null

// 滚动数据
const scrollList = ref([])

// WebSocket 连接
let ws = null

// 定时更新
let statsTimer = null
let trendTimer = null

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
    const res = await fetch('/api/v1/stats/summary')
    const data = await res.json()
    total.value = data.total
    ok.value = data.ok
    ng.value = data.ng
    yieldRate.value = data.yield_rate
  } catch (err) {
    console.error('Failed to fetch stats:', err)
  }
}

// 获取帕累托图数据
const fetchParetoData = async () => {
  try {
    const res = await fetch('/api/v1/stats/by_defect_type')
    const data = await res.json()
    if (data.length === 0) return

    // 按数量降序
    const sorted = [...data].sort((a, b) => b.count - a.count)
    const codes = sorted.map(d => d.code)
    const names = sorted.map(d => d.name)
    const counts = sorted.map(d => d.count)

    // 计算累积百分比
    const totalDefects = counts.reduce((a, b) => a + b, 0)
    let cumulative = 0
    const cumulativePercent = counts.map(c => {
      cumulative += c
      return Math.round((cumulative / totalDefects) * 100)
    })

    // 绘制帕累托图
    if (paretoInstance) {
      paretoInstance.setOption({
        xAxis: { data: names },
        series: [
          { data: counts },
          {
            name: '累积百分比',
            type: 'line',
            yAxisIndex: 1,
            data: cumulativePercent,
            lineStyle: { color: '#F1C40F', width: 2 },
            itemStyle: { color: '#F1C40F' },
            symbol: 'circle',
            symbolSize: 8
          }
        ],
        yAxis: [
          { name: '不良数', axisLabel: { color: '#aaa' } },
          { name: '累积%', axisLabel: { formatter: '{value}%' } }
        ]
      })
    }

    // 绘制 80% 帕累托线
    const pareto80Line = cumulativePercent.findIndex(p => p >= 80)
    if (pareto80Line >= 0 && paretoInstance) {
      const xIndex = pareto80Line
      paretoInstance.setOption({
        visualMap: {
          show: false,
          pieces: [{
            gt: xIndex - 1,
            lt: xIndex + 1,
            color: '#E74C3C'
          }]
        },
        markLine: {
          data: [
            { xAxis: xIndex, label: { formatter: '80% 线', color: '#E74C3C' } }
          ]
        }
      })
    }
  } catch (err) {
    console.error('Failed to fetch Pareto data:', err)
  }
}

// 获取趋势图数据
const fetchTrendData = async () => {
  try {
    // 获取今天的小时粒度趋势
    const today = new Date().toISOString().slice(0, 10)
    const res = await fetch(`/api/v1/stats/trends?start_date=${today}&interval=hour`)
    const data = await res.json()
    if (data.length === 0) return

    // 按时间排序
    const sorted = [...data].sort((a, b) => a.time.localeCompare(b.time))
    const times = sorted.map(d => d.time.slice(11, 16)) // HH:mm
    const yields = sorted.map(d => d.yield_rate)

    // 绘制趋势图
    if (trendInstance) {
      trendInstance.setOption({
        xAxis: { data: times },
        series: [{ data: yields }]
      })

      // 标注 95% 阈值线
      trendInstance.setOption({
        visualMap: {
          show: false,
          pieces: [{
            gt: 95,
            lt: 100.1,
            color: '#2ECC71'
          }, {
            gt: -1,
            lt: 95,
            color: '#E74C3C'
          }]
        },
        markLine: {
          data: [{
            yAxis: 95,
            label: { formatter: '95%', color: '#F1C40F' }
          }]
        }
      })
    }
  } catch (err) {
    console.error('Failed to fetch trend data:', err)
  }
}

// 初始化帕累托图
const initParetoChart = () => {
  const chart = echarts.init(paretoChart.value, null, { renderer: 'canvas' })
  const option = {
    backgroundColor: 'transparent',
    tooltip: { trigger: 'item', backgroundColor: 'rgba(0,0,0,0.8)' },
    grid: { left: '3%', right: '4%', bottom: '3%', top: '15%', containLabel: true },
    xAxis: {
      type: 'category',
      data: [],
      axisLine: { lineStyle: { color: '#888' } },
      axisLabel: { color: '#aaa', rotate: 30 }
    },
    yAxis: [
      {
        type: 'value',
        name: '不良数',
        axisLine: { lineStyle: { color: '#888' } },
        axisLabel: { color: '#aaa' },
        splitLine: { lineStyle: { color: '#333' } }
      },
      {
        type: 'value',
        name: '累积%',
        axisLine: { lineStyle: { color: '#888' } },
        axisLabel: { color: '#aaa', formatter: '{value}%' },
        splitLine: { show: false }
      }
    ],
    series: [
      {
        name: '不良数',
        type: 'bar',
        data: [],
        itemStyle: {
          color: function(params) {
            const colors = ['#E74C3C', '#E67E22', '#F39C12', '#F1C40F', '#95A5A6',
                           '#8E44AD', '#3498DB', '#1ABC9C']
            return colors[params.dataIndex % colors.length]
          }
        }
      },
      {
        name: '累积百分比',
        type: 'line',
        yAxisIndex: 1,
        data: [],
        lineStyle: { color: '#F1C40F', width: 2 },
        itemStyle: { color: '#F1C40F' },
        symbol: 'circle',
        symbolSize: 8
      }
    ]
  }
  chart.setOption(option)
  return chart
}

// 初始化趋势图
const initTrendChart = () => {
  const chart = echarts.init(trendChart.value, null, { renderer: 'canvas' })
  const option = {
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis', backgroundColor: 'rgba(0,0,0,0.8)' },
    grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true },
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

// WebSocket 消息处理
const handleWebSocketMessage = (message) => {
  const data = JSON.parse(message)
  
  // 更新滚动列表
  const now = new Date()
  const time = now.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
  
  scrollList.value.unshift({
    time,
    station: data.station_name || data.station_code || '-',
    operator: data.operator_name || '-',
    result: data.defect_type_id ? 'NG' : 'OK',
    defect: data.defect_name || ''
  })
  
  // 保持最多 50 条
  if (scrollList.value.length > 50) scrollList.value.pop()
  
  // 更新 KPI
  total.value = data.total ?? total.value
  ok.value = data.ok ?? ok.value
  ng.value = data.ng ?? ng.value
  yieldRate.value = data.yield_rate ?? yieldRate.value
}

// 连接 WebSocket
const connectWebSocket = () => {
  const wsUrl = `ws://${window.location.host}/ws/dashboard`
  ws = new WebSocket(wsUrl)
  
  ws.onopen = () => {
    console.log('WebSocket connected')
  }
  
  ws.onmessage = (event) => {
    handleWebSocketMessage(event.data)
  }
  
  ws.onclose = () => {
    console.log('WebSocket disconnected, reconnecting in 5s...')
    setTimeout(connectWebSocket, 5000)
  }
  
  ws.onerror = (err) => {
    console.error('WebSocket error:', err)
  }
}

onMounted(() => {
  updateClock()
  setInterval(updateClock, 1000)
  
  // 初始化图表
  paretoInstance = initParetoChart()
  trendInstance = initTrendChart()
  
  // 获取真实数据
  fetchStats()
  fetchParetoData()
  fetchTrendData()
  
  // 定时刷新
  statsTimer = setInterval(fetchStats, 10000)
  trendTimer = setInterval(fetchTrendData, 15000)
  
  // 连接 WebSocket 实时推送
  connectWebSocket()
})

onUnmounted(() => {
  clearInterval(statsTimer)
  clearInterval(trendTimer)
  if (ws) ws.close()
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
  height: 350px;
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
.defect { color: #F39C12; }
</style>

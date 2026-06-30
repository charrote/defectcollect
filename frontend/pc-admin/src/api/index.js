import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 10000
})

// 请求拦截器 - 添加认证头
api.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers['Authorization'] = `Bearer ${token}`
  }
  return config
})

// 响应拦截器 - 统一错误处理
api.interceptors.response.use(
  response => response,
  error => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// 不良类型 API
export const getDefectTypes = () => api.get('/defect-types')
export const createDefectType = (data) => api.post('/defect-types', data)
export const updateDefectType = (id, data) => api.put(`/defect-types/${id}`, data)
export const deleteDefectType = (id) => api.delete(`/defect-types/${id}`)

// 工位 API
export const getStations = () => api.get('/stations')
export const createStation = (data) => api.post('/stations', data)
export const updateStation = (id, data) => api.put(`/stations/${id}`, data)
export const deleteStation = (id) => api.delete(`/stations/${id}`)

// 记录 API - 筛选与列表
export const getRecords = (params) => api.get('/records/list', { params })
export const getStats = (sessionId) => api.get(`/records/stats/${sessionId}`)
export const exportRecords = (params) => api.get('/records/export', { params, responseType: 'blob' })

// 聚合统计 API
export const getSummaryStats = (params) => api.get('/stats/summary', { params })
export const getStatsByStation = (params) => api.get('/stats/by_station', { params })
export const getStatsByShift = (params) => api.get('/stats/by_shift', { params })
export const getStatsByDefectType = (params) => api.get('/stats/by_defect_type', { params })
export const getTrends = (params) => api.get('/stats/trends', { params })

// 认证 API
export const login = (data) => api.post('/auth/login', data)
export const logout = () => api.post('/auth/logout')

// 用户管理 API
export const getUsers = () => api.get('/users')
export const createUser = (data) => api.post('/users', data)
export const updateUser = (id, data) => api.put(`/users/${id}`, data)
export const deleteUser = (id) => api.delete(`/users/${id}`)

export default api

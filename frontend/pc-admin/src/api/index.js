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

// 记录 API
export const getRecords = (params) => api.get('/records', { params })
export const getStats = (sessionId) => api.get(`/records/stats/${sessionId}`)

// 认证 API
export const login = (data) => api.post('/auth/login', data)
export const logout = () => api.post('/auth/logout')

// 产品型号 API
export const getProductModels = () => api.get('/product-models')
export const createProductModel = (data) => api.post('/product-models', data)
export const updateProductModel = (id, data) => api.put(`/product-models/${id}`, data)
export const deleteProductModel = (id) => api.delete(`/product-models/${id}`)

// 工艺卡片 API
export const getCrafts = () => api.get('/crafts')
export const createCraft = (data) => api.post('/crafts', data)
export const updateCraft = (id, data) => api.put(`/crafts/${id}`, data)
export const deleteCraft = (id) => api.delete(`/crafts/${id}`)

// 设备管理 API
export const getEquipment = () => api.get('/equipment')
export const createEquipment = (data) => api.post('/equipment', data)
export const updateEquipment = (id, data) => api.put(`/equipment/${id}`, data)
export const deleteEquipment = (id) => api.delete(`/equipment/${id}`)

// 用户管理 API
export const getUsers = () => api.get('/users')
export const createUser = (data) => api.post('/users', data)
export const updateUser = (id, data) => api.put(`/users/${id}`, data)
export const deleteUser = (id) => api.delete(`/users/${id}`)

export default api

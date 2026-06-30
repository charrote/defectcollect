import { createRouter, createWebHistory } from 'vue-router'
import Layout from '../views/Layout.vue'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { title: '登录' }
  },
  {
    path: '/',
    component: Layout,
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('../views/Home.vue'),
        meta: { title: '工作台' }
      },
      {
        path: 'defect-types',
        name: 'DefectTypes',
        component: () => import('../views/DefectTypes.vue'),
        meta: { title: '不良类型管理' }
      },
      {
        path: 'stations',
        name: 'Stations',
        component: () => import('../views/Stations.vue'),
        meta: { title: '工位管理' }
      },
      {
        path: 'records',
        name: 'Records',
        component: () => import('../views/Records.vue'),
        meta: { title: '检验记录' }
      },
      // 基础数据管理
      {
        path: 'masters/product-models',
        name: 'ProductModels',
        component: () => import('../views/Masters/ProductModels.vue'),
        meta: { title: '产品型号管理' }
      },
      {
        path: 'masters/crafts',
        name: 'Crafts',
        component: () => import('../views/Masters/Crafts.vue'),
        meta: { title: '工艺卡片管理' }
      },
      {
        path: 'masters/equipment',
        name: 'Equipment',
        component: () => import('../views/Masters/Equipment.vue'),
        meta: { title: '设备管理' }
      },
      {
        path: 'masters/users',
        name: 'Users',
        component: () => import('../views/Masters/Users.vue'),
        meta: { title: '操作员管理' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫 - 检查登录状态
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  if (to.path !== '/login' && !token) {
    next('/login')
  } else {
    next()
  }
})

export default router

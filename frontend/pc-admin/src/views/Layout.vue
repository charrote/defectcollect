<template>
  <el-container class="admin-layout">
    <el-aside width="220px" class="sidebar">
      <div class="logo">
        <el-icon :size="24"><Box /></el-icon>
        <span>检测采集</span>
      </div>
      <el-menu
        :default-active="$route.path"
        class="sidebar-menu"
        router
        background-color="#001529"
        text-color="#ffffff"
        active-text-color="#409EFF"
      >
        <el-menu-item index="/dashboard">
          <el-icon><DataAnalysis /></el-icon>
          <span>工作台</span>
        </el-menu-item>
        <el-menu-item index="/defect-types">
          <el-icon><WarningFilled /></el-icon>
          <span>不良类型管理</span>
        </el-menu-item>
        <el-menu-item index="/stations">
          <el-icon><Monitor /></el-icon>
          <span>工位管理</span>
        </el-menu-item>
        <el-menu-item index="/records">
          <el-icon><List /></el-icon>
          <span>检验记录</span>
        </el-menu-item>
        <el-sub-menu index="masters">
          <template #title>
            <el-icon><Setting /></el-icon>
            <span>基础数据</span>
          </template>
          <el-menu-item index="/masters/product-models">
            <el-icon><Monitor /></el-icon>
            <span>产品型号管理</span>
          </el-menu-item>
          <el-menu-item index="/masters/crafts">
            <el-icon><Document /></el-icon>
            <span>工艺卡片管理</span>
          </el-menu-item>
          <el-menu-item index="/masters/equipment">
            <el-icon><Tools /></el-icon>
            <span>设备管理</span>
          </el-menu-item>
          <el-menu-item index="/masters/users">
            <el-icon><User /></el-icon>
            <span>操作员管理</span>
          </el-menu-item>
        </el-sub-menu>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <div class="header-left">
          <span class="page-title">{{ currentTitle }}</span>
        </div>
        <div class="header-right">
          <el-tag type="success" size="small">系统运行正常</el-tag>
          <el-button type="primary" text @click="handleLogout" style="margin-left:10px">
            退出登录
          </el-button>
        </div>
      </el-header>
      <el-main class="main-content">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

const router = useRouter()
const currentTitle = computed(() => {
  const map = {
    '/dashboard': '工作台',
    '/defect-types': '不良类型管理',
    '/stations': '工位管理',
    '/records': '检验记录',
    '/masters/product-models': '产品型号管理',
    '/masters/crafts': '工艺卡片管理',
    '/masters/equipment': '设备管理',
    '/masters/users': '操作员管理'
  }
  return map[router.currentRoute.value.path] || '管理后台'
})

const handleLogout = () => {
  localStorage.removeItem('token')
  ElMessage.success('已退出登录')
  router.push('/login')
}
</script>

<style scoped>
.admin-layout {
  width: 100%;
  height: 100vh;
}
.sidebar {
  background-color: #001529;
  overflow-y: auto;
}
.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 18px;
  font-weight: 600;
  border-bottom: 1px solid rgba(255,255,255,0.1);
}
.sidebar-menu {
  border-right: none;
}
.header {
  background: #fff;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #e8e8e8;
  padding: 0 20px;
}
.page-title {
  font-size: 18px;
  font-weight: 500;
  color: #2C3E50;
}
.main-content {
  background-color: #f0f2f5;
  min-height: calc(100vh - 60px);
  padding: 20px;
}
</style>
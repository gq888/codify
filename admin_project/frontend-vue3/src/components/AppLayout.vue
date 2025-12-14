<template>
  <div class="app-layout">
    <!-- 顶部导航栏 -->
    <header class="header" v-if="!isLoginPage">
      <div class="header-left">
        <h1>后台管理系统</h1>
        <nav class="nav-menu">
          <el-button 
            type="primary" 
            size="small" 
            @click="$router.push('/')"
            :class="{ active: $route.path === '/' }"
          >
            控制台
          </el-button>
          <el-button 
            type="primary" 
            size="small" 
            @click="$router.push('/users')"
            :class="{ active: $route.path === '/users' }"
          >
            用户管理
          </el-button>
          <el-button 
            type="primary" 
            size="small" 
            @click="$router.push('/iframe')"
            :class="{ active: $route.path === '/iframe' }"
          >
            dify
          </el-button>
        </nav>
      </div>
      <div class="header-right">
        <span class="username">{{ authStore.username }}</span>
        <el-button type="danger" size="small" @click="handleLogout">
          退出登录
        </el-button>
      </div>
    </header>

    <!-- 主要内容区域 -->
    <main class="main-content" :class="{ 'no-header': isLoginPage }">
      <router-view />
    </main>

    <!-- 智能体对话窗口 -->
    <ChatWidget v-if="!isLoginPage" />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuthStore } from '@/store/auth'
import ChatWidget from '@/components/ChatWidget.vue'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

// 判断是否为登录页面
const isLoginPage = computed(() => {
  return route.path === '/login'
})

// 退出登录
const handleLogout = () => {
  ElMessageBox.confirm(
    '确定要退出登录吗？',
    '退出确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    }
  ).then(() => {
    authStore.logout()
    router.push('/login')
  }).catch(() => {
    // 用户取消
  })
}
</script>

<style scoped>
.app-layout {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  background: #fff;
  padding: 0 20px;
  height: 60px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  border-bottom: 1px solid #e0e0e0;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 20px;
}

.header-left h1 {
  color: #333;
  font-size: 20px;
  font-weight: 600;
  margin: 0;
}

.nav-menu {
  display: flex;
  gap: 10px;
}

.nav-menu .el-button.active {
  background-color: #409eff;
  border-color: #409eff;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 15px;
}

.username {
  color: #666;
  font-size: 14px;
}

.main-content {
  flex: 1;
  overflow-y: auto;
}

.main-content.no-header {
  padding: 0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .header {
    padding: 0 15px;
  }
}
</style>
<template>
  <div class="dashboard-container">
    <!-- 顶部导航栏 -->
    <header class="header">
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
    <main class="main-content">
      <div class="content-area">
        <h2>欢迎使用后台管理系统</h2>
        <p>您已成功登录系统。请使用右侧的智能体对话窗口与AI助手进行交流。</p>
        
        <div class="dashboard">
          <el-card class="dashboard-card">
            <template #header>
              <h3>系统状态</h3>
            </template>
            <p>智能体服务: 
              <el-tag 
                :type="agentStatus.type" 
                size="small"
                effect="dark"
              >
                {{ agentStatus.text }}
              </el-tag>
            </p>
          </el-card>
          
          <el-card class="dashboard-card">
            <template #header>
              <h3>用户信息</h3>
            </template>
            <p>当前用户: <strong>{{ authStore.username }}</strong></p>
            <p>登录时间: <strong>{{ loginTime }}</strong></p>
          </el-card>
        </div>
      </div>
    </main>

    <!-- 智能体对话窗口 -->
    <ChatWidget />
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuthStore } from '@/store/auth'
import { useChatStore } from '@/store/chat'
import ChatWidget from '@/components/ChatWidget.vue'
import api from '@/utils/api'

const router = useRouter()
const authStore = useAuthStore()
const chatStore = useChatStore()

const loginTime = ref(new Date().toLocaleString())
const agentStatus = ref({
  text: '检测中...',
  type: 'info'
})

// 检查智能体服务状态
const checkAgentHealth = async () => {
  try {
    const response = await api.get('/api/agent/health')
    const data = response.data
    
    if (response.status === 200 && data.status === 'healthy') {
      agentStatus.value = {
        text: '在线',
        type: 'success'
      }
    } else {
      agentStatus.value = {
        text: '离线',
        type: 'danger'
      }
    }
  } catch (error) {
    agentStatus.value = {
      text: '检测失败',
      type: 'warning'
    }
  }
}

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

onMounted(() => {
  checkAgentHealth()
  // 定时检查智能体状态
  const interval = setInterval(checkAgentHealth, 30000)
  
  // 组件卸载时清除定时器
  onUnmounted(() => {
    clearInterval(interval)
  })
})
</script>

<style scoped>
.dashboard-container {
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
  padding: 20px;
  overflow-y: auto;
}

.content-area {
  max-width: 1200px;
  margin: 0 auto;
}

.content-area h2 {
  color: #333;
  margin-bottom: 20px;
}

.content-area p {
  color: #666;
  margin-bottom: 30px;
}

.dashboard {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
  margin-top: 30px;
}

.dashboard-card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  transition: transform 0.2s;
}

.dashboard-card:hover {
  transform: translateY(-2px);
}

.dashboard-card h3 {
  color: #333;
  font-size: 16px;
  margin: 0;
}

.dashboard-card p {
  color: #666;
  margin: 0;
  line-height: 1.6;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .dashboard {
    grid-template-columns: 1fr;
  }
  
  .header {
    padding: 0 15px;
  }
  
  .content-area {
    padding: 15px;
  }
}
</style>
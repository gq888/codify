<template>
  <div class="dashboard-container">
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
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useAuthStore } from '@/store/auth'
import api from '@/utils/api'

const authStore = useAuthStore()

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
  min-height: 100vh;
  background-color: #f5f5f5;
}

.main-content {
  padding: 20px;
}

.content-area {
  max-width: 1200px;
  margin: 0 auto;
}

.content-area h2 {
  margin-bottom: 10px;
  color: #303133;
}

.content-area p {
  margin-bottom: 20px;
  color: #606266;
}

.dashboard {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
  margin-top: 20px;
}

.dashboard-card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.dashboard-card h3 {
  margin: 0;
  color: #303133;
  font-size: 16px;
}

.dashboard-card p {
  margin: 10px 0;
  color: #606266;
}
</style>
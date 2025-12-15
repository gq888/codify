<template>
  <div class="chat-widget" v-show="!chatStore.isMinimized">
    <div class="chat-header">
      <h3 @click="showAgentList">{{ currentAgentName }}</h3>
      <div class="chat-controls">
        <el-button 
          type="info" 
          size="small" 
          circle
          @click="chatStore.minimize"
        >
          <el-icon><Minus /></el-icon>
        </el-button>
        <el-button 
          type="info" 
          size="small" 
          circle
          @click="closeChat"
        >
          <el-icon><Close /></el-icon>
        </el-button>
      </div>
    </div>
    
    <!-- 智能体列表模态框 -->
    <el-dialog
      v-model="agentListVisible"
      title="智能体列表"
      width="600px"
      :close-on-click-modal="false"
      @close="handleCloseAgentList"
    >
      <div class="agent-list-container" v-loading="loadingAgents">
        <el-table
          :data="agents"
          style="width: 100%"
          :row-class-name="getRowClassName"
        >
          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="name" label="智能体名称" />
          <el-table-column prop="description" label="描述" show-overflow-tooltip />
          <el-table-column label="操作" width="300" fixed="right">
            <template #default="scope">
              <el-button
                type="primary"
                size="small"
                @click="handleCheckToken(scope.row)"
                :loading="checkingTokens[scope.row.id]"
              >
                检查/创建Token
              </el-button>
              <el-button
                type="success"
                size="small"
                @click="handleSelectAgent(scope.row)"
              >
                选择使用
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="agentListVisible = false">关闭</el-button>
        </span>
      </template>
    </el-dialog>
    
    <div class="chat-body">
      <div class="chat-messages" ref="messagesContainer">
        <div
          v-for="(message, index) in chatStore.messages"
          :key="index"
          :class="['message', `${message.sender}-message`]"
        >
          <div class="message-content">
            {{ message.content }}
          </div>
        </div>
      </div>
      
      <div class="chat-input-area">
        <div class="input-container">
          <el-input
            v-model="inputMessage"
            placeholder="输入消息..."
            maxlength="500"
            show-word-limit
            @keyup.enter="handleSendMessage"
            :disabled="chatStore.isLoading"
          />
          <el-button
            type="primary"
            @click="handleSendMessage"
            :loading="chatStore.isLoading"
            :disabled="!inputMessage.trim()"
          >
            发送
          </el-button>
        </div>
      </div>
    </div>
  </div>

  <!-- 最小化状态按钮 -->
  <div class="chat-minimized" v-show="chatStore.isMinimized">
    <el-button 
      type="primary" 
      @click="chatStore.restore"
      class="restore-btn"
    >
      <el-badge 
        :value="chatStore.hasNewMessage ? '!' : ''" 
        :hidden="!chatStore.hasNewMessage"
        class="notification-badge"
      >
        AI助手
      </el-badge>
    </el-button>
  </div>
</template>

<script setup>
import { ref, nextTick, watch, onMounted } from 'vue'
import { useChatStore } from '@/store/chat'
import { ElMessage } from 'element-plus'
import { Minus, Close } from '@element-plus/icons-vue'
import api from '@/utils/api'

const chatStore = useChatStore()
const inputMessage = ref('')
const messagesContainer = ref(null)

// 智能体列表模态框相关状态
const agentListVisible = ref(false)
const agents = ref([])
const loadingAgents = ref(false)
const checkingTokens = ref({})
const currentAgentName = ref('AI助手')

// 滚动到底部
const scrollToBottom = async () => {
  await nextTick()
  if (messagesContainer.value) {
    messagesContainer.value.scrollTo({
      top: messagesContainer.value.scrollHeight,
      behavior: 'smooth'
    })
  }
}

// 发送消息
const handleSendMessage = async () => {
  if (!inputMessage.value.trim() || chatStore.isLoading) return
  
  const message = inputMessage.value.trim()
  inputMessage.value = ''
  
  try {
    await chatStore.sendMessageStream(message)
    await scrollToBottom()
  } catch (error) {
    if (error.message === '登录已过期') {
      // 路由跳转会在路由守卫中处理
    } else {
      ElMessage.error('发送消息失败')
    }
  }
}

// 关闭聊天窗口
const closeChat = () => {
  chatStore.close()
  // 这里可以添加完全隐藏的逻辑
}

// 监听新消息，自动滚动到底部
watch(
  () => chatStore.messages.length,
  () => {
    scrollToBottom()
  }
)

// 显示智能体列表模态框
const showAgentList = async () => {
  agentListVisible.value = true
  await loadAgents()
}

// 加载智能体数据
const loadAgents = async () => {
  try {
    loadingAgents.value = true
    const response = await api.get('/api/agents')
    agents.value = response.data || []
  } catch (error) {
    console.error('加载智能体列表失败:', error)
    ElMessage.error('加载智能体列表失败')
    agents.value = []
  } finally {
    loadingAgents.value = false
  }
}

// 检查/创建Token
const handleCheckToken = async (agent) => {
  try {
    checkingTokens.value[agent.id] = true
    const response = await api.post(`/api/agents/${agent.id}/check-token`)
    
    if (response.data.exists) {
      ElMessage.success(`智能体 ${agent.name} 的Token已存在`)
    } else {
      ElMessage.success(`已为智能体 ${agent.name} 创建新Token`)
    }
  } catch (error) {
    console.error('检查/创建Token失败:', error)
    ElMessage.error('操作失败，请重试')
  } finally {
    checkingTokens.value[agent.id] = false
  }
}

// 选择智能体
const handleSelectAgent = (agent) => {
  currentAgentName.value = agent.name
  agentListVisible.value = false
  ElMessage.success(`已切换到智能体: ${agent.name}`)
}

// 关闭智能体列表模态框
const handleCloseAgentList = () => {
  agents.value = []
  checkingTokens.value = {}
}

// 组件挂载时滚动到底部
onMounted(() => {
  scrollToBottom()
})
</script>

<style scoped>
.chat-widget {
  position: fixed;
  right: 20px;
  bottom: 20px;
  width: 350px;
  height: 500px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
  display: flex;
  flex-direction: column;
  z-index: 1000;
  transition: all 0.3s ease;
}

.chat-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 15px 20px;
  border-radius: 8px 8px 0 0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.chat-header h3 {
  font-size: 16px;
  font-weight: 500;
  margin: 0;
}

.chat-controls {
  display: flex;
  gap: 8px;
}

.chat-body {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.chat-messages {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  background: #fafafa;
  max-height: 400px;
  min-height: 200px;
}

.message {
  margin-bottom: 15px;
  display: flex;
  flex-direction: column;
  animation: fadeIn 0.3s ease;
}

.user-message {
  align-items: flex-end;
}

.agent-message {
  align-items: flex-start;
}

.system-message {
  align-items: center;
}

.message-content {
  max-width: 80%;
  padding: 10px 15px;
  border-radius: 18px;
  font-size: 14px;
  line-height: 1.4;
}

.user-message .message-content {
  background: #667eea;
  color: white;
  border-bottom-right-radius: 4px;
}

.agent-message .message-content {
  background: white;
  color: #333;
  border: 1px solid #e0e0e0;
  border-bottom-left-radius: 4px;
}

.system-message .message-content {
  background: #f0f0f0;
  color: #666;
  font-size: 12px;
  font-style: italic;
  max-width: 100%;
  text-align: center;
}

.chat-input-area {
  padding: 15px;
  background: white;
  border-top: 1px solid #e0e0e0;
  border-radius: 0 0 8px 8px;
}

.input-container {
  display: flex;
  gap: 10px;
}

.chat-minimized {
  position: fixed;
  right: 20px;
  bottom: 20px;
  z-index: 1000;
}

.restore-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 25px;
  cursor: pointer;
  font-size: 14px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  transition: transform 0.2s;
}

.restore-btn:hover {
  transform: translateY(-2px);
}

.notification-badge {
  animation: pulse 2s infinite;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes pulse {
  0% {
    transform: scale(1);
    opacity: 1;
  }
  50% {
    transform: scale(1.2);
    opacity: 0.7;
  }
  100% {
    transform: scale(1);
    opacity: 1;
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .chat-widget {
    width: 90%;
    right: 5%;
    left: 5%;
  }
}
</style>
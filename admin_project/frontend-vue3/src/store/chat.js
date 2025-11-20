import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/utils/api'
import { useAuthStore } from '@/store/auth'

export const useChatStore = defineStore('chat', () => {
  const messages = ref([
    {
      content: '您好！我是AI助手，有什么可以帮助您的吗？',
      sender: 'system',
      timestamp: new Date()
    }
  ])
  const isMinimized = ref(false)
  const hasNewMessage = ref(false)
  const isLoading = ref(false)
  
  const addMessage = (content, sender) => {
    messages.value.push({
      content,
      sender,
      timestamp: new Date()
    })
    
    // 如果聊天窗口最小化且有新消息，显示通知
    if (isMinimized.value && sender === 'agent') {
      hasNewMessage.value = true
    }
  }
  
  const sendMessage = async (message) => {
    if (!message.trim()) return
    
    // 添加用户消息
    addMessage(message, 'user')
    isLoading.value = true
    
    try {
      const response = await api.post('/api/chat', { message }, { timeout: 60000 })
      const data = response.data
      
      if (response.status === 200 && data.status === 'success') {
        addMessage(data.response, 'agent')
      } else {
        addMessage(`抱歉，处理消息时出现错误：${data.error || '未知错误'}`, 'agent')
      }
    } catch (error) {
      if (error.response?.status === 401) {
        // Token过期，需要重新登录
        const authStore = useAuthStore()
        authStore.logout()
        throw new Error('登录已过期')
      } else if (error.code === 'ECONNABORTED') {
        // 请求超时（通常是模型响应较慢）
        addMessage('抱歉，服务器响应超时，请稍后重试。', 'agent')
      } else {
        addMessage('抱歉，网络连接失败，请稍后重试。', 'agent')
      }
    } finally {
      isLoading.value = false
    }
  }
  
  const minimize = () => {
    isMinimized.value = true
  }
  
  const restore = () => {
    isMinimized.value = false
    hasNewMessage.value = false
  }
  
  const close = () => {
    isMinimized.value = false
    // 这里可以添加完全关闭的逻辑
  }
  
  return {
    messages,
    isMinimized,
    hasNewMessage,
    isLoading,
    addMessage,
    sendMessage,
    minimize,
    restore,
    close
  }
})
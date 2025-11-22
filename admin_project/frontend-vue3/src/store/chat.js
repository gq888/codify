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
  
  const sendMessageStream = async (message) => {
    if (!message.trim()) return
    
    addMessage(message, 'user')
    isLoading.value = true
    
    const authStore = useAuthStore()
    const token = authStore.token
    
    const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws'
    const wsUrl = `${protocol}://${window.location.host}/api/chat/ws?token=${encodeURIComponent(token || '')}`
    
    return new Promise((resolve, reject) => {
      let ws
      let agentIndex = null
      
      try {
        ws = new WebSocket(wsUrl)
      } catch (err) {
        isLoading.value = false
        addMessage('抱歉，聊天连接建立失败，请稍后重试。', 'agent')
        reject(err)
        return
      }
      
      ws.onopen = () => {
        ws.send(JSON.stringify({ message }))
      }
      
      ws.onmessage = (event) => {
        console.log(event.data)
        let data
        try {
          data = JSON.parse(event.data)
        } catch {
          return
        }
        
        if (data.type === 'js_eval_request') {
          const code = data.code || ''
          let result
          let ok = true
          let errorMsg = ''
          try {
            // eslint-disable-next-line no-eval
            result = eval(code)
          } catch (e) {
            ok = false
            errorMsg = String(e)
          }

          let resultStr = ''
          if (ok) {
            try {
              if (typeof result === 'string') {
                resultStr = result
              } else {
                resultStr = JSON.stringify(result)
              }
            } catch {
              resultStr = String(result)
            }

            addMessage(`[浏览器 JS 执行结果] ${resultStr}`, 'system')
          } else {
            addMessage(`[浏览器 JS 执行错误] ${errorMsg}`, 'system')
          }

          try {
            ws.send(JSON.stringify({
              type: 'js_eval_result',
              ok,
              result: ok ? resultStr : null,
              error: ok ? null : errorMsg
            }))
          } catch {
            // 忽略发送错误
          }

          return
        }

        if (data.type === 'tool' && data.phase === 'start') {
          const tool = data.tool || '未知工具'
          let preview = ''
          if (data.input) {
            try {
              const text = String(data.input)
              preview = ` 参数: ${text.slice(0, 80)}${text.length > 80 ? '...' : ''}`
            } catch {
              preview = ''
            }
          }
          addMessage(`[工具] ${tool}${preview}`, 'system')
          return
        }

        if (data.type === 'error') {
          if (data.code === 'unauthorized') {
            const innerAuth = useAuthStore()
            innerAuth.logout()
            isLoading.value = false
            ws.close()
            reject(new Error('登录已过期'))
            return
          }
          
          addMessage(`抱歉，聊天发生错误：${data.error || '未知错误'}`, 'agent')
          isLoading.value = false
          ws.close()
          reject(new Error(data.error || 'WebSocket error'))
          return
        }
        
        if (data.type === 'token' || data.type === 'final') {
          if (agentIndex === null) {
            messages.value.push({
              content: '',
              sender: 'agent',
              timestamp: new Date()
            })
            agentIndex = messages.value.length - 1
          }
          
          const piece = data.content || ''
          if (piece) {
            messages.value[agentIndex].content += piece
          }
          
          if (data.type === 'final') {
            isLoading.value = false
          }
        }
      }
      
      ws.onerror = () => {
        if (isLoading.value) {
          isLoading.value = false
        }
        addMessage('抱歉，聊天连接出现错误，请稍后重试。', 'agent')
        reject(new Error('WebSocket error'))
      }
      
      ws.onclose = () => {
        if (isLoading.value) {
          isLoading.value = false
        }
        resolve()
      }
    })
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
    sendMessageStream,
    minimize,
    restore,
    close
  }
})
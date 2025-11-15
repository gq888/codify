import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import api from '@/utils/api'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('access_token') || '')
  const username = ref(localStorage.getItem('username') || '')
  
  const isAuthenticated = computed(() => !!token.value)
  
  const login = async (credentials) => {
    try {
      const response = await api.post('/api/login', credentials)
      const data = response.data
      
      if (response.status === 200 && data.code === 200) {
        token.value = data.data.access_token
        username.value = data.data.username
        
        localStorage.setItem('access_token', data.data.access_token)
        localStorage.setItem('username', data.data.username)
        
        ElMessage.success('登录成功')
        return { success: true }
      }
    } catch (error) {
      const message = error.response?.data?.detail || '登录失败'
      ElMessage.error(message)
      return { success: false, message }
    }
  }
  
  const logout = () => {
    token.value = ''
    username.value = ''
    localStorage.removeItem('access_token')
    localStorage.removeItem('username')
    ElMessage.success('已退出登录')
  }
  
  return {
    token,
    username,
    isAuthenticated,
    login,
    logout
  }
})
<template>
  <el-dialog
    v-model="visible"
    :title="dialogTitle"
    width="500px"
    :close-on-click-modal="false"
    @close="handleClose"
  >
    <el-form
      ref="userFormRef"
      :model="userForm"
      :rules="formRules"
      label-width="80px"
      v-loading="loading"
    >
      <el-form-item label="用户名" prop="username">
        <el-input
          v-model="userForm.username"
          placeholder="请输入用户名"
          :disabled="mode === 'edit'"
        />
      </el-form-item>
      
      <el-form-item label="邮箱" prop="email">
        <el-input
          v-model="userForm.email"
          placeholder="请输入邮箱地址"
          type="email"
        />
      </el-form-item>
      
      <el-form-item label="姓名" prop="full_name">
        <el-input
          v-model="userForm.full_name"
          placeholder="请输入真实姓名"
        />
      </el-form-item>
      
      <el-form-item label="角色" prop="role">
        <el-select v-model="userForm.role" placeholder="请选择角色" style="width: 100%">
          <el-option label="管理员" value="admin" />
          <el-option label="普通用户" value="user" />
        </el-select>
      </el-form-item>
      
      <el-form-item label="状态" prop="disabled">
        <el-radio-group v-model="userForm.disabled">
          <el-radio :value="false">启用</el-radio>
          <el-radio :value="true">禁用</el-radio>
        </el-radio-group>
      </el-form-item>
      
      <!-- 密码字段只在新增时显示 -->
      <el-form-item v-if="mode === 'add'" label="密码" prop="password">
        <el-input
          v-model="userForm.password"
          placeholder="请输入密码"
          type="password"
          show-password
        />
      </el-form-item>
      
      <el-form-item v-if="mode === 'add'" label="确认密码" prop="confirmPassword">
        <el-input
          v-model="userForm.confirmPassword"
          placeholder="请再次输入密码"
          type="password"
          show-password
        />
      </el-form-item>
    </el-form>
    
    <template #footer>
      <span class="dialog-footer">
        <el-button @click="handleCancel">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="loading">
          {{ mode === 'add' ? '创建' : '保存' }}
        </el-button>
      </span>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, computed, watch, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { userApi } from '@/api/user'

// Props
const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false
  },
  userData: {
    type: Object,
    default: null
  },
  mode: {
    type: String,
    default: 'add', // 'add' 或 'edit'
    validator: (value) => ['add', 'edit'].includes(value)
  }
})

// Emits
const emit = defineEmits(['update:modelValue', 'success'])

// Refs
const userFormRef = ref(null)
const loading = ref(false)

// 表单数据
const userForm = ref({
  username: '',
  email: '',
  full_name: '',
  role: 'user',
  disabled: false,
  password: '',
  confirmPassword: ''
})

// 计算属性
const visible = computed({
  get: () => props.modelValue,
  set: (value) => emit('update:modelValue', value)
})

const dialogTitle = computed(() => {
  return props.mode === 'add' ? '新增用户' : '编辑用户'
})

// 表单验证规则
const validateConfirmPassword = (rule, value, callback) => {
  if (props.mode === 'add' && value !== userForm.value.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const formRules = ref({
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度应在3-20个字符之间', trigger: 'blur' },
    { 
      pattern: /^[a-zA-Z0-9_]+$/, 
      message: '用户名只能包含字母、数字和下划线', 
      trigger: 'blur' 
    }
  ],
  email: [
    { required: true, message: '请输入邮箱地址', trigger: 'blur' },
    { type: 'email', message: '请输入有效的邮箱地址', trigger: 'blur' }
  ],
  full_name: [
    { required: true, message: '请输入姓名', trigger: 'blur' },
    { min: 2, max: 50, message: '姓名长度应在2-50个字符之间', trigger: 'blur' }
  ],
  role: [
    { required: true, message: '请选择角色', trigger: 'change' }
  ],
  password: [
    { required: props.mode === 'add', message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度应在6-20个字符之间', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: props.mode === 'add', message: '请确认密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
})

// 方法
const resetForm = () => {
  userForm.value = {
    username: '',
    email: '',
    full_name: '',
    role: 'user',
    disabled: false,
    password: '',
    confirmPassword: ''
  }
}

const setFormData = (userData) => {
  if (userData) {
    userForm.value = {
      username: userData.username || '',
      email: userData.email || '',
      full_name: userData.full_name || '',
      role: userData.role || 'user',
      disabled: userData.disabled || false,
      password: '',
      confirmPassword: ''
    }
  }
}

const handleSubmit = async () => {
  if (!userFormRef.value) return
  
  try {
    // 表单验证
    await userFormRef.value.validate()
    
    loading.value = true
    
    // 准备提交数据
    const submitData = {
      username: userForm.value.username,
      email: userForm.value.email,
      full_name: userForm.value.full_name,
      role: userForm.value.role,
      disabled: userForm.value.disabled
    }
    
    // 新增用户时添加密码
    if (props.mode === 'add') {
      submitData.password = userForm.value.password
    }
    
    let response
    if (props.mode === 'add') {
      response = await userApi.createUser(submitData)
    } else {
      response = await userApi.updateUser(props.userData.id, submitData)
    }
    
    if (response.status === 200 || response.status === 201) {
      ElMessage.success(props.mode === 'add' ? '用户创建成功' : '用户更新成功')
      emit('success')
      visible.value = false
    } else {
      ElMessage.error('操作失败')
    }
    
  } catch (error) {
    if (error.response?.status === 400) {
      ElMessage.error(error.response.data?.detail || '数据验证失败')
    } else if (error.response?.status === 409) {
      ElMessage.error('用户名或邮箱已存在')
    } else {
      ElMessage.error('操作失败，请稍后重试')
    }
    console.error('用户表单提交失败:', error)
  } finally {
    loading.value = false
  }
}

const handleCancel = () => {
  visible.value = false
}

const handleClose = () => {
  resetForm()
  userFormRef.value?.clearValidate()
}

// 监听用户数据变化
watch(() => props.userData, (newUserData) => {
  if (newUserData) {
    setFormData(newUserData)
  } else {
    resetForm()
  }
}, { immediate: true })

// 监听对话框显示状态
watch(visible, (isVisible) => {
  if (isVisible) {
    nextTick(() => {
      userFormRef.value?.clearValidate()
    })
  }
})
</script>

<style scoped>
.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

:deep(.el-dialog__body) {
  padding-top: 20px;
  padding-bottom: 0;
}
</style>
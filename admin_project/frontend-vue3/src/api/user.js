import api from '@/utils/api'

/**
 * 用户管理API服务
 */
export const userApi = {
  /**
   * 获取用户列表
   * @param {Object} params - 查询参数
   * @param {number} params.skip - 跳过的记录数
   * @param {number} params.limit - 每页记录数
   * @param {string} params.search - 搜索关键词
   * @param {string} params.role - 角色筛选（admin/user）
   * @param {boolean} params.disabled - 状态筛选（true/false）
   * @returns {Promise} 用户列表数据
   */
  getUsers(params = {}) {
    const { skip = 0, limit = 10, search = '', role = '', disabled = '' } = params
    
    // 构建查询参数
    const queryParams = new URLSearchParams()
    queryParams.append('skip', skip)
    queryParams.append('limit', limit)
    if (search) {
      queryParams.append('search', search)
    }
    if (role) {
      queryParams.append('role', role)
    }
    if (disabled !== '') {
      queryParams.append('disabled', disabled)
    }
    
    return api.get(`/api/users?${queryParams.toString()}`)
  },

  /**
   * 获取单个用户信息
   * @param {number} userId - 用户ID
   * @returns {Promise} 用户详情
   */
  getUserById(userId) {
    return api.get(`/api/users/${userId}`)
  },

  /**
   * 创建新用户
   * @param {Object} userData - 用户数据
   * @param {string} userData.username - 用户名
   * @param {string} userData.password - 密码
   * @param {string} userData.email - 邮箱
   * @param {string} userData.full_name - 全名
   * @param {string} userData.role - 角色
   * @returns {Promise} 创建的用户数据
   */
  createUser(userData) {
    return api.post('/api/register', userData)
  },

  /**
   * 更新用户信息
   * @param {number} userId - 用户ID
   * @param {Object} userData - 更新的用户数据
   * @returns {Promise} 更新后的用户数据
   */
  updateUser(userId, userData) {
    return api.put(`/api/users/${userId}`, userData)
  },

  /**
   * 删除用户
   * @param {number} userId - 用户ID
   * @returns {Promise} 删除结果
   */
  deleteUser(userId) {
    return api.delete(`/api/users/${userId}`)
  },

  /**
   * 批量删除用户
   * @param {Array} userIds - 用户ID数组
   * @returns {Promise} 批量删除结果
   */
  batchDeleteUsers(userIds) {
    return api.post('/api/users/batch-delete', userIds)
  },

  /**
   * 搜索用户
   * @param {string} keyword - 搜索关键词
   * @param {Object} params - 其他参数
   * @returns {Promise} 搜索结果
   */
  searchUsers(keyword, params = {}) {
    const { limit = 10, skip = 0 } = params
    // 使用用户列表接口，通过search参数进行搜索
    return this.getUsers({ skip, limit, search: keyword })
  },

  /**
   * 获取用户统计信息
   * @returns {Promise} 统计数据
   */
  getUserStats() {
    return api.get('/api/users/stats')
  }
}

export default userApi
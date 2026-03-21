import http from './http'

export const authApi = {
  // 用户登录
  login: (credentials) => {
    return http.post('/auth/login', credentials)
  },

  // 用户注册
  register: (userData) => {
    return http.post('/auth/register', userData)
  },

  // 获取用户信息
  getUserInfo: () => {
    return http.get('/auth/me')
  },

  // 更新用户资料
  updateProfile: (profileData) => {
    return http.put('/auth/profile', profileData)
  },

  // 修改密码
  changePassword: (passwordData) => {
    return http.put('/auth/password', passwordData)
  },

  // 刷新token
  refreshToken: () => {
    return http.post('/auth/refresh')
  },

  // 登出
  logout: () => {
    return http.post('/auth/logout')
  }
}

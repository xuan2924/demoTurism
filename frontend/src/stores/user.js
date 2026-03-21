import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api/auth'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(null)
  const interests = ref([])

  const isLoggedIn = computed(() => !!token.value)

  const setToken = (newToken) => {
    token.value = newToken
    if (newToken) {
      localStorage.setItem('token', newToken)
    } else {
      localStorage.removeItem('token')
    }
  }

  const setUserInfo = (info) => {
    userInfo.value = info
    if (info?.interests) {
      interests.value = info.interests
    }
  }

  const setInterests = (newInterests) => {
    interests.value = newInterests
    if (userInfo.value) {
      userInfo.value.interests = newInterests
    }
  }

  const login = async (credentials) => {
    try {
      const response = await authApi.login(credentials)
      const { token: newToken, user } = response.data
      
      setToken(newToken)
      setUserInfo(user)
      
      return { success: true, data: response.data }
    } catch (error) {
      return { 
        success: false, 
        message: error.response?.data?.msg || '登录失败' 
      }
    }
  }

  const register = async (userData) => {
    try {
      const response = await authApi.register(userData)
      return { success: true, data: response.data }
    } catch (error) {
      return { 
        success: false, 
        message: error.response?.data?.msg || '注册失败' 
      }
    }
  }

  const logout = () => {
    setToken('')
    setUserInfo(null)
    interests.value = []
  }

  const updateProfile = async (profileData) => {
    try {
      const response = await authApi.updateProfile(profileData)
      setUserInfo(response.data)
      return { success: true, data: response.data }
    } catch (error) {
      return { 
        success: false, 
        message: error.response?.data?.msg || '更新失败' 
      }
    }
  }

  return {
    token,
    userInfo,
    interests,
    isLoggedIn,
    setToken,
    setUserInfo,
    setInterests,
    login,
    register,
    logout,
    updateProfile
  }
})

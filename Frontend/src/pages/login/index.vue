<template>
  <view class="page">
    <view class="page-header">
      <view class="back-btn" @click="goBack">
        <view class="back-arrow"></view>
      </view>
    </view>
    <view class="login-header">
      <view class="logo"></view>
      <text class="app-name">个性化旅游系统</text>
      <text class="app-slogan">开启您的智能旅行之旅</text>
    </view>

    <view class="login-form">
      <view class="input-group">
        <view class="input-item" :class="{ active: activeInput === 'phone' }">
          <text class="input-label">手机号</text>
          <input
            v-model="loginForm.phone"
            class="input-field"
            type="number"
            placeholder="请输入手机号"
            placeholder-class="input-placeholder"
            @focus="activeInput = 'phone'"
            @blur="activeInput = ''"
          />
        </view>

        <view class="input-item" :class="{ active: activeInput === 'password' }">
          <text class="input-label">密码</text>
          <input
            v-model="loginForm.password"
            class="input-field"
            :password="!showPassword"
            placeholder="请输入密码"
            placeholder-class="input-placeholder"
            @focus="activeInput = 'password'"
            @blur="activeInput = ''"
          />
          <view class="password-toggle" @click="showPassword = !showPassword">
            <image
              class="toggle-icon"
              :src="showPassword ? '/static/icons/eye-off.svg' : '/static/icons/eye.svg'"
              mode="aspectFit"
            />
          </view>
        </view>
      </view>

      <view class="form-options">
        <view class="remember-me" @click="rememberMe = !rememberMe">
          <view class="checkbox" :class="{ checked: rememberMe }">
            <image
              v-if="rememberMe"
              class="check-icon"
              src="/static/icons/check.svg"
              mode="aspectFit"
            />
          </view>
          <text class="option-text">记住我</text>
        </view>
        <text class="forgot-link">忘记密码？</text>
      </view>

      <view class="login-btn" @click="handleLogin">
        <text class="login-btn-text">登录</text>
      </view>

      <view class="register-row">
        <text class="register-hint">还没有账号？</text>
        <text class="register-link" @click="switchToRegister">立即注册</text>
      </view>
    </view>

    <view class="agreement-row">
      <view class="agreement-check" @click="agreedToTerms = !agreedToTerms">
        <view class="checkbox small" :class="{ checked: agreedToTerms }">
          <image
            v-if="agreedToTerms"
            class="check-icon small"
            src="/static/icons/check.svg"
            mode="aspectFit"
          />
        </view>
      </view>
      <text class="agreement-text">
        登录即表示同意
        <text class="link" @click.stop="openUrl('terms')">《用户协议》</text>
      </text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'

import {
  clearRememberedPhone,
  getAuthSession,
  getRememberedPhone,
  login,
  saveRememberedPhone,
} from '../../utils/auth-api'
import { completeAuthNavigation } from '../../utils/auth-navigation'

const activeInput = ref('')
const showPassword = ref(false)
const rememberMe = ref(false)
const agreedToTerms = ref(true)
const submitting = ref(false)
const canGoBack = computed(() => {
  const pages = getCurrentPages()
  return pages.length > 1
})

const loginForm = reactive({
  phone: '',
  password: '',
})

function goBack() {
  if (canGoBack.value) {
    uni.navigateBack()
    return
  }

  uni.switchTab({ url: '/pages/index/index' })
}

function isValidPhone(phone: string): boolean {
  return /^1\d{10}$/.test(phone)
}

function normalizePhone(phone: string): string {
  return phone.trim()
}

async function handleLogin() {
  const phone = normalizePhone(loginForm.phone)
  const password = loginForm.password.trim()

  if (!phone) {
    uni.showToast({ title: '请输入手机号', icon: 'none' })
    return
  }

  if (!isValidPhone(phone)) {
    uni.showToast({ title: '请输入正确的手机号', icon: 'none' })
    return
  }

  if (!password) {
    uni.showToast({ title: '请输入密码', icon: 'none' })
    return
  }

  if (!agreedToTerms.value) {
    uni.showToast({ title: '请同意用户协议', icon: 'none' })
    return
  }

  if (submitting.value) return

  submitting.value = true
  try {
    await login(phone, password)
    if (rememberMe.value) {
      saveRememberedPhone(phone)
    } else {
      clearRememberedPhone()
    }
    uni.showToast({ title: '登录成功', icon: 'success' })
    setTimeout(() => {
      completeAuthNavigation()
    }, 500)
  } catch (error) {
    uni.showToast({
      title: error instanceof Error ? error.message : '登录失败',
      icon: 'none',
    })
  } finally {
    submitting.value = false
  }
}

function switchToRegister() {
  uni.navigateTo({ url: '/pages/login/register' })
}

function openUrl(type: string) {
  const routeMap: Record<string, string> = {
    terms: '/pages/settings/agreement',
  }

  const targetUrl = routeMap[type]
  if (!targetUrl) {
    return
  }

  uni.navigateTo({ url: targetUrl })
}

onShow(() => {
  const session = getAuthSession()
  if (session) {
    completeAuthNavigation()
    return
  }

  const rememberedPhone = getRememberedPhone()
  loginForm.phone = rememberedPhone
  rememberMe.value = Boolean(rememberedPhone)
})
</script>

<style scoped>
.page {
  --login-surface: var(--app-surface-strong);
  --login-surface-soft: var(--app-surface-soft);
  --login-surface-overlay: var(--app-surface-overlay);
  --login-border: var(--app-border);
  --login-text: var(--app-text);
  --login-muted: var(--app-text-muted);
  --login-soft: var(--app-text-soft);
  min-height: 100vh;
  background: var(--app-page-bg);
  padding: calc(var(--status-bar-height) + 60rpx) 45rpx 60rpx;
  box-sizing: border-box;
}

.page-header {
  display: flex;
  align-items: center;
  height: 68rpx;
}

.back-btn {
  width: 68rpx;
  height: 68rpx;
  border-radius: 20rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--login-surface-overlay);
  border: 2rpx solid var(--login-border);
  box-shadow: 0 10rpx 24rpx var(--app-shadow-color);
}

.back-arrow {
  width: 18rpx;
  height: 18rpx;
  border-left: 4rpx solid var(--login-text);
  border-bottom: 4rpx solid var(--login-text);
  transform: rotate(45deg);
}

.login-header {
  margin-top: 18rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.logo {
  width: 140rpx;
  height: 140rpx;
  border-radius: 32rpx;
  background: linear-gradient(145deg, #dff4ff 0%, #a8dfff 50%, #7ec8e3 100%);
  box-shadow: 0 12rpx 40rpx rgba(0, 122, 255, 0.2);
}

.app-name {
  margin-top: 32rpx;
  font-size: 44rpx;
  font-weight: 700;
  color: var(--login-text);
  line-height: 1;
}

.app-slogan {
  margin-top: 14rpx;
  font-size: 28rpx;
  color: var(--login-muted);
  line-height: 1;
}

.login-form {
  margin-top: 80rpx;
  background: var(--login-surface);
  border-radius: 37rpx;
  padding: 40rpx 36rpx;
  box-shadow: 0 8rpx 32rpx var(--app-shadow-color);
}

.input-group {
  display: flex;
  flex-direction: column;
  gap: 24rpx;
}

.input-item {
  display: flex;
  align-items: center;
  height: 96rpx;
  padding: 0 28rpx;
  background: var(--login-surface-soft);
  border-radius: 20rpx;
  border: 2rpx solid transparent;
  transition: all 0.2s ease;
}

.input-item.active {
  background: var(--login-surface);
  border-color: var(--app-primary);
  box-shadow: 0 4rpx 16rpx rgba(0, 122, 255, 0.1);
}

.input-label {
  width: 112rpx;
  font-size: 30rpx;
  font-weight: 500;
  color: var(--login-text);
  line-height: 1;
}

.input-field {
  flex: 1;
  height: 100%;
  font-size: 30rpx;
  color: var(--login-text);
  padding: 0;
}

.input-placeholder {
  color: var(--login-soft);
}

.password-toggle {
  width: 44rpx;
  height: 44rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.toggle-icon {
  width: 36rpx;
  height: 36rpx;
  opacity: 0.5;
}

.form-options {
  margin-top: 28rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.remember-me {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.checkbox {
  width: 36rpx;
  height: 36rpx;
  border-radius: 8rpx;
  border: 2rpx solid var(--login-border);
  background: var(--login-surface);
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.checkbox.checked {
  background: #007aff;
  border-color: #007aff;
}

.check-icon {
  width: 22rpx;
  height: 22rpx;
}

.checkbox.small {
  width: 28rpx;
  height: 28rpx;
  border-radius: 6rpx;
}

.check-icon.small {
  width: 16rpx;
  height: 16rpx;
}

.option-text {
  font-size: 26rpx;
  color: var(--login-muted);
  line-height: 1;
}

.forgot-link {
  font-size: 26rpx;
  color: var(--app-primary);
  line-height: 1;
}

.login-btn {
  margin-top: 40rpx;
  height: 96rpx;
  border-radius: 48rpx;
  background: linear-gradient(135deg, #007aff 0%, #0056cc 100%);
  box-shadow: 0 8rpx 24rpx rgba(0, 122, 255, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
}

.login-btn:active {
  transform: scale(0.98);
  opacity: 0.9;
}

.login-btn-text {
  font-size: 34rpx;
  font-weight: 600;
  color: #ffffff;
  line-height: 1;
}

.register-row {
  margin-top: 32rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8rpx;
}

.register-hint {
  font-size: 26rpx;
  color: var(--login-muted);
  line-height: 1;
}

.register-link {
  font-size: 26rpx;
  color: var(--app-primary);
  font-weight: 500;
  line-height: 1;
}

.agreement-row {
  margin-top: 40rpx;
  display: flex;
  align-items: flex-start;
  gap: 12rpx;
  padding: 0 20rpx;
}

.agreement-check {
  padding-top: 4rpx;
}

.agreement-text {
  flex: 1;
  font-size: 22rpx;
  color: var(--login-soft);
  line-height: 1.5;
}

.link {
  color: var(--app-primary);
}
</style>

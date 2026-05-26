<template>
  <view class="page">
    <view class="page-header">
      <view class="back-btn" @click="goBack">
        <view class="back-arrow"></view>
      </view>
      <text class="page-title">注册</text>
      <view class="placeholder"></view>
    </view>

    <view class="register-form">
      <view class="form-title">
        <text class="title-main">创建新账号</text>
        <text class="title-sub">加入我们，开启智能旅行之旅</text>
      </view>

      <view class="input-group">
        <view class="input-item" :class="{ active: activeInput === 'phone' }">
          <text class="input-label">手机号</text>
          <input
            class="input-field"
            type="number"
            placeholder="请输入手机号"
            placeholder-class="input-placeholder"
            v-model="registerForm.phone"
            @focus="activeInput = 'phone'"
            @blur="activeInput = ''"
          />
        </view>

        <view class="input-item" :class="{ active: activeInput === 'password' }">
          <text class="input-label">密码</text>
          <input
            class="input-field"
            :password="!showPassword"
            placeholder="设置登录密码"
            placeholder-class="input-placeholder"
            v-model="registerForm.password"
            @focus="activeInput = 'password'"
            @blur="activeInput = ''"
          />
          <view class="password-toggle" @click="showPassword = !showPassword">
            <image class="toggle-icon" :src="showPassword ? '/static/icons/eye-off.svg' : '/static/icons/eye.svg'" mode="aspectFit" />
          </view>
        </view>
      </view>

      <view class="agreement-row">
        <view class="agreement-check" @click="agreedToTerms = !agreedToTerms">
          <view class="checkbox small" :class="{ checked: agreedToTerms }">
            <image v-if="agreedToTerms" class="check-icon small" src="/static/icons/check.svg" mode="aspectFit" />
          </view>
        </view>
        <text class="agreement-text">
          我已阅读并同意
          <text class="link" @click.stop="openUrl('terms')">《用户协议》</text>
        </text>
      </view>

      <view class="register-btn" @click="handleRegister">
        <text class="register-btn-text">注册</text>
      </view>

      <view class="login-row">
        <text class="login-hint">已有账号？</text>
        <text class="login-link" @click="goBack">立即登录</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'

import { register } from '../../utils/auth-api'
import { completeAuthNavigation } from '../../utils/auth-navigation'

const activeInput = ref('')
const showPassword = ref(false)
const agreedToTerms = ref(true)
const submitting = ref(false)

const registerForm = reactive({
  phone: '',
  password: '',
})

function goBack() {
  uni.navigateBack()
}

function isValidPhone(phone: string): boolean {
  return /^1\d{10}$/.test(phone)
}

async function handleRegister() {
  const phone = registerForm.phone.trim()
  const password = registerForm.password.trim()

  if (!phone) {
    uni.showToast({ title: '请输入手机号', icon: 'none' })
    return
  }
  if (!isValidPhone(phone)) {
    uni.showToast({ title: '请输入正确的手机号', icon: 'none' })
    return
  }
  if (!password) {
    uni.showToast({ title: '请设置密码', icon: 'none' })
    return
  }
  if (password.length < 6) {
    uni.showToast({ title: '密码至少 6 位', icon: 'none' })
    return
  }
  if (!agreedToTerms.value) {
    uni.showToast({ title: '请同意用户协议', icon: 'none' })
    return
  }
  if (submitting.value) return

  submitting.value = true
  try {
    await register(phone, password)
    uni.showToast({ title: '注册成功', icon: 'success' })
    setTimeout(() => {
      completeAuthNavigation()
    }, 500)
  } catch (error) {
    uni.showToast({
      title: error instanceof Error ? error.message : '注册失败',
      icon: 'none',
    })
  } finally {
    submitting.value = false
  }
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
</script>

<style scoped>
.page {
  --register-surface: var(--app-surface-strong);
  --register-surface-soft: var(--app-surface-soft);
  --register-surface-overlay: var(--app-surface-overlay);
  --register-border: var(--app-border);
  --register-text: var(--app-text);
  --register-muted: var(--app-text-muted);
  --register-soft: var(--app-text-soft);
  min-height: 100vh;
  background: var(--app-page-bg);
  padding: calc(var(--status-bar-height)) 0 0;
  box-sizing: border-box;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 88rpx;
  padding: 0 32rpx;
}

.back-btn {
  width: 60rpx;
  height: 60rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.back-arrow {
  width: 20rpx;
  height: 20rpx;
  border-left: 4rpx solid var(--register-text);
  border-bottom: 4rpx solid var(--register-text);
  transform: rotate(45deg);
}

.page-title {
  font-size: 34rpx;
  font-weight: 600;
  color: var(--register-text);
  line-height: 1;
}

.placeholder {
  width: 60rpx;
}

.register-form {
  margin-top: 40rpx;
  background: var(--register-surface);
  border-radius: 37rpx 37rpx 0 0;
  padding: 48rpx 45rpx 60rpx;
  box-shadow: 0 -8rpx 32rpx var(--app-shadow-color);
  min-height: calc(100vh - 88rpx - var(--status-bar-height));
  box-sizing: border-box;
}

.form-title {
  margin-bottom: 48rpx;
}

.title-main {
  display: block;
  font-size: 48rpx;
  font-weight: 700;
  color: var(--register-text);
  line-height: 1.2;
}

.title-sub {
  display: block;
  margin-top: 12rpx;
  font-size: 28rpx;
  color: var(--register-muted);
  line-height: 1;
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
  background: var(--register-surface-soft);
  border-radius: 20rpx;
  border: 2rpx solid transparent;
  transition: all 0.2s ease;
}

.input-item.active {
  background: var(--register-surface);
  border-color: var(--app-primary);
  box-shadow: 0 4rpx 16rpx rgba(0, 122, 255, 0.1);
}

.input-label {
  width: 112rpx;
  font-size: 30rpx;
  font-weight: 500;
  color: var(--register-text);
  line-height: 1;
}

.input-field {
  flex: 1;
  height: 100%;
  font-size: 30rpx;
  color: var(--register-text);
  padding: 0;
}

.input-placeholder {
  color: var(--register-soft);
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

.agreement-row {
  margin-top: 32rpx;
  display: flex;
  align-items: flex-start;
  gap: 12rpx;
}

.agreement-check {
  padding-top: 4rpx;
}

.checkbox {
  width: 36rpx;
  height: 36rpx;
  border-radius: 8rpx;
  border: 2rpx solid var(--register-border);
  background: var(--register-surface);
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

.agreement-text {
  flex: 1;
  font-size: 22rpx;
  color: var(--register-soft);
  line-height: 1.5;
}

.link {
  color: var(--app-primary);
}

.register-btn {
  margin-top: 40rpx;
  height: 96rpx;
  border-radius: 48rpx;
  background: linear-gradient(135deg, #007aff 0%, #0056cc 100%);
  box-shadow: 0 8rpx 24rpx rgba(0, 122, 255, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
}

.register-btn:active {
  transform: scale(0.98);
  opacity: 0.9;
}

.register-btn-text {
  font-size: 34rpx;
  font-weight: 600;
  color: #ffffff;
  line-height: 1;
}

.login-row {
  margin-top: 32rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8rpx;
}

.login-hint {
  font-size: 26rpx;
  color: var(--register-muted);
  line-height: 1;
}

.login-link {
  font-size: 26rpx;
  color: var(--app-primary);
  font-weight: 500;
  line-height: 1;
}
</style>

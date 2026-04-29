<template>
  <view class="page">
    <view class="ambient ambient-left"></view>
    <view class="ambient ambient-right"></view>

    <view class="shell">
      <view class="hero">
        <view class="logo-wrap">
          <view class="logo-core"></view>
        </view>
        <text class="eyebrow">SMART TRAVEL ACCOUNT</text>
        <text class="app-name">个性化旅游系统</text>
        <text class="app-slogan">登录后继续你的行程、收藏和导航记录</text>
      </view>

      <view class="login-card">
        <view class="card-head">
          <text class="card-title">欢迎回来</text>
          <text class="card-subtitle">使用手机号和密码登录</text>
        </view>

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
              <image v-if="rememberMe" class="check-icon" src="/static/icons/check.svg" mode="aspectFit" />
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
            <image v-if="agreedToTerms" class="check-icon small" src="/static/icons/check.svg" mode="aspectFit" />
          </view>
        </view>
        <text class="agreement-text">
          登录即表示同意
          <text class="link" @click.stop="openUrl('terms')">《用户协议》</text>
          和
          <text class="link" @click.stop="openUrl('privacy')">《隐私政策》</text>
        </text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'

const activeInput = ref('')
const showPassword = ref(false)
const rememberMe = ref(false)
const agreedToTerms = ref(true)

const loginForm = reactive({
  phone: '',
  password: '',
})

function handleLogin() {
  if (!loginForm.phone) {
    uni.showToast({ title: '请输入手机号', icon: 'none' })
    return
  }
  if (!loginForm.password) {
    uni.showToast({ title: '请输入密码', icon: 'none' })
    return
  }
  if (!agreedToTerms.value) {
    uni.showToast({ title: '请同意用户协议', icon: 'none' })
    return
  }

  uni.showToast({ title: '登录成功', icon: 'success' })
  setTimeout(() => {
    uni.switchTab({ url: '/pages/index/index' })
  }, 1000)
}

function switchToRegister() {
  uni.navigateTo({ url: '/pages/login/register' })
}

function openUrl(type: string) {
  console.log('open url:', type)
}
</script>

<style scoped>
.page {
  --bg: #eef4f7;
  --card: rgba(255, 255, 255, 0.92);
  --line: rgba(30, 60, 90, 0.08);
  --text: #112031;
  --muted: #728196;
  --accent: #1273ea;
  --accent-deep: #0a55c8;
  min-height: 100vh;
  background:
    radial-gradient(circle at 15% 18%, rgba(125, 202, 255, 0.34), transparent 26%),
    radial-gradient(circle at 86% 10%, rgba(255, 214, 153, 0.24), transparent 20%),
    linear-gradient(180deg, #f2f7fa 0%, #e9f0f4 48%, #edf3f7 100%);
  position: relative;
  overflow: hidden;
}

.ambient {
  position: absolute;
  border-radius: 999rpx;
  filter: blur(18rpx);
  opacity: 0.72;
}

.ambient-left {
  width: 220rpx;
  height: 220rpx;
  left: -60rpx;
  top: 220rpx;
  background: rgba(128, 203, 255, 0.26);
}

.ambient-right {
  width: 260rpx;
  height: 260rpx;
  right: -80rpx;
  top: 120rpx;
  background: rgba(169, 220, 255, 0.3);
}

.shell {
  position: relative;
  z-index: 1;
  min-height: 100vh;
  padding: calc(var(--status-bar-height) + 44rpx) 42rpx 52rpx;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
}

.hero {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}

.logo-wrap {
  width: 156rpx;
  height: 156rpx;
  padding: 12rpx;
  border-radius: 40rpx;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.58), rgba(255, 255, 255, 0.16));
  box-shadow:
    0 24rpx 60rpx rgba(72, 139, 195, 0.16),
    inset 0 2rpx 0 rgba(255, 255, 255, 0.7);
  box-sizing: border-box;
}

.logo-core {
  width: 100%;
  height: 100%;
  border-radius: 30rpx;
  background:
    linear-gradient(145deg, rgba(214, 241, 255, 0.95), rgba(126, 201, 239, 0.96)),
    linear-gradient(180deg, rgba(255, 255, 255, 0.4), transparent);
  box-shadow:
    inset 0 12rpx 24rpx rgba(255, 255, 255, 0.24),
    0 18rpx 40rpx rgba(73, 154, 208, 0.24);
}

.eyebrow {
  margin-top: 30rpx;
  font-size: 18rpx;
  line-height: 1;
  letter-spacing: 4rpx;
  color: #6d88a0;
}

.app-name {
  margin-top: 18rpx;
  font-size: 56rpx;
  line-height: 1.08;
  font-weight: 700;
  color: var(--text);
}

.app-slogan {
  margin-top: 16rpx;
  max-width: 540rpx;
  font-size: 26rpx;
  line-height: 1.55;
  color: var(--muted);
}

.login-card {
  margin-top: 54rpx;
  padding: 34rpx 30rpx 30rpx;
  border-radius: 34rpx;
  background: var(--card);
  border: 1rpx solid rgba(255, 255, 255, 0.65);
  box-shadow:
    0 24rpx 60rpx rgba(84, 125, 152, 0.14),
    inset 0 1rpx 0 rgba(255, 255, 255, 0.75);
  backdrop-filter: blur(18rpx);
}

.card-head {
  margin-bottom: 26rpx;
}

.card-title {
  display: block;
  font-size: 34rpx;
  line-height: 1.1;
  font-weight: 700;
  color: var(--text);
}

.card-subtitle {
  display: block;
  margin-top: 10rpx;
  font-size: 24rpx;
  line-height: 1.4;
  color: var(--muted);
}

.input-group {
  display: flex;
  flex-direction: column;
  gap: 22rpx;
}

.input-item {
  display: flex;
  align-items: center;
  min-height: 100rpx;
  padding: 0 28rpx;
  border-radius: 22rpx;
  background: rgba(242, 246, 250, 0.96);
  border: 2rpx solid transparent;
  box-shadow: inset 0 1rpx 0 rgba(255, 255, 255, 0.8);
  transition: all 0.2s ease;
}

.input-item.active {
  background: #ffffff;
  border-color: rgba(18, 115, 234, 0.22);
  box-shadow:
    0 10rpx 26rpx rgba(18, 115, 234, 0.08),
    inset 0 1rpx 0 rgba(255, 255, 255, 0.92);
}

.input-label {
  width: 118rpx;
  font-size: 30rpx;
  font-weight: 600;
  color: #233549;
  line-height: 1;
}

.input-field {
  flex: 1;
  height: 100%;
  font-size: 30rpx;
  color: #233549;
  padding: 0;
}

.input-placeholder {
  color: #afbac7;
}

.password-toggle {
  width: 48rpx;
  height: 48rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.toggle-icon {
  width: 38rpx;
  height: 38rpx;
  opacity: 0.56;
}

.form-options {
  margin-top: 26rpx;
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
  border-radius: 10rpx;
  border: 2rpx solid #d0d9e3;
  background: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.checkbox.checked {
  background: var(--accent);
  border-color: var(--accent);
  box-shadow: 0 8rpx 18rpx rgba(18, 115, 234, 0.22);
}

.check-icon {
  width: 22rpx;
  height: 22rpx;
}

.checkbox.small {
  width: 28rpx;
  height: 28rpx;
  border-radius: 8rpx;
}

.check-icon.small {
  width: 16rpx;
  height: 16rpx;
}

.option-text,
.forgot-link {
  font-size: 25rpx;
  line-height: 1;
}

.option-text {
  color: #62758a;
}

.forgot-link {
  color: var(--accent);
  font-weight: 500;
}

.login-btn {
  margin-top: 36rpx;
  height: 98rpx;
  border-radius: 999rpx;
  background: linear-gradient(135deg, var(--accent) 0%, var(--accent-deep) 100%);
  box-shadow: 0 18rpx 32rpx rgba(18, 115, 234, 0.26);
  display: flex;
  align-items: center;
  justify-content: center;
}

.login-btn:active {
  transform: translateY(2rpx) scale(0.99);
  box-shadow: 0 10rpx 22rpx rgba(18, 115, 234, 0.22);
}

.login-btn-text {
  font-size: 34rpx;
  line-height: 1;
  font-weight: 700;
  color: #ffffff;
  letter-spacing: 2rpx;
}

.register-row {
  margin-top: 28rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10rpx;
}

.register-hint,
.register-link {
  font-size: 26rpx;
  line-height: 1;
}

.register-hint {
  color: #6e7f93;
}

.register-link {
  color: var(--accent);
  font-weight: 600;
}

.agreement-row {
  margin-top: 34rpx;
  padding: 0 18rpx;
  display: flex;
  align-items: flex-start;
  gap: 12rpx;
}

.agreement-check {
  padding-top: 4rpx;
}

.agreement-text {
  flex: 1;
  font-size: 22rpx;
  line-height: 1.7;
  color: #7c8b9c;
}

.link {
  color: var(--accent);
  font-weight: 600;
}
</style>

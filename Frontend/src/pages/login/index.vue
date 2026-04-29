<template>
  <view class="page">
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
            class="input-field"
            type="number"
            placeholder="请输入手机号"
            placeholder-class="input-placeholder"
            v-model="loginForm.phone"
            @focus="activeInput = 'phone'"
            @blur="activeInput = ''"
          />
        </view>

        <view class="input-item" :class="{ active: activeInput === 'password' }">
          <text class="input-label">密码</text>
          <input
            class="input-field"
            :password="!showPassword"
            placeholder="请输入密码"
            placeholder-class="input-placeholder"
            v-model="loginForm.password"
            @focus="activeInput = 'password'"
            @blur="activeInput = ''"
          />
          <view class="password-toggle" @click="showPassword = !showPassword">
            <image class="toggle-icon" :src="showPassword ? '/static/icons/eye-off.svg' : '/static/icons/eye.svg'" mode="aspectFit" />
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

    <view class="divider">
      <view class="divider-line"></view>
      <text class="divider-text">其他登录方式</text>
      <view class="divider-line"></view>
    </view>

    <view class="third-party">
      <view class="third-btn">
        <image class="third-icon" src="/static/icons/wechat.svg" mode="aspectFit" />
        <text class="third-text">微信</text>
      </view>
      <view class="third-btn">
        <image class="third-icon" src="/static/icons/apple.svg" mode="aspectFit" />
        <text class="third-text">Apple</text>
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
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'

const activeInput = ref('')
const showPassword = ref(false)
const rememberMe = ref(false)
const agreedToTerms = ref(true)

const loginForm = reactive({
  phone: '',
  password: ''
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
  // TODO: 调用登录接口
  uni.showToast({ title: '登录成功', icon: 'success' })
  setTimeout(() => {
    uni.switchTab({ url: '/pages/index/index' })
  }, 1000)
}

function switchToRegister() {
  uni.navigateTo({ url: '/pages/login/register' })
}

function openUrl(type: string) {
  // TODO: 打开协议页面
  console.log('open url:', type)
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #e7edf1;
  padding: calc(var(--status-bar-height) + 60rpx) 45rpx 60rpx;
  box-sizing: border-box;
}

.login-header {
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
  color: #000;
  line-height: 1;
}

.app-slogan {
  margin-top: 14rpx;
  font-size: 28rpx;
  color: #666;
  line-height: 1;
}

.login-form {
  margin-top: 80rpx;
  background: #ffffff;
  border-radius: 37rpx;
  padding: 40rpx 36rpx;
  box-shadow: 0 8rpx 32rpx rgba(0, 0, 0, 0.08);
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
  background: #f5f7fa;
  border-radius: 20rpx;
  border: 2rpx solid transparent;
  transition: all 0.2s ease;
}

.input-item.active {
  background: #ffffff;
  border-color: #007aff;
  box-shadow: 0 4rpx 16rpx rgba(0, 122, 255, 0.1);
}

.input-label {
  width: 112rpx;
  font-size: 30rpx;
  font-weight: 500;
  color: #333;
  line-height: 1;
}

.input-field {
  flex: 1;
  height: 100%;
  font-size: 30rpx;
  color: #333;
  padding: 0;
}

.input-placeholder {
  color: #b0b0b0;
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
  border: 2rpx solid #d0d0d0;
  background: #ffffff;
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
  color: #666;
  line-height: 1;
}

.forgot-link {
  font-size: 26rpx;
  color: #007aff;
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
  color: #666;
  line-height: 1;
}

.register-link {
  font-size: 26rpx;
  color: #007aff;
  font-weight: 500;
  line-height: 1;
}

.divider {
  margin-top: 60rpx;
  display: flex;
  align-items: center;
  gap: 24rpx;
}

.divider-line {
  flex: 1;
  height: 1rpx;
  background: #d0d0d0;
}

.divider-text {
  font-size: 24rpx;
  color: #999;
  line-height: 1;
}

.third-party {
  margin-top: 40rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 60rpx;
}

.third-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12rpx;
}

.third-icon {
  width: 80rpx;
  height: 80rpx;
  border-radius: 50%;
  background: #f5f5f5;
  padding: 16rpx;
  box-sizing: border-box;
}

.third-text {
  font-size: 24rpx;
  color: #666;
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
  color: #999;
  line-height: 1.5;
}

.link {
  color: #007aff;
}
</style>

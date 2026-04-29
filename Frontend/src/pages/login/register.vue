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

        <view class="input-item" :class="{ active: activeInput === 'code' }">
          <text class="input-label">验证码</text>
          <input
            class="input-field"
            type="number"
            placeholder="请输入验证码"
            placeholder-class="input-placeholder"
            v-model="registerForm.code"
            @focus="activeInput = 'code'"
            @blur="activeInput = ''"
          />
          <view class="code-btn" @click="sendCode" v-if="!counting">
            <text class="code-text">获取验证码</text>
          </view>
          <view class="code-btn disabled" v-else>
            <text class="code-text">{{ countDown }}s</text>
          </view>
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

        <view class="input-item" :class="{ active: activeInput === 'nickname' }">
          <text class="input-label">昵称</text>
          <input
            class="input-field"
            placeholder="请输入昵称"
            placeholder-class="input-placeholder"
            v-model="registerForm.nickname"
            @focus="activeInput = 'nickname'"
            @blur="activeInput = ''"
          />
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
          和
          <text class="link" @click.stop="openUrl('privacy')">《隐私政策》</text>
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
import { ref, reactive } from 'vue'

const activeInput = ref('')
const showPassword = ref(false)
const agreedToTerms = ref(true)
const counting = ref(false)
const countDown = ref(60)

const registerForm = reactive({
  phone: '',
  code: '',
  password: '',
  nickname: ''
})

function goBack() {
  uni.navigateBack()
}

function sendCode() {
  if (!registerForm.phone) {
    uni.showToast({ title: '请输入手机号', icon: 'none' })
    return
  }
  counting.value = true
  countDown.value = 60
  const timer = setInterval(() => {
    countDown.value--
    if (countDown.value <= 0) {
      counting.value = false
      clearInterval(timer)
    }
  }, 1000)
  // TODO: 调用发送验证码接口
  uni.showToast({ title: '验证码已发送', icon: 'success' })
}

function handleRegister() {
  if (!registerForm.phone) {
    uni.showToast({ title: '请输入手机号', icon: 'none' })
    return
  }
  if (!registerForm.code) {
    uni.showToast({ title: '请输入验证码', icon: 'none' })
    return
  }
  if (!registerForm.password) {
    uni.showToast({ title: '请设置密码', icon: 'none' })
    return
  }
  if (!registerForm.nickname) {
    uni.showToast({ title: '请输入昵称', icon: 'none' })
    return
  }
  if (!agreedToTerms.value) {
    uni.showToast({ title: '请同意用户协议', icon: 'none' })
    return
  }
  // TODO: 调用注册接口
  uni.showToast({ title: '注册成功', icon: 'success' })
  setTimeout(() => {
    uni.navigateBack()
  }, 1000)
}

function openUrl(type: string) {
  console.log('open url:', type)
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #e7edf1;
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
  border-left: 4rpx solid #333;
  border-bottom: 4rpx solid #333;
  transform: rotate(45deg);
}

.page-title {
  font-size: 34rpx;
  font-weight: 600;
  color: #000;
  line-height: 1;
}

.placeholder {
  width: 60rpx;
}

.register-form {
  margin-top: 40rpx;
  background: #ffffff;
  border-radius: 37rpx 37rpx 0 0;
  padding: 48rpx 45rpx 60rpx;
  box-shadow: 0 -8rpx 32rpx rgba(0, 0, 0, 0.08);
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
  color: #000;
  line-height: 1.2;
}

.title-sub {
  display: block;
  margin-top: 12rpx;
  font-size: 28rpx;
  color: #666;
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

.code-btn {
  padding: 12rpx 20rpx;
  background: #007aff;
  border-radius: 16rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.code-btn.disabled {
  background: #d0d0d0;
}

.code-text {
  font-size: 22rpx;
  font-weight: 500;
  color: #ffffff;
  line-height: 1;
  white-space: nowrap;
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

.agreement-text {
  flex: 1;
  font-size: 22rpx;
  color: #999;
  line-height: 1.5;
}

.link {
  color: #007aff;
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
  color: #666;
  line-height: 1;
}

.login-link {
  font-size: 26rpx;
  color: #007aff;
  font-weight: 500;
  line-height: 1;
}
</style>

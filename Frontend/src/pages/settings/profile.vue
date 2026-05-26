<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { onLoad, onShow } from '@dcloudio/uni-app'

import AppAvatarBadge from '../../components/common/AppAvatarBadge.vue'
import {
  changePassword,
  deleteAccount,
  fetchCurrentUser,
  getCurrentUserFromStorage,
  parseApiDateTime,
  type AuthUserInfo,
  updateProfile,
} from '../../utils/auth-api'
import { clearPostLoginDestination, getCurrentPageUrl, openLoginPage } from '../../utils/auth-navigation'

const currentUser = ref<AuthUserInfo | null>(getCurrentUserFromStorage())
const loadingUser = ref(false)
const profileSubmitting = ref(false)
const passwordSubmitting = ref(false)
const accountDeleting = ref(false)
const scrollTargetId = ref('profile-section')

const profileForm = reactive({
  nickname: '',
  phone: '',
})

const passwordForm = reactive({
  currentPassword: '',
  newPassword: '',
  confirmPassword: '',
})

const deleteForm = reactive({
  password: '',
})

const displayName = computed(() => currentUser.value?.nickname?.trim() || '旅行者')
const avatarText = computed(() => displayName.value.slice(0, 1).toUpperCase() || '旅')
const tagList = computed(() => currentUser.value?.tag ?? [])
const hasProfileChanges = computed(() => {
  const nickname = profileForm.nickname.trim()
  const phone = profileForm.phone.trim()
  return nickname !== (currentUser.value?.nickname ?? '') || phone !== (currentUser.value?.phone ?? '')
})
const lastLoginText = computed(() => {
  const value = currentUser.value?.lastLoginAt
  if (!value) {
    return '首次登录'
  }

  const time = parseApiDateTime(value)
  if (Number.isNaN(time)) {
    return value
  }

  const diffHours = Math.floor((Date.now() - time) / (1000 * 60 * 60))
  if (diffHours < 1) {
    return '刚刚登录'
  }
  if (diffHours < 24) {
    return `${diffHours} 小时前登录`
  }

  const diffDays = Math.floor(diffHours / 24)
  return `${diffDays} 天前登录`
})

function hydrateProfileForm(userInfo: AuthUserInfo | null) {
  profileForm.nickname = userInfo?.nickname ?? ''
  profileForm.phone = userInfo?.phone ?? ''
}

function resetPasswordForm() {
  passwordForm.currentPassword = ''
  passwordForm.newPassword = ''
  passwordForm.confirmPassword = ''
}

function resetDeleteForm() {
  deleteForm.password = ''
}

function goBack() {
  if (getCurrentPages().length > 1) {
    uni.navigateBack()
    return
  }

  uni.redirectTo({ url: '/pages/settings/index' })
}

function goToInterestTags() {
  uni.navigateTo({ url: '/pages/profile/interest-tags' })
}

function focusSection(section?: string) {
  if (section === 'security') {
    scrollTargetId.value = 'security-section'
    return
  }
  if (section === 'danger') {
    scrollTargetId.value = 'danger-section'
    return
  }
  scrollTargetId.value = 'profile-section'
}

function redirectToLogin() {
  openLoginPage({
    redirectUrl: getCurrentPageUrl(),
    mode: 'reLaunch',
  })
}

function handleAuthFailure(message: string): boolean {
  if (message !== '请先登录') {
    return false
  }

  redirectToLogin()
  return true
}

function validateProfileForm(): string {
  const nickname = profileForm.nickname.trim()
  const phone = profileForm.phone.trim()

  if (!nickname) {
    return '请输入昵称'
  }
  if (!/^\d{11}$/.test(phone)) {
    return '请输入 11 位手机号'
  }

  return ''
}

function validatePasswordForm(): string {
  if (!passwordForm.currentPassword) {
    return '请输入当前密码'
  }
  if (passwordForm.newPassword.length < 6) {
    return '新密码至少 6 位'
  }
  if (passwordForm.newPassword !== passwordForm.confirmPassword) {
    return '两次输入的新密码不一致'
  }
  if (passwordForm.currentPassword === passwordForm.newPassword) {
    return '新密码不能与当前密码相同'
  }

  return ''
}

async function loadCurrentUser() {
  if (loadingUser.value) {
    return
  }
  if (!currentUser.value) {
    redirectToLogin()
    return
  }

  loadingUser.value = true
  try {
    const userInfo = await fetchCurrentUser()
    currentUser.value = userInfo
    hydrateProfileForm(userInfo)
  } catch (error) {
    const message = error instanceof Error ? error.message : '获取用户信息失败'
    if (handleAuthFailure(message)) {
      return
    }
    uni.showToast({ title: message, icon: 'none' })
  } finally {
    loadingUser.value = false
  }
}

async function handleProfileSubmit() {
  if (profileSubmitting.value) {
    return
  }

  const validationMessage = validateProfileForm()
  if (validationMessage) {
    uni.showToast({ title: validationMessage, icon: 'none' })
    return
  }
  if (!hasProfileChanges.value) {
    uni.showToast({ title: '资料没有变化', icon: 'none' })
    return
  }

  profileSubmitting.value = true
  try {
    const userInfo = await updateProfile({
      nickname: profileForm.nickname.trim(),
      phone: profileForm.phone.trim(),
    })
    currentUser.value = userInfo
    hydrateProfileForm(userInfo)
    uni.showToast({ title: '个人资料已更新', icon: 'none' })
  } catch (error) {
    const message = error instanceof Error ? error.message : '更新个人资料失败'
    if (handleAuthFailure(message)) {
      return
    }
    uni.showToast({ title: message, icon: 'none' })
  } finally {
    profileSubmitting.value = false
  }
}

async function handlePasswordSubmit() {
  if (passwordSubmitting.value) {
    return
  }

  const validationMessage = validatePasswordForm()
  if (validationMessage) {
    uni.showToast({ title: validationMessage, icon: 'none' })
    return
  }

  passwordSubmitting.value = true
  try {
    await changePassword({
      currentPassword: passwordForm.currentPassword,
      newPassword: passwordForm.newPassword,
    })
    resetPasswordForm()
    uni.showToast({ title: '密码修改成功', icon: 'none' })
  } catch (error) {
    const message = error instanceof Error ? error.message : '修改密码失败'
    if (handleAuthFailure(message)) {
      return
    }
    uni.showToast({ title: message, icon: 'none' })
  } finally {
    passwordSubmitting.value = false
  }
}

function confirmDeleteAccount(): Promise<boolean> {
  return new Promise((resolve) => {
    uni.showModal({
      title: '确认注销账号',
      content: '注销后将永久删除你的账号与关联数据，且无法恢复。确定继续吗？',
      confirmText: '确认注销',
      confirmColor: '#d93025',
      success: (res) => resolve(Boolean(res.confirm)),
      fail: () => resolve(false),
    })
  })
}

async function handleDeleteAccount() {
  if (accountDeleting.value) {
    return
  }
  if (!deleteForm.password) {
    uni.showToast({ title: '请输入登录密码以确认注销', icon: 'none' })
    return
  }

  const confirmed = await confirmDeleteAccount()
  if (!confirmed) {
    return
  }

  accountDeleting.value = true
  uni.showLoading({ title: '正在注销' })
  try {
    await deleteAccount(deleteForm.password)
    clearPostLoginDestination()
    resetDeleteForm()
    uni.hideLoading()
    uni.reLaunch({ url: '/pages/login/index' })
  } catch (error) {
    uni.hideLoading()
    const message = error instanceof Error ? error.message : '注销账号失败'
    if (handleAuthFailure(message)) {
      return
    }
    uni.showToast({ title: message, icon: 'none' })
  } finally {
    accountDeleting.value = false
  }
}

hydrateProfileForm(currentUser.value)

onLoad((options) => {
  focusSection(typeof options?.section === 'string' ? options.section : undefined)
})

onShow(() => {
  loadCurrentUser()
})
</script>

<template>
  <view class="page">
    <view class="page-header">
      <view class="back-btn" @click="goBack">
        <view class="back-arrow"></view>
      </view>
      <text class="page-title">个人资料</text>
      <view class="placeholder"></view>
    </view>

    <scroll-view scroll-y show-scrollbar="false" class="page-scroll" :scroll-into-view="scrollTargetId">
      <view class="content">
        <view class="hero-card" id="profile-section">
          <AppAvatarBadge :text="avatarText" :size="92" :font-size="38" :core-inset="8" />
          <view class="hero-copy">
            <text class="hero-name">{{ displayName }}</text>
            <text class="hero-phone">{{ currentUser?.phone || '未绑定手机号' }}</text>
            <text class="hero-meta">{{ lastLoginText }}</text>
          </view>
        </view>

        <view class="section-card">
          <view class="section-header">
            <view>
              <text class="section-title">基本资料</text>
              <text class="section-subtitle">昵称和手机号会直接写入当前账号，不会退出登录。</text>
            </view>
            <view class="state-badge" :class="{ pending: loadingUser }">
              <text class="state-badge-text">{{ loadingUser ? '同步中' : '已连接' }}</text>
            </view>
          </view>

          <view class="field-group">
            <text class="field-label">昵称</text>
            <input
              v-model.trim="profileForm.nickname"
              class="field-input"
              type="text"
              maxlength="16"
              placeholder="请输入昵称"
              placeholder-class="field-placeholder"
            />
          </view>

          <view class="field-group">
            <text class="field-label">手机号</text>
            <input
              v-model.trim="profileForm.phone"
              class="field-input"
              type="number"
              maxlength="11"
              placeholder="请输入 11 位手机号"
              placeholder-class="field-placeholder"
            />
          </view>

          <view class="tags-panel">
            <view class="tags-copy">
              <text class="field-label">兴趣标签</text>
              <text class="tags-subtitle">标签仍在独立页面维护，这里展示当前已保存结果。</text>
            </view>
            <view class="tags-action" @click="goToInterestTags">
              <text class="tags-action-text">管理标签</text>
            </view>
          </view>

          <view v-if="tagList.length" class="tag-list">
            <view v-for="(tag, index) in tagList" :key="`${tag}-${index}`" class="tag-chip">
              <text class="tag-chip-text">{{ tag }}</text>
            </view>
          </view>
          <text v-else class="empty-text">暂未设置兴趣标签</text>

          <view
            class="primary-btn"
            :class="{ disabled: profileSubmitting || !hasProfileChanges }"
            @click="handleProfileSubmit"
          >
            <text class="primary-btn-text">{{ profileSubmitting ? '保存中...' : '保存个人资料' }}</text>
          </view>
        </view>

        <view class="section-card" id="security-section">
          <view class="section-header">
            <view>
              <text class="section-title">账号安全</text>
              <text class="section-subtitle">修改密码后当前会话继续有效，除非你主动退出登录或注销账号。</text>
            </view>
          </view>

          <view class="field-group">
            <text class="field-label">当前密码</text>
            <input
              v-model="passwordForm.currentPassword"
              class="field-input"
              password
              maxlength="32"
              placeholder="请输入当前密码"
              placeholder-class="field-placeholder"
            />
          </view>

          <view class="field-group">
            <text class="field-label">新密码</text>
            <input
              v-model="passwordForm.newPassword"
              class="field-input"
              password
              maxlength="32"
              placeholder="请输入至少 6 位的新密码"
              placeholder-class="field-placeholder"
            />
          </view>

          <view class="field-group">
            <text class="field-label">确认新密码</text>
            <input
              v-model="passwordForm.confirmPassword"
              class="field-input"
              password
              maxlength="32"
              placeholder="请再次输入新密码"
              placeholder-class="field-placeholder"
            />
          </view>

          <view class="primary-btn" :class="{ disabled: passwordSubmitting }" @click="handlePasswordSubmit">
            <text class="primary-btn-text">{{ passwordSubmitting ? '提交中...' : '修改密码' }}</text>
          </view>
        </view>

        <view class="section-card danger-card" id="danger-section">
          <view class="section-header">
            <view>
              <text class="section-title danger-title">危险操作</text>
              <text class="section-subtitle">输入登录密码并确认后，系统会真实删除账号与数据。</text>
            </view>
          </view>

          <view class="field-group">
            <text class="field-label">登录密码</text>
            <input
              v-model="deleteForm.password"
              class="field-input danger-input"
              password
              maxlength="32"
              placeholder="请输入登录密码以确认注销"
              placeholder-class="field-placeholder"
            />
          </view>

          <view class="danger-btn" :class="{ disabled: accountDeleting }" @click="handleDeleteAccount">
            <text class="danger-btn-text">{{ accountDeleting ? '注销中...' : '注销账号' }}</text>
          </view>
        </view>

        <view class="bottom-space"></view>
      </view>
    </scroll-view>
  </view>
</template>

<style scoped>
.page {
  height: 100vh;
  background:
    linear-gradient(180deg, var(--app-page-grad-top) 0%, var(--app-page-grad-bottom) 100%);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: calc(88rpx + env(safe-area-inset-top));
  padding: env(safe-area-inset-top) 32rpx 0;
  background: var(--app-surface);
  box-sizing: border-box;
  backdrop-filter: blur(10rpx);
  position: sticky;
  top: 0;
  z-index: 10;
}

.back-btn,
.placeholder {
  width: 60rpx;
  height: 60rpx;
}

.back-btn {
  display: flex;
  align-items: center;
  justify-content: center;
}

.back-arrow {
  width: 20rpx;
  height: 20rpx;
  border-left: 4rpx solid var(--app-text);
  border-bottom: 4rpx solid var(--app-text);
  transform: rotate(45deg);
}

.page-title {
  font-size: 34rpx;
  line-height: 1;
  color: var(--app-text);
  font-family: "STZhongsong", "Songti SC", serif;
}

.page-scroll {
  flex: 1;
  min-height: 0;
}

.content {
  padding: 24rpx;
  display: flex;
  flex-direction: column;
  gap: 18rpx;
}

.hero-card,
.section-card {
  background: var(--app-surface);
  border-radius: 28rpx;
  border: 2rpx solid var(--app-border);
  box-shadow: 0 18rpx 40rpx rgba(37, 69, 99, 0.08);
}

.hero-card {
  padding: 28rpx;
  display: flex;
  align-items: center;
  gap: 20rpx;
}

.hero-copy {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.hero-name {
  font-size: 38rpx;
  line-height: 1.2;
  color: var(--app-text);
  font-family: "STZhongsong", "Songti SC", serif;
}

.hero-phone,
.hero-meta {
  font-size: 24rpx;
  line-height: 1.4;
  color: var(--app-text-muted);
}

.section-card {
  padding: 26rpx 24rpx 24rpx;
}

.section-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16rpx;
}

.section-title {
  display: block;
  font-size: 30rpx;
  line-height: 1.2;
  color: var(--app-text);
  font-family: "STZhongsong", "Songti SC", serif;
}

.section-subtitle {
  display: block;
  margin-top: 10rpx;
  font-size: 22rpx;
  line-height: 1.5;
  color: var(--app-text-muted);
}

.state-badge {
  flex-shrink: 0;
  padding: 10rpx 18rpx;
  border-radius: 999rpx;
  background: var(--app-primary-soft);
}

.state-badge.pending {
  background: rgba(244, 169, 64, 0.14);
}

.state-badge-text {
  font-size: 22rpx;
  line-height: 1;
  color: var(--app-primary-soft-strong);
}

.field-group {
  margin-top: 22rpx;
}

.field-label {
  display: block;
  margin-bottom: 12rpx;
  font-size: 24rpx;
  line-height: 1;
  color: var(--app-text);
}

.field-input {
  width: 100%;
  height: 88rpx;
  padding: 0 24rpx;
  box-sizing: border-box;
  border-radius: 22rpx;
  background: var(--app-surface-soft);
  border: 2rpx solid var(--app-input-border);
  font-size: 28rpx;
  color: var(--app-text);
}

.field-placeholder {
  color: var(--app-text-soft);
}

.tags-panel {
  margin-top: 22rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
}

.tags-copy {
  min-width: 0;
  flex: 1;
}

.tags-subtitle {
  display: block;
  margin-top: 10rpx;
  font-size: 22rpx;
  line-height: 1.5;
  color: var(--app-text-muted);
}

.tags-action {
  flex-shrink: 0;
  padding: 12rpx 20rpx;
  border-radius: 999rpx;
  background: var(--app-primary-soft);
}

.tags-action-text {
  font-size: 22rpx;
  line-height: 1;
  color: var(--app-primary-soft-strong);
}

.tag-list {
  margin-top: 18rpx;
  display: flex;
  flex-wrap: wrap;
  gap: 12rpx;
}

.tag-chip {
  padding: 12rpx 18rpx;
  border-radius: 999rpx;
  background: var(--app-primary-soft);
  border: 2rpx solid rgba(54, 129, 204, 0.16);
}

.tag-chip-text {
  font-size: 22rpx;
  line-height: 1;
  color: var(--app-primary-soft-strong);
}

.empty-text {
  display: block;
  margin-top: 18rpx;
  font-size: 22rpx;
  line-height: 1.5;
  color: var(--app-text-muted);
}

.primary-btn,
.danger-btn {
  margin-top: 24rpx;
  height: 88rpx;
  border-radius: 22rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.primary-btn {
  background: linear-gradient(135deg, var(--app-primary) 0%, var(--app-primary-strong) 100%);
}

.primary-btn.disabled,
.danger-btn.disabled {
  opacity: 0.55;
}

.primary-btn-text,
.danger-btn-text {
  font-size: 28rpx;
  line-height: 1;
  color: #ffffff;
}

.danger-card {
  border-color: rgba(217, 48, 37, 0.12);
}

.danger-title {
  color: var(--app-danger-strong);
}

.danger-input {
  border-color: rgba(217, 48, 37, 0.18);
  background: var(--app-danger-soft);
}

.danger-btn {
  background: linear-gradient(135deg, var(--app-danger) 0%, var(--app-danger-strong) 100%);
}

.bottom-space {
  height: calc(12rpx + env(safe-area-inset-bottom));
}
</style>

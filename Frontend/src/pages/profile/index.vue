<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'

import {
  addCheckIn,
  clearAuthSession,
  fetchCurrentUser,
  getCurrentUserFromStorage,
  removeCheckIn,
  type AuthUserInfo,
} from '../../utils/auth-api'
import { getAllSpots, resolveCurrentSpotByLocation, type SpotItem } from '../../utils/spot-api'

const MAX_INTEREST_TAGS = 8
const MAX_CHECKIN_TAGS = 6

interface CheckInItem {
  id: number
  name: string
}

const canGoBack = computed(() => {
  const pages = getCurrentPages()
  return pages.length > 1
})

const currentUser = ref<AuthUserInfo | null>(getCurrentUserFromStorage())
const allSpots = ref<SpotItem[]>([])
const isCheckInSubmitting = ref(false)
const deletingSpotId = ref<number | null>(null)

const displayName = computed(() => currentUser.value?.nickname || '未登录用户')
const displayPhone = computed(() => {
  const phone = currentUser.value?.phone || ''
  const normalizedPhone = phone.trim()
  if (/^\d{11}$/.test(normalizedPhone)) {
    return normalizedPhone.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2')
  }
  return normalizedPhone || '-'
})
const userMonogram = computed(() => {
  const name = displayName.value.trim()
  if (!name || name === '未登录用户') {
    return '旅'
  }
  return name.slice(0, 1).toUpperCase()
})
const interestTags = computed(() => currentUser.value?.tag ?? [])
const visibleInterestTags = computed(() => {
  if (interestTags.value.length > MAX_INTEREST_TAGS) {
    return interestTags.value.slice(0, MAX_INTEREST_TAGS - 1)
  }
  return interestTags.value.slice(0, MAX_INTEREST_TAGS)
})
const remainingInterestCount = computed(() => Math.max(interestTags.value.length - visibleInterestTags.value.length, 0))
const spotNameMap = computed(() => new Map(allSpots.value.map((spot) => [spot.id, spot.name])))
const checkinItems = computed<CheckInItem[]>(() =>
  (currentUser.value?.visitedSpots ?? []).map((id) => ({
    id,
    name: spotNameMap.value.get(id) ?? `景点 #${id}`,
  })),
)
const visibleCheckinItems = computed(() => checkinItems.value.slice(0, MAX_CHECKIN_TAGS))
const remainingCheckinCount = computed(() => Math.max(checkinItems.value.length - visibleCheckinItems.value.length, 0))
const interestCountText = computed(() => String(interestTags.value.length).padStart(2, '0'))
const visitedCountText = computed(() => String(checkinItems.value.length).padStart(2, '0'))
const lastLoginText = computed(() => {
  const lastLoginAt = currentUser.value?.lastLoginAt
  if (!lastLoginAt) {
    return '首次'
  }

  const lastLoginTime = Date.parse(lastLoginAt)
  if (Number.isNaN(lastLoginTime)) {
    return '近期'
  }

  const diffHours = Math.floor((Date.now() - lastLoginTime) / (1000 * 60 * 60))
  if (diffHours < 1) {
    return '刚刚'
  }
  if (diffHours < 24) {
    return `${diffHours}h`
  }

  const diffDays = Math.floor(diffHours / 24)
  if (diffDays < 30) {
    return `${diffDays}天`
  }
  return '常驻'
})

function goBack() {
  if (canGoBack.value) {
    uni.navigateBack()
    return
  }

  uni.switchTab({ url: '/pages/index/index' })
}

function goToSettings() {
  uni.navigateTo({ url: '/pages/settings/index' })
}

function goToInterestTags() {
  uni.navigateTo({ url: '/pages/profile/interest-tags' })
}

function goToHome() {
  uni.switchTab({ url: '/pages/index/index' })
}

function confirmDeleteCheckIn(item: CheckInItem): Promise<boolean> {
  return new Promise((resolve) => {
    uni.showModal({
      title: '删除打卡',
      content: `确认删除 ${item.name} 的打卡记录吗？`,
      confirmText: '删除',
      success: (res) => resolve(Boolean(res.confirm)),
      fail: () => resolve(false),
    })
  })
}

async function handleCheckIn() {
  if (isCheckInSubmitting.value) {
    return
  }

  isCheckInSubmitting.value = true
  uni.showLoading({ title: '打卡中' })

  try {
    const { latitude, longitude } = await resolveCurrentSpotByLocation()
    const result = await addCheckIn(latitude, longitude)
    currentUser.value = result.userInfo
    uni.hideLoading()
    uni.showToast({
      title: result.alreadyCheckedIn ? `已打卡 ${result.spotName}` : `打卡成功 ${result.spotName}`,
      icon: 'none',
    })
  } catch (error) {
    uni.hideLoading()
    const message = error instanceof Error ? error.message : '打卡失败'
    if (message === '请先登录') {
      clearAuthSession()
      uni.reLaunch({ url: '/pages/login/index' })
      return
    }
    uni.showToast({ title: message, icon: 'none' })
  } finally {
    isCheckInSubmitting.value = false
  }
}

async function handleDeleteCheckIn(item: CheckInItem) {
  if (deletingSpotId.value !== null) {
    return
  }

  const confirmed = await confirmDeleteCheckIn(item)
  if (!confirmed) {
    return
  }

  deletingSpotId.value = item.id
  uni.showLoading({ title: '删除中' })

  try {
    const result = await removeCheckIn(item.id)
    currentUser.value = result.userInfo
    uni.hideLoading()
    uni.showToast({
      title: result.removed ? `已删除 ${item.name}` : `${item.name} 已不在列表中`,
      icon: 'none',
    })
  } catch (error) {
    uni.hideLoading()
    const message = error instanceof Error ? error.message : '删除打卡记录失败'
    if (message === '请先登录') {
      clearAuthSession()
      uni.reLaunch({ url: '/pages/login/index' })
      return
    }
    uni.showToast({ title: message, icon: 'none' })
  } finally {
    deletingSpotId.value = null
  }
}

async function loadSpotNames() {
  try {
    allSpots.value = await getAllSpots()
  } catch {
    allSpots.value = []
  }
}

onMounted(() => {
  loadSpotNames()
})

onShow(async () => {
  if (!currentUser.value) {
    uni.reLaunch({ url: '/pages/login/index' })
    return
  }

  try {
    currentUser.value = await fetchCurrentUser()
  } catch {
    clearAuthSession()
    uni.reLaunch({ url: '/pages/login/index' })
  }
})
</script>

<template>
  <view class="page">
    <view class="page-glow page-glow-left"></view>
    <view class="page-glow page-glow-right"></view>
    <view class="page-grid"></view>

    <view class="page-header">
      <view class="header-icon-btn" @click="goBack">
        <view class="back-arrow"></view>
      </view>

      <view class="header-title-wrap">
        <text class="header-eyebrow">Traveler Profile</text>
        <text class="page-title">我的</text>
      </view>

      <view class="header-icon-btn settings-btn" @click="goToSettings">
        <image class="settings-icon" src="/static/icons/settings.svg" mode="aspectFit" />
      </view>
    </view>

    <view class="content-body">
      <view class="hero-card card-enter">
        <view class="hero-main">
          <view class="avatar-shell">
            <view class="avatar-ring"></view>
            <view class="avatar-core">
              <text class="avatar-text">{{ userMonogram }}</text>
            </view>
          </view>

          <view class="hero-copy">
            <text class="hero-badge">旅途档案</text>
            <text class="hero-name">{{ displayName }}</text>
            <text class="hero-account">账号 {{ displayPhone }}</text>
          </view>
        </view>

        <view class="hero-meta hero-meta-action" @click="goToHome">
          <text class="hero-meta-label">今日状态</text>
          <text class="hero-meta-value">准备出发</text>
        </view>
      </view>

      <view class="summary-grid card-enter delay-1">
        <view class="summary-item">
          <text class="summary-value">{{ interestCountText }}</text>
          <text class="summary-label">兴趣标签</text>
        </view>
        <view class="summary-divider"></view>
        <view class="summary-item">
          <text class="summary-value">{{ visitedCountText }}</text>
          <text class="summary-label">打卡足迹</text>
        </view>
        <view class="summary-divider"></view>
        <view class="summary-item">
          <text class="summary-value">{{ lastLoginText }}</text>
          <text class="summary-label">最近登录</text>
        </view>
      </view>

      <view class="panel interest-panel card-enter delay-2">
        <view class="panel-header">
          <view>
            <text class="panel-title">我的兴趣</text>
            <text class="panel-subtitle">把偏好留给系统，让路线更懂你。</text>
          </view>
          <view class="panel-action" @click="goToInterestTags">
            <text class="panel-action-text">管理</text>
          </view>
        </view>

        <view v-if="visibleInterestTags.length" class="chip-group">
          <view v-for="(item, index) in visibleInterestTags" :key="`interest-${index}`" class="tag-chip interest-chip">
            <text class="tag-text">{{ item }}</text>
          </view>
          <view v-if="remainingInterestCount" class="tag-chip more-chip">
            <text class="tag-text">+{{ remainingInterestCount }}</text>
          </view>
        </view>
        <text v-else class="empty-text">暂未设置兴趣标签</text>
      </view>

      <view class="panel checkin-panel card-enter delay-3">
        <view class="panel-header">
          <view>
            <text class="panel-title">打卡足迹</text>
            <text class="panel-subtitle">展示最近打卡过的景点，更多记录已归档。</text>
          </view>
          <view class="count-badge checkin-button" :class="{ 'checkin-button-disabled': isCheckInSubmitting }" @click="handleCheckIn">
            <text class="count-badge-text">{{ isCheckInSubmitting ? '打卡中...' : '打卡' }}</text>
          </view>
        </view>

        <view v-if="visibleCheckinItems.length" class="checkin-grid">
          <view v-for="item in visibleCheckinItems" :key="`checkin-${item.id}`" class="checkin-tile">
            <text class="checkin-name">{{ item.name }}</text>
            <view
              class="checkin-delete"
              :class="{ 'checkin-delete-disabled': deletingSpotId === item.id }"
              @click.stop="handleDeleteCheckIn(item)"
            >
              <text class="checkin-delete-text">×</text>
            </view>
          </view>
          <view v-if="remainingCheckinCount" class="checkin-tile checkin-tile-more">
            <text class="checkin-name">+{{ remainingCheckinCount }} 更多</text>
          </view>
        </view>
        <text v-else class="empty-text">还没有打卡记录</text>
      </view>

      <view class="bottom-note card-enter delay-3">
        <text class="bottom-note-text">账号、隐私和通知设置可在右上角继续管理。</text>
      </view>

      <view class="content-bottom-space"></view>
    </view>
  </view>
</template>

<style scoped>
.page {
  --page-bg-top: #eef6fb;
  --page-bg-bottom: #dbe8f6;
  --panel-bg: rgba(255, 255, 255, 0.7);
  --panel-border: rgba(255, 255, 255, 0.82);
  --panel-shadow: 0 18rpx 48rpx rgba(58, 94, 135, 0.12);
  --ink-strong: #0f2239;
  --ink-muted: #6e7f96;
  --brand: #3f7db4;
  --brand-soft: #d9edff;
  --accent: #f4b960;
  position: relative;
  height: 100vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  background:
    linear-gradient(180deg, var(--page-bg-top) 0%, #e9f3fb 30%, var(--page-bg-bottom) 100%);
  color: var(--ink-strong);
}

.page-glow {
  position: absolute;
  border-radius: 999rpx;
  filter: blur(18rpx);
  opacity: 0.7;
  pointer-events: none;
}

.page-glow-left {
  top: 110rpx;
  left: -110rpx;
  width: 300rpx;
  height: 300rpx;
  background: radial-gradient(circle, rgba(129, 194, 255, 0.45) 0%, rgba(129, 194, 255, 0) 72%);
}

.page-glow-right {
  top: 260rpx;
  right: -120rpx;
  width: 320rpx;
  height: 320rpx;
  background: radial-gradient(circle, rgba(255, 204, 135, 0.34) 0%, rgba(255, 204, 135, 0) 72%);
}

.page-grid {
  position: absolute;
  inset: 0;
  opacity: 0.23;
  background-image:
    linear-gradient(rgba(104, 146, 187, 0.08) 2rpx, transparent 2rpx),
    linear-gradient(90deg, rgba(104, 146, 187, 0.08) 2rpx, transparent 2rpx);
  background-size: 44rpx 44rpx;
  mask-image: linear-gradient(180deg, rgba(0, 0, 0, 0.2) 0%, rgba(0, 0, 0, 0) 100%);
  pointer-events: none;
}

.page-header {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: calc(16rpx + env(safe-area-inset-top)) 32rpx 8rpx;
  background: transparent;
}

.header-title-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4rpx;
}

.header-eyebrow {
  font-size: 18rpx;
  letter-spacing: 6rpx;
  text-transform: uppercase;
  color: rgba(63, 125, 180, 0.72);
}

.page-title {
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 36rpx;
  line-height: 1;
  color: var(--ink-strong);
}

.header-icon-btn {
  width: 68rpx;
  height: 68rpx;
  border-radius: 22rpx;
}

.header-icon-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.58);
  border: 2rpx solid rgba(255, 255, 255, 0.82);
  box-shadow: 0 10rpx 28rpx rgba(88, 127, 170, 0.1);
}

.settings-btn {
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.82) 0%, rgba(226, 240, 251, 0.82) 100%);
}

.back-arrow {
  width: 18rpx;
  height: 18rpx;
  border-left: 4rpx solid var(--ink-strong);
  border-bottom: 4rpx solid var(--ink-strong);
  transform: rotate(45deg);
}

.settings-icon {
  width: 34rpx;
  height: 34rpx;
  opacity: 0.72;
}

.content-body {
  position: relative;
  z-index: 1;
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  gap: 20rpx;
  padding: 12rpx 28rpx 0;
}

.hero-card,
.summary-grid,
.panel,
.bottom-note {
  position: relative;
  overflow: hidden;
  border: 2rpx solid var(--panel-border);
  background: var(--panel-bg);
  box-shadow: var(--panel-shadow);
}

.hero-card::after,
.panel::after {
  content: '';
  position: absolute;
  top: -60rpx;
  right: -40rpx;
  width: 220rpx;
  height: 220rpx;
  border-radius: 999rpx;
  background: radial-gradient(circle, rgba(255, 255, 255, 0.42) 0%, rgba(255, 255, 255, 0) 72%);
  pointer-events: none;
}

.hero-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 208rpx;
  padding: 28rpx;
  border-radius: 36rpx;
  background:
    linear-gradient(135deg, rgba(255, 255, 255, 0.92) 0%, rgba(223, 239, 252, 0.78) 100%);
}

.hero-main {
  display: flex;
  align-items: center;
  gap: 24rpx;
}

.avatar-shell {
  position: relative;
  width: 124rpx;
  height: 124rpx;
  flex-shrink: 0;
}

.avatar-ring {
  position: absolute;
  inset: 0;
  border-radius: 32rpx;
  background: linear-gradient(145deg, rgba(103, 182, 255, 0.55) 0%, rgba(82, 134, 196, 0.18) 100%);
  transform: rotate(12deg);
}

.avatar-core {
  position: absolute;
  inset: 10rpx;
  border-radius: 28rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background:
    radial-gradient(circle at 30% 30%, #fbfdff 0%, #9dd7ff 42%, #4b8bc8 100%);
  box-shadow:
    inset 0 10rpx 18rpx rgba(255, 255, 255, 0.32),
    0 10rpx 24rpx rgba(74, 123, 177, 0.26);
}

.avatar-text {
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 54rpx;
  color: #ffffff;
  text-shadow: 0 6rpx 12rpx rgba(34, 72, 118, 0.28);
}

.hero-copy {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.hero-badge {
  align-self: flex-start;
  padding: 8rpx 16rpx;
  border-radius: 999rpx;
  font-size: 18rpx;
  color: #81551a;
  background: rgba(244, 185, 96, 0.2);
}

.hero-name {
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 44rpx;
  line-height: 1.15;
  color: var(--ink-strong);
}

.hero-account {
  font-size: 24rpx;
  line-height: 1.2;
  letter-spacing: 2rpx;
  color: var(--ink-muted);
}

.hero-meta {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  justify-content: flex-end;
  gap: 8rpx;
  margin-left: 16rpx;
}

.hero-meta-action:active {
  opacity: 0.88;
}

.hero-meta-label {
  font-size: 20rpx;
  color: rgba(110, 127, 150, 0.92);
}

.hero-meta-value {
  padding: 14rpx 22rpx;
  border-radius: 24rpx 24rpx 8rpx 24rpx;
  background: linear-gradient(135deg, #3c78ae 0%, #244b73 100%);
  font-size: 24rpx;
  color: #ffffff;
}

.summary-grid {
  display: grid;
  grid-template-columns: 1fr 2rpx 1fr 2rpx 1fr;
  align-items: center;
  min-height: 126rpx;
  padding: 0 12rpx;
  border-radius: 30rpx;
}

.summary-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
}

.summary-value {
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 34rpx;
  color: var(--ink-strong);
}

.summary-label {
  font-size: 22rpx;
  color: var(--ink-muted);
}

.summary-divider {
  width: 2rpx;
  height: 58rpx;
  background: linear-gradient(180deg, rgba(63, 125, 180, 0) 0%, rgba(63, 125, 180, 0.3) 50%, rgba(63, 125, 180, 0) 100%);
}

.panel {
  border-radius: 32rpx;
  padding: 28rpx;
}

.interest-panel {
  min-height: 248rpx;
}

.checkin-panel {
  flex: 1;
  min-height: 0;
}

.panel-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20rpx;
}

.panel-title {
  display: block;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 32rpx;
  line-height: 1.15;
  color: var(--ink-strong);
}

.panel-subtitle {
  display: block;
  margin-top: 10rpx;
  font-size: 22rpx;
  line-height: 1.45;
  color: rgba(110, 127, 150, 0.92);
}

.panel-action {
  padding: 10rpx 18rpx;
  border-radius: 999rpx;
  background: rgba(63, 125, 180, 0.1);
}

.panel-action-text,
.count-badge-text {
  font-size: 22rpx;
  color: var(--brand);
}

.count-badge {
  padding: 10rpx 16rpx;
  border-radius: 999rpx;
  background: rgba(63, 125, 180, 0.1);
}

.checkin-button {
  min-width: 132rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2rpx solid rgba(63, 125, 180, 0.18);
}

.checkin-button-disabled {
  opacity: 0.7;
}

.chip-group {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14rpx;
  margin-top: 22rpx;
}

.tag-chip {
  min-width: 0;
  width: 100%;
  padding: 14rpx 12rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.86);
  border: 2rpx solid rgba(122, 181, 235, 0.52);
  box-sizing: border-box;
}

.interest-chip {
  box-shadow: inset 0 0 0 2rpx rgba(255, 255, 255, 0.45);
}

.more-chip {
  background: rgba(63, 125, 180, 0.12);
  border-color: rgba(63, 125, 180, 0.18);
}

.tag-text {
  display: block;
  font-size: 24rpx;
  line-height: 1.2;
  text-align: center;
  color: #5c7695;
}

.checkin-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16rpx;
  margin-top: 22rpx;
}

.checkin-tile {
  min-width: 0;
  min-height: 0;
  padding: 12rpx 20rpx 12rpx 24rpx;
  border-radius: 24rpx;
  display: flex;
  flex-direction: row;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16rpx;
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.94) 0%, rgba(234, 244, 252, 0.92) 100%);
  border: 2rpx solid rgba(132, 187, 238, 0.38);
}

.checkin-tile .checkin-delete {
  align-self: center;
}

.checkin-tile-more {
  padding: 12rpx 20rpx;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, rgba(63, 125, 180, 0.14) 0%, rgba(255, 255, 255, 0.86) 100%);
}

.checkin-tile-more .checkin-name {
  text-align: center;
}

.checkin-name {
  flex: 1;
  font-size: 24rpx;
  line-height: 1.35;
  text-align: left;
  white-space: normal;
  overflow: visible;
  text-overflow: clip;
  word-break: break-all;
  color: #536f90;
}

.checkin-delete {
  width: 40rpx;
  height: 40rpx;
  flex-shrink: 0;
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(63, 125, 180, 0.1);
  border: 2rpx solid rgba(63, 125, 180, 0.14);
}

.checkin-delete-disabled {
  opacity: 0.45;
}

.checkin-delete-text {
  font-size: 24rpx;
  line-height: 1;
  color: var(--brand);
}

.empty-text {
  display: block;
  margin-top: 22rpx;
  font-size: 24rpx;
  line-height: 1.4;
  color: rgba(110, 127, 150, 0.92);
}

.bottom-note {
  padding: 18rpx 24rpx;
  border-radius: 24rpx;
  background: rgba(255, 255, 255, 0.5);
}

.bottom-note-text {
  font-size: 22rpx;
  line-height: 1.45;
  color: rgba(78, 96, 118, 0.82);
}

.content-bottom-space {
  height: calc(14rpx + env(safe-area-inset-bottom));
}

.card-enter {
  animation: card-rise 0.68s cubic-bezier(0.2, 0.8, 0.2, 1) both;
}

.delay-1 {
  animation-delay: 0.05s;
}

.delay-2 {
  animation-delay: 0.1s;
}

.delay-3 {
  animation-delay: 0.15s;
}

@keyframes card-rise {
  0% {
    opacity: 0;
    transform: translateY(24rpx) scale(0.98);
  }

  100% {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}
</style>

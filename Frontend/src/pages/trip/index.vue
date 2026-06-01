<script setup lang="ts">
import { computed, ref, shallowRef } from 'vue'
import { onShow } from '@dcloudio/uni-app'

import AppAvatarBadge from '../../components/common/AppAvatarBadge.vue'
import AppBottomTabBar from '../../components/common/AppBottomTabBar.vue'
import { fetchMyTrips, type TripSummary } from '../../utils/trip-api'
import { ensureAuthenticated } from '../../utils/auth-api'
import { getCurrentPageUrl, openLoginPage } from '../../utils/auth-navigation'

type FilterKey = 'all' | 'planned' | 'active' | 'completed'

interface TabItem {
  key: string
  text: string
  icon: string
  iconActive: string
  active: boolean
  path: string
}

const trips = ref<TripSummary[]>([])
const loading = shallowRef(false)
const filterKey = shallowRef<FilterKey>('all')

const tabs: TabItem[] = [
  { key: 'home', text: '首页', icon: '/static/icons/home.svg', iconActive: '/static/icons/home-active.svg', active: false, path: '/pages/index/index' },
  { key: 'nav', text: '导航', icon: '/static/icons/nav.svg', iconActive: '/static/icons/nav-active.svg', active: false, path: '/pages/navigation/outdoor' },
  { key: 'trip', text: '行程', icon: '/static/icons/trip.svg', iconActive: '/static/icons/trip-active.svg', active: true, path: '/pages/trip/index' },
  { key: 'discovery', text: '发现', icon: '/static/icons/location.svg', iconActive: '/static/icons/location-active.svg', active: false, path: '/pages/diary/index' },
]

const filters: { key: FilterKey; label: string }[] = [
  { key: 'all', label: '全部' },
  { key: 'planned', label: '计划中' },
  { key: 'active', label: '进行中' },
  { key: 'completed', label: '已完成' },
]

const filteredTrips = computed(() => {
  if (filterKey.value === 'all') {
    return trips.value
  }
  return trips.value.filter((trip) => trip.status === filterKey.value)
})

function statusLabel(status: TripSummary['status']) {
  if (status === 'active') return '进行中'
  if (status === 'completed') return '已完成'
  return '计划中'
}

function statusThemeClass(status: TripSummary['status']) {
  if (status === 'active') return 'status-theme-active'
  if (status === 'completed') return 'status-theme-completed'
  return 'status-theme-planned'
}

function formatDistance(distance: number | null) {
  if (typeof distance !== 'number') return '未计算距离'
  if (distance >= 1000) return `${(distance / 1000).toFixed(1)} km`
  return `${distance} m`
}

function formatDuration(duration: number | null) {
  if (typeof duration !== 'number') return '未计算时间'
  if (duration < 60) return '<1 分钟'
  return `${Math.round(duration / 60)} 分钟`
}

function redirectToLogin() {
  uni.showToast({ title: '请先登录', icon: 'none' })
  setTimeout(() => {
    openLoginPage({
      redirectUrl: getCurrentPageUrl(),
      mode: 'reLaunch',
    })
  }, 180)
}

async function loadTrips() {
  try {
    loading.value = true
    await ensureAuthenticated()
    const tripPage = await fetchMyTrips(1, 30)
    trips.value = tripPage.items
  } catch (error) {
    if (error instanceof Error && error.message.includes('登录')) {
      redirectToLogin()
      return
    }
    uni.showToast({ title: error instanceof Error ? error.message : '行程加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function goCreateTrip() {
  uni.navigateTo({ url: '/pages/trip/create' })
}

function goAiCreateTrip() {
  uni.navigateTo({ url: '/pages/assistant/chat' })
}

function goDetail(item: TripSummary) {
  uni.navigateTo({ url: `/pages/trip/detail?tripId=${item.id}` })
}

function switchTab(path: string) {
  if (path === '/pages/trip/index') return
  uni.switchTab({ url: path })
}

function handleTabSelect(key: string) {
  const target = tabs.find((tab) => tab.key === key)
  if (!target) {
    return
  }
  switchTab(target.path)
}

onShow(() => {
  void loadTrips()
})
</script>

<template>
  <view class="page">
    <view class="page-glow page-glow-left"></view>
    <view class="page-glow page-glow-right"></view>
    <view class="page-grid"></view>

    <scroll-view show-scrollbar="false" scroll-y class="content-scroll">
      <view class="scroll-inner">
        <view class="hero-shell">
          <view class="top-row">
            <view class="page-title">
              <text class="eyebrow-text">TRIP PLANNER</text>
              <text class="title-text">我的行程</text>
            </view>
            <view class="avatar" @click="uni.navigateTo({ url: '/pages/profile/index' })">
              <AppAvatarBadge text="旅" :size="92" :font-size="42" :core-inset="8" />
            </view>
          </view>

          <view class="hero-card create-entry-card">
            <view class="hero-card-glow"></view>
            <view class="create-entry-copy">
              <text class="create-kicker">NEW ROUTE</text>
              <text class="quick-title">创建新行程</text>
            </view>
            <view class="create-actions">
              <view class="quick-action quick-action-secondary" @click="goCreateTrip">
                <text class="quick-action-text">手动创建</text>
              </view>
              <view class="quick-action" @click="goAiCreateTrip">
                <text class="quick-action-text">AI创建</text>
              </view>
            </view>
          </view>
        </view>

        <view class="filter-panel">
          <view class="filter-row">
            <view
              v-for="item in filters"
              :key="item.key"
              class="filter-chip"
              :class="{ 'filter-chip-active': filterKey === item.key }"
              @click="filterKey = item.key"
            >
              <text class="filter-text" :class="{ 'filter-text-active': filterKey === item.key }">{{ item.label }}</text>
            </view>
          </view>
        </view>

        <view class="trip-list">
          <view v-if="loading" class="empty-card">
            <text class="empty-title">行程加载中</text>
          </view>

          <view v-else-if="!filteredTrips.length" class="empty-card">
            <text class="empty-title">还没有行程</text>
            <text class="empty-desc">点击上方入口创建一个新的多景点行程</text>
          </view>

          <view
            class="trip-card"
            :class="statusThemeClass(item.status)"
            v-for="item in filteredTrips"
            :key="item.id"
            @click="goDetail(item)"
          >
            <view class="trip-card-topline"></view>
            <view class="card-main">
              <view class="card-head">
                <view class="trip-heading">
                  <text class="trip-title">{{ item.title }}</text>
                </view>
                <text class="status-pill" :class="statusThemeClass(item.status)">{{ statusLabel(item.status) }}</text>
              </view>
              <view class="metric-row">
                <view class="metric-chip">
                  <text class="metric-label">打卡</text>
                  <text class="metric-text">{{ item.checkedInCount }}/{{ item.stopCount }}</text>
                </view>
                <view class="metric-chip">
                  <text class="metric-label">距离</text>
                  <text class="metric-text">{{ formatDistance(item.totalDistance) }}</text>
                </view>
                <view class="metric-chip">
                  <text class="metric-label">时长</text>
                  <text class="metric-text">{{ formatDuration(item.totalDuration) }}</text>
                </view>
              </view>
            </view>
            <view class="detail-arrow-shell">
              <text class="detail-arrow">›</text>
            </view>
          </view>
        </view>

        <view class="bottom-space"></view>
      </view>
    </scroll-view>

    <AppBottomTabBar
      active-key="trip"
      :items="tabs.map((tab) => ({ key: tab.key, label: tab.text, icon: tab.icon, activeIcon: tab.iconActive }))"
      @select="handleTabSelect"
    />
  </view>
</template>

<style scoped>
.page {
  position: relative;
  height: 100vh;
  overflow: hidden;
  background:
    radial-gradient(circle at top left, rgba(150, 211, 255, 0.32), transparent 32%),
    radial-gradient(circle at top right, rgba(186, 225, 255, 0.35), transparent 28%),
    linear-gradient(180deg, var(--app-page-grad-top) 0%, var(--app-page-bg) 38%, var(--app-page-grad-bottom) 100%);
}

.page-glow {
  position: absolute;
  z-index: 0;
  width: 320rpx;
  height: 320rpx;
  border-radius: 50%;
  filter: blur(8rpx);
  opacity: 0.42;
}

.page-glow-left {
  top: 88rpx;
  left: -120rpx;
  background: radial-gradient(circle, var(--trip-page-left-glow) 0%, rgba(125, 199, 255, 0) 72%);
}

.page-glow-right {
  top: 34rpx;
  right: -90rpx;
  background: radial-gradient(circle, var(--trip-page-right-glow) 0%, rgba(191, 231, 255, 0) 74%);
}

.page-grid {
  position: absolute;
  inset: 0;
  z-index: 0;
  opacity: 0.14;
  background-image:
    linear-gradient(var(--trip-grid-line) 1px, transparent 1px),
    linear-gradient(90deg, var(--trip-grid-line) 1px, transparent 1px);
  background-size: 40rpx 40rpx;
  mask-image: linear-gradient(180deg, rgba(0, 0, 0, 0.35), transparent 78%);
}

.content-scroll {
  height: 100%;
  position: relative;
  z-index: 1;
}

.scroll-inner {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
}

.hero-shell {
  margin: calc(var(--status-bar-height) + 24rpx) 30rpx 0;
  padding: 18rpx 18rpx 0;
  border-radius: 36rpx;
  background: var(--trip-shell-bg);
  box-shadow: var(--trip-shell-shadow);
}

.top-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.page-title {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
  padding-left: 8rpx;
}

.eyebrow-text {
  font-size: 20rpx;
  letter-spacing: 6rpx;
  color: var(--app-text-soft);
}

.title-text {
  font-size: 54rpx;
  line-height: 1.05;
  font-weight: 700;
  color: var(--app-text);
}

.subtitle-text {
  max-width: 440rpx;
  font-size: 24rpx;
  line-height: 1.6;
  color: var(--app-text-muted);
}

.avatar {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.hero-card,
.filter-panel,
.empty-card,
.trip-card {
  position: relative;
  overflow: hidden;
  border-radius: 30rpx;
  background: var(--trip-card-bg);
  box-shadow: var(--trip-card-shadow);
}

.hero-card {
  margin-top: 26rpx;
  padding: 30rpx;
}

.hero-card-glow {
  position: absolute;
  right: -40rpx;
  top: -36rpx;
  width: 180rpx;
  height: 180rpx;
  border-radius: 50%;
  background: var(--trip-create-glow-bg);
  opacity: var(--trip-create-glow-opacity);
}

.create-entry-card {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 30rpx;
  padding-bottom: 38rpx;
}

.create-entry-copy {
  position: relative;
  z-index: 1;
  flex: 1;
  min-width: 0;
}

.create-kicker {
  display: inline-flex;
  padding: 8rpx 14rpx;
  border-radius: 999rpx;
  background: var(--app-warning-soft);
  color: var(--app-warning);
  font-size: 20rpx;
  font-weight: 700;
  letter-spacing: 2rpx;
}

.quick-title {
  display: block;
  margin-top: 18rpx;
  font-size: 38rpx;
  font-weight: 700;
  color: var(--app-text);
}

.create-actions {
  position: relative;
  z-index: 1;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  align-items: stretch;
  gap: 14rpx;
  padding-top: 4rpx;
}

.quick-action {
  min-width: 164rpx;
  height: 68rpx;
  padding: 0 22rpx;
  border-radius: 22rpx;
  background: linear-gradient(135deg, #1f7bff 0%, #0068f7 100%);
  box-shadow: 0 12rpx 24rpx rgba(0, 104, 247, 0.24);
  display: flex;
  align-items: center;
  justify-content: center;
}

.quick-action-secondary {
  background: var(--trip-secondary-btn-bg);
  border: 1rpx solid var(--app-border);
  box-shadow: var(--trip-secondary-btn-shadow);
}

.quick-action-text {
  font-size: 25rpx;
  font-weight: 700;
  color: #ffffff;
}

.quick-action-secondary .quick-action-text {
  color: var(--app-text-muted);
}

.filter-panel {
  margin: 24rpx 30rpx 0;
  padding: 16rpx;
}

.filter-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.filter-chip {
  flex: 1;
  height: 68rpx;
  padding: 0 12rpx;
  border-radius: 999rpx;
  background: var(--trip-filter-chip-bg);
  border: 1rpx solid var(--trip-filter-chip-border);
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
}

.filter-chip + .filter-chip {
  margin-left: 14rpx;
}

.filter-chip-active {
  background: linear-gradient(135deg, #0c76ff 0%, #0c67e7 100%);
  border-color: transparent;
  box-shadow: 0 10rpx 20rpx rgba(12, 118, 255, 0.18);
}

.filter-text {
  font-size: 25rpx;
  font-weight: 600;
  color: var(--app-text-muted);
}

.filter-text-active {
  color: #ffffff;
}

.trip-list {
  margin: 24rpx 30rpx 0;
  display: flex;
  flex-direction: column;
  gap: 24rpx;
}

.empty-card {
  padding: 68rpx 32rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12rpx;
}

.empty-title {
  font-size: 30rpx;
  font-weight: 700;
  color: var(--app-text);
}

.empty-desc {
  font-size: 24rpx;
  color: var(--app-text-muted);
}

.trip-card {
  min-height: 192rpx;
  padding: 24rpx;
  display: flex;
  align-items: center;
  gap: 18rpx;
}

.trip-card-topline {
  position: absolute;
  left: 26rpx;
  right: 26rpx;
  top: 0;
  height: 10rpx;
  border-radius: 0 0 999rpx 999rpx;
  background: linear-gradient(90deg, rgba(109, 189, 255, 0.9), rgba(197, 231, 255, 0.68));
}

.card-main {
  position: relative;
  z-index: 1;
  flex: 1;
  min-width: 0;
}

.card-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 18rpx;
}

.trip-heading {
  flex: 1;
  min-width: 0;
}

.trip-title {
  display: block;
  font-size: 36rpx;
  font-weight: 700;
  color: var(--app-text);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.trip-subtitle {
  display: block;
  margin-top: 8rpx;
  font-size: 22rpx;
  color: var(--app-text-muted);
}

.status-pill {
  padding: 10rpx 18rpx;
  border-radius: 999rpx;
  font-size: 22rpx;
  font-weight: 700;
  flex-shrink: 0;
}

.metric-row {
  margin-top: 18rpx;
  display: flex;
  align-items: center;
  gap: 12rpx;
  flex-wrap: wrap;
}

.metric-chip {
  min-width: 0;
  padding: 12rpx 14rpx;
  border-radius: 20rpx;
  background: var(--app-surface-elevated);
  border: 1rpx solid var(--app-border);
  display: flex;
  align-items: baseline;
  gap: 10rpx;
}

.metric-label {
  font-size: 20rpx;
  color: var(--app-text-soft);
}

.metric-text {
  font-size: 23rpx;
  color: var(--app-primary-strong);
  white-space: nowrap;
  font-weight: 600;
}

.detail-arrow-shell {
  position: relative;
  z-index: 1;
  width: 72rpx;
  height: 72rpx;
  border-radius: 50%;
  background: var(--app-surface-elevated);
  border: 1rpx solid var(--app-border);
  display: flex;
  align-items: center;
  justify-content: center;
}

.detail-arrow {
  margin-left: 4rpx;
  font-size: 42rpx;
  color: var(--app-text-soft);
  line-height: 1;
}

.status-theme-planned .trip-card-topline {
  background: linear-gradient(90deg, rgba(113, 194, 255, 0.92), rgba(210, 238, 255, 0.72));
}

.status-theme-active .trip-card-topline {
  background: linear-gradient(90deg, rgba(255, 175, 92, 0.95), rgba(255, 228, 179, 0.74));
}

.status-theme-completed .trip-card-topline {
  background: linear-gradient(90deg, rgba(92, 191, 156, 0.95), rgba(197, 244, 224, 0.72));
}

.status-pill.status-theme-planned {
  background: var(--app-primary-soft);
  color: var(--app-primary);
}

.status-pill.status-theme-active {
  background: var(--app-warning-soft);
  color: var(--app-warning);
}

.status-pill.status-theme-completed {
  background: var(--app-success-soft);
  color: var(--app-success);
}

.bottom-space {
  height: calc(190rpx + env(safe-area-inset-bottom));
}
</style>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'

import { getAppSettings, getThemeLabel, setAppTheme, type AppTheme } from '../../utils/app-settings'

interface ThemeOption {
  value: AppTheme
  title: string
  description: string
}

const options: ThemeOption[] = [
  { value: 'system', title: '跟随系统', description: '默认跟随设备当前外观。' },
  { value: 'light', title: '浅色模式', description: '保持明亮、清爽的阅读体验。' },
  { value: 'dark', title: '深色模式', description: '适合夜间浏览，降低刺眼感。' },
]

const selectedTheme = ref<AppTheme>(getAppSettings().theme)
const currentLabel = computed(() => getThemeLabel(selectedTheme.value))

function goBack() {
  if (getCurrentPages().length > 1) {
    uni.navigateBack()
    return
  }

  uni.redirectTo({ url: '/pages/settings/index' })
}

function syncTheme() {
  selectedTheme.value = getAppSettings().theme
}

function handleSelect(theme: AppTheme) {
  if (selectedTheme.value === theme) {
    return
  }

  selectedTheme.value = setAppTheme(theme).theme
  uni.showToast({ title: `已切换为${getThemeLabel(selectedTheme.value)}`, icon: 'none' })
}

onShow(() => {
  syncTheme()
})
</script>

<template>
  <view class="page">
    <view class="page-header">
      <view class="back-btn" @click="goBack">
        <view class="back-arrow"></view>
      </view>
      <text class="page-title">主题</text>
      <view class="placeholder"></view>
    </view>

    <view class="hero-card">
      <text class="hero-title">当前主题：{{ currentLabel }}</text>
      <text class="hero-subtitle">主题设置会真实保存在本机，下次打开应用仍会保留。</text>
    </view>

    <view class="option-list">
      <view
        v-for="item in options"
        :key="item.value"
        class="option-card"
        :class="{ active: selectedTheme === item.value }"
        @click="handleSelect(item.value)"
      >
        <view class="option-copy">
          <text class="option-title">{{ item.title }}</text>
          <text class="option-description">{{ item.description }}</text>
        </view>
        <view class="option-indicator" :class="{ active: selectedTheme === item.value }"></view>
      </view>
    </view>
  </view>
</template>

<style scoped>
.page {
  min-height: 100vh;
  background: var(--app-page-bg);
  padding: 0 24rpx 32rpx;
  box-sizing: border-box;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: calc(88rpx + env(safe-area-inset-top));
  padding-top: env(safe-area-inset-top);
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
  color: var(--app-text);
  line-height: 1;
  font-family: "STZhongsong", "Songti SC", serif;
}

.hero-card,
.option-card {
  background: var(--app-surface);
  border-radius: 28rpx;
  border: 2rpx solid var(--app-border);
  box-shadow: 0 18rpx 40rpx rgba(37, 69, 99, 0.08);
}

.hero-card {
  padding: 28rpx;
}

.hero-title {
  display: block;
  font-size: 32rpx;
  line-height: 1.2;
  color: var(--app-text);
  font-family: "STZhongsong", "Songti SC", serif;
}

.hero-subtitle {
  display: block;
  margin-top: 12rpx;
  font-size: 24rpx;
  line-height: 1.5;
  color: var(--app-text-muted);
}

.option-list {
  margin-top: 18rpx;
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.option-card {
  padding: 24rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
}

.option-card.active {
  border-color: rgba(61, 127, 192, 0.3);
}

.option-copy {
  min-width: 0;
  flex: 1;
}

.option-title {
  display: block;
  font-size: 28rpx;
  line-height: 1.2;
  color: var(--app-text);
}

.option-description {
  display: block;
  margin-top: 8rpx;
  font-size: 22rpx;
  line-height: 1.5;
  color: var(--app-text-muted);
}

.option-indicator {
  width: 34rpx;
  height: 34rpx;
  border-radius: 999rpx;
  border: 4rpx solid var(--app-input-border);
  box-sizing: border-box;
}

.option-indicator.active {
  border-color: var(--app-primary);
  background: radial-gradient(circle, var(--app-primary) 0%, var(--app-primary) 46%, transparent 48%);
}
</style>

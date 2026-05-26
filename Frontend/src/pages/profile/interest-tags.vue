<script setup lang="ts">
import { computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'

import { clearAuthSession } from '../../utils/auth-api'
import { getCurrentPageUrl, openLoginPage } from '../../utils/auth-navigation'
import { useInterestTagsEditor } from '../../composables/useInterestTagsEditor'

const {
  currentUser,
  hasChanges,
  isSelected,
  resetSelection,
  save,
  saving,
  selectedCountText,
  syncFromStorage,
  tagCandidates,
  toggleTag,
} = useInterestTagsEditor()

const canGoBack = computed(() => getCurrentPages().length > 1)
const hasSelectedTags = computed(() => Boolean(currentUser.value?.tag.length))
const saveButtonText = computed(() => (saving.value ? '保存中...' : '保存修改'))

function goBack() {
  if (canGoBack.value) {
    uni.navigateBack()
    return
  }
  uni.redirectTo({ url: '/pages/profile/index' })
}

function ensureLoggedIn(): void {
  syncFromStorage()
  if (!currentUser.value) {
    openLoginPage({
      redirectUrl: getCurrentPageUrl(),
      mode: 'reLaunch',
    })
  }
}

async function handleSave() {
  if (!hasChanges.value || saving.value) {
    return
  }
  try {
    await save()
    uni.showToast({ title: '兴趣标签已更新', icon: 'success' })
    setTimeout(() => {
      goBack()
    }, 250)
  } catch (error) {
    const message = error instanceof Error ? error.message : '保存失败'
    if (message === '请先登录') {
      clearAuthSession()
      openLoginPage({
        redirectUrl: getCurrentPageUrl(),
        mode: 'reLaunch',
      })
      return
    }
    uni.showToast({ title: message, icon: 'none' })
  }
}

onShow(() => {
  ensureLoggedIn()
})
</script>

<template>
  <view class="page">
    <view class="page-orb page-orb-left"></view>
    <view class="page-orb page-orb-right"></view>
    <view class="page-wave"></view>

    <view class="page-header">
      <view class="header-icon-btn" @click="goBack">
        <view class="back-arrow"></view>
      </view>

      <view class="header-copy">
        <text class="header-kicker">Tag Curation</text>
        <text class="header-title">兴趣管理</text>
      </view>

      <view class="header-count-badge">
        <text class="header-count-text">{{ selectedCountText }}</text>
      </view>
    </view>

    <scroll-view show-scrollbar="false" class="page-body" scroll-y>
      <view class="hero-card">
        <text class="hero-badge">偏好画像</text>
        <text class="hero-title">选择让系统更懂你的旅行标签</text>
        <text class="hero-desc">已选标签会影响推荐内容、路线排序和个人页兴趣展示。再次点击标签可取消选择。</text>
      </view>

      <view class="panel">
        <view class="panel-header">
          <view class="panel-copy">
            <text class="panel-title">全部候选标签</text>
            <text class="panel-subtitle">可多选，不限组合，建议保留最真实的偏好。</text>
          </view>
          <view class="panel-side-note">
            <text class="panel-side-note-text">{{ hasSelectedTags ? '可继续调整' : '尚未设置' }}</text>
          </view>
        </view>

        <view class="chip-grid">
          <view
            v-for="tag in tagCandidates"
            :key="tag"
            class="tag-pill"
            :class="{ 'tag-pill-active': isSelected(tag) }"
            @click="toggleTag(tag)"
          >
            <text class="tag-pill-text">{{ tag }}</text>
          </view>
        </view>
      </view>

      <view class="panel panel-compact">
        <view class="summary-row">
          <view class="summary-copy">
            <text class="summary-title">当前操作</text>
            <text class="summary-desc">{{ hasChanges ? '你有未保存的标签修改' : '当前选择与已保存状态一致' }}</text>
          </view>
          <view class="summary-state" :class="{ 'summary-state-active': hasChanges }">
            <text class="summary-state-text">{{ hasChanges ? '待保存' : '已同步' }}</text>
          </view>
        </view>
      </view>

      <view class="bottom-space"></view>
    </scroll-view>

    <view class="bottom-bar">
      <view class="ghost-btn" :class="{ 'ghost-btn-disabled': saving }" @click="resetSelection">
        <text class="ghost-btn-text">重置</text>
      </view>
      <view class="primary-btn" :class="{ 'primary-btn-disabled': !hasChanges || saving }" @click="handleSave">
        <text class="primary-btn-text">{{ saveButtonText }}</text>
      </view>
    </view>
  </view>
</template>

<style scoped>
.page {
  --bg-top: var(--app-page-grad-top);
  --bg-bottom: var(--app-page-grad-bottom);
  --surface: var(--app-surface);
  --surface-border: var(--app-border);
  --ink-strong: var(--app-text);
  --ink-soft: var(--app-text-muted);
  --brand: var(--app-primary);
  --brand-deep: var(--app-primary-strong);
  --brand-soft: var(--app-primary-soft);
  --accent: var(--app-warning);
  position: relative;
  min-height: 100vh;
  background:
    radial-gradient(circle at top left, rgba(245, 192, 113, 0.38) 0%, rgba(245, 192, 113, 0) 34%),
    linear-gradient(180deg, var(--bg-top) 0%, var(--bg-bottom) 100%);
  color: var(--ink-strong);
  overflow: hidden;
}

.page-orb,
.page-wave {
  pointer-events: none;
  position: absolute;
}

.page-orb {
  border-radius: 999rpx;
  filter: blur(16rpx);
  opacity: 0.82;
}

.page-orb-left {
  top: 180rpx;
  left: -120rpx;
  width: 300rpx;
  height: 300rpx;
  background: radial-gradient(circle, rgba(81, 161, 224, 0.36) 0%, rgba(81, 161, 224, 0) 72%);
}

.page-orb-right {
  top: 120rpx;
  right: -100rpx;
  width: 260rpx;
  height: 260rpx;
  background: radial-gradient(circle, rgba(244, 164, 96, 0.32) 0%, rgba(244, 164, 96, 0) 72%);
}

.page-wave {
  inset: auto -140rpx 160rpx -140rpx;
  height: 280rpx;
  border-radius: 50%;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.2) 0%, rgba(255, 255, 255, 0) 80%);
  transform: rotate(-4deg);
}

.page-header {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: 68rpx 1fr auto;
  align-items: center;
  gap: 18rpx;
  padding: calc(16rpx + env(safe-area-inset-top)) 28rpx 18rpx;
}

.header-icon-btn,
.header-count-badge {
  display: flex;
  align-items: center;
  justify-content: center;
}

.header-icon-btn {
  width: 68rpx;
  height: 68rpx;
  border-radius: 24rpx;
  background: var(--app-surface-overlay);
  border: 2rpx solid var(--surface-border);
  box-shadow: 0 12rpx 32rpx var(--app-shadow-color);
}

.back-arrow {
  width: 18rpx;
  height: 18rpx;
  border-left: 4rpx solid var(--ink-strong);
  border-bottom: 4rpx solid var(--ink-strong);
  transform: rotate(45deg);
}

.header-copy {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.header-kicker {
  font-size: 18rpx;
  letter-spacing: 5rpx;
  text-transform: uppercase;
  color: var(--brand-deep);
}

.header-title {
  margin-top: 4rpx;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 40rpx;
  line-height: 1.1;
  color: var(--ink-strong);
}

.header-count-badge {
  min-width: 116rpx;
  padding: 12rpx 20rpx;
  border-radius: 999rpx;
  background: var(--app-surface-overlay);
  border: 2rpx solid var(--surface-border);
}

.header-count-text {
  font-size: 22rpx;
  color: var(--brand-deep);
}

.page-body {
  position: relative;
  z-index: 1;
  height: calc(100vh - 120rpx - env(safe-area-inset-top));
  padding: 0 28rpx;
  box-sizing: border-box;
}

.hero-card,
.panel {
  position: relative;
  overflow: hidden;
  border-radius: 34rpx;
  background: var(--surface);
  border: 2rpx solid var(--surface-border);
  box-shadow: 0 18rpx 48rpx var(--app-shadow-color);
}

.hero-card {
  padding: 30rpx 30rpx 34rpx;
  background:
    linear-gradient(145deg, var(--app-surface-elevated) 0%, var(--app-surface) 100%);
}

.hero-badge {
  display: inline-flex;
  align-self: flex-start;
  padding: 10rpx 18rpx;
  border-radius: 999rpx;
  font-size: 18rpx;
  color: var(--accent);
  background: var(--app-warning-soft);
}

.hero-title {
  display: block;
  margin-top: 18rpx;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 36rpx;
  line-height: 1.28;
  color: var(--ink-strong);
}

.hero-desc {
  display: block;
  margin-top: 16rpx;
  font-size: 24rpx;
  line-height: 1.7;
  color: var(--ink-soft);
}

.panel {
  margin-top: 20rpx;
  padding: 28rpx;
}

.panel-compact {
  margin-bottom: 0;
}

.panel-header,
.summary-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 18rpx;
}

.panel-copy,
.summary-copy {
  min-width: 0;
}

.panel-title,
.summary-title {
  display: block;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 30rpx;
  line-height: 1.2;
  color: var(--ink-strong);
}

.panel-subtitle,
.summary-desc {
  display: block;
  margin-top: 10rpx;
  font-size: 23rpx;
  line-height: 1.6;
  color: var(--ink-soft);
}

.panel-side-note,
.summary-state {
  flex-shrink: 0;
  padding: 10rpx 18rpx;
  border-radius: 999rpx;
  background: rgba(44, 107, 166, 0.08);
}

.summary-state-active {
  background: rgba(214, 139, 45, 0.15);
}

.panel-side-note-text,
.summary-state-text {
  font-size: 21rpx;
  color: var(--brand);
}

.summary-state-active .summary-state-text {
  color: #9a5e16;
}

.chip-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 18rpx;
  margin-top: 26rpx;
}

.tag-pill {
  min-width: 184rpx;
  max-width: 100%;
  padding: 18rpx 26rpx;
  border-radius: 999rpx;
  background: var(--app-surface-overlay);
  border: 2rpx solid var(--app-input-border);
  box-shadow: inset 0 0 0 2rpx var(--app-border);
  box-sizing: border-box;
}

.tag-pill-active {
  background: linear-gradient(135deg, #2e6ca6 0%, #1d4f7f 100%);
  border-color: rgba(46, 108, 166, 0.8);
  box-shadow:
    0 12rpx 28rpx rgba(39, 88, 136, 0.22),
    inset 0 0 0 2rpx rgba(255, 255, 255, 0.08);
}

.tag-pill-text {
  display: block;
  font-size: 24rpx;
  line-height: 1.2;
  text-align: center;
  color: var(--brand-deep);
}

.tag-pill-active .tag-pill-text {
  color: #ffffff;
}

.bottom-space {
  height: 180rpx;
}

.bottom-bar {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 2;
  display: grid;
  grid-template-columns: 180rpx 1fr;
  gap: 18rpx;
  padding: 18rpx 28rpx calc(18rpx + env(safe-area-inset-bottom));
  background: linear-gradient(180deg, rgba(0, 0, 0, 0) 0%, var(--app-page-bg-soft) 28%, var(--app-page-bg-soft) 100%);
}

.ghost-btn,
.primary-btn {
  min-height: 96rpx;
  border-radius: 28rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.ghost-btn {
  background: var(--app-surface-overlay);
  border: 2rpx solid var(--app-input-border);
}

.primary-btn {
  background: linear-gradient(135deg, #d68b2d 0%, #b86c11 100%);
  box-shadow: 0 16rpx 30rpx rgba(182, 110, 18, 0.22);
}

.ghost-btn-disabled,
.primary-btn-disabled {
  opacity: 0.45;
}

.ghost-btn-text,
.primary-btn-text {
  font-size: 26rpx;
  font-weight: 600;
}

.ghost-btn-text {
  color: var(--brand-deep);
}

.primary-btn-text {
  color: #ffffff;
}
</style>


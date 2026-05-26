<script setup lang="ts">
import AppBottomTabBar from '../common/AppBottomTabBar.vue'
import type { NavigationTabItem } from './navigation.types'

const props = defineProps<{
  tabs: NavigationTabItem[]
  activeKey: string
}>()

const emit = defineEmits<{
  (event: 'tab-click', url: string): void
}>()

function handleSelect(key: string) {
  const target = props.tabs.find((tab) => tab.key === key)
  if (!target) {
    return
  }
  emit('tab-click', target.url)
}
</script>

<template>
  <view class="bottom-stack">
    <view class="ask-bar">
      <view class="ask-lead">
        <view class="ask-badge">
          <text class="ask-badge-text">AI ROUTE</text>
        </view>

        <view class="ask-copy">
          <text class="ask-title">你可以在这里询问 AI 路线</text>
          <text class="ask-hint">试试直接说目的地、偏好或出行方式</text>
        </view>
      </view>

      <view class="ask-actions">
        <view class="round-btn">
          <image class="round-svg" src="/static/icons/mic.svg" mode="aspectFit" />
        </view>
        <view class="round-btn round-btn-solid">
          <image class="round-svg" src="/static/icons/send.svg" mode="aspectFit" />
        </view>
      </view>
    </view>

    <view class="tabbar">
      <AppBottomTabBar
        embedded
        :items="props.tabs"
        :active-key="props.activeKey"
        @select="handleSelect"
      />
    </view>
  </view>
</template>

<style scoped>
.bottom-stack {
  position: fixed;
  left: 28rpx;
  right: 28rpx;
  bottom: calc(36rpx + env(safe-area-inset-bottom));
  display: flex;
  flex-direction: column;
  gap: 14rpx;
  z-index: 110;
}

.ask-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
  padding: 18rpx 18rpx 18rpx 20rpx;
  border-radius: 30rpx;
  background:
    linear-gradient(135deg, var(--app-primary-soft) 0%, rgba(0, 0, 0, 0) 46%),
    linear-gradient(180deg, var(--app-surface-elevated) 0%, var(--app-surface-panel) 100%);
  border: 1rpx solid var(--app-border);
  backdrop-filter: blur(20rpx);
  box-shadow:
    0 18rpx 34rpx var(--app-shadow-color),
    inset 0 1rpx 0 rgba(255, 255, 255, 0.1);
}

.ask-lead {
  min-width: 0;
  flex: 1;
  display: flex;
  align-items: center;
  gap: 14rpx;
}

.ask-badge {
  flex-shrink: 0;
  min-height: 52rpx;
  padding: 0 16rpx;
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--app-primary-soft);
  border: 1rpx solid var(--app-input-border);
}

.ask-badge-text {
  font-size: 18rpx;
  line-height: 1;
  letter-spacing: 2rpx;
  color: var(--app-primary-strong);
  font-weight: 700;
}

.ask-copy {
  min-width: 0;
  flex: 1;
}

.ask-title,
.ask-hint {
  display: block;
}

.ask-title {
  font-size: 23rpx;
  line-height: 1.28;
  color: var(--app-text);
  font-weight: 600;
}

.ask-hint {
  margin-top: 4rpx;
  font-size: 19rpx;
  line-height: 1.35;
  color: var(--app-text-soft);
}

.ask-actions {
  display: flex;
  align-items: center;
  gap: 8rpx;
  flex-shrink: 0;
  padding: 6rpx;
  border-radius: 999rpx;
  background: var(--app-surface-overlay);
  border: 1rpx solid var(--app-border);
}

.round-btn {
  width: 54rpx;
  height: 54rpx;
  border-radius: 50%;
  background: transparent;
  display: flex;
  align-items: center;
  justify-content: center;
}

.round-btn-solid {
  background: linear-gradient(135deg, #2f6fed, #4f8dff);
  box-shadow: 0 10rpx 20rpx rgba(47, 111, 237, 0.22);
}

.round-svg {
  width: 24rpx;
  height: 24rpx;
  filter: var(--app-icon-filter);
}

.round-btn-solid .round-svg {
  filter: brightness(0) saturate(100%) invert(100%);
}

.tabbar {
  position: relative;
  height: 92rpx;
}
</style>

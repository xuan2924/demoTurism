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
      <text class="ask-text">你可以在这里询问 AI 路线</text>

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
  bottom: calc(28rpx + env(safe-area-inset-bottom));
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
  padding: 18rpx 22rpx;
  border-radius: 28rpx;
  background: rgba(255, 255, 255, 0.88);
  border: 1rpx solid rgba(237, 243, 239, 0.86);
  backdrop-filter: blur(20rpx);
  box-shadow: 0 22rpx 34rpx rgba(39, 88, 171, 0.12);
}

.ask-text {
  min-width: 0;
  font-size: 22rpx;
  line-height: 1.3;
  color: #7d8b83;
}

.ask-actions {
  display: flex;
  align-items: center;
  gap: 10rpx;
  flex-shrink: 0;
}

.round-btn {
  width: 58rpx;
  height: 58rpx;
  border-radius: 50%;
  background: #eef4f0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.round-btn-solid {
  background: linear-gradient(135deg, #2f6fed, #4f8dff);
}

.round-svg {
  width: 28rpx;
  height: 28rpx;
}

.tabbar {
  position: relative;
  height: 108rpx;
}
</style>

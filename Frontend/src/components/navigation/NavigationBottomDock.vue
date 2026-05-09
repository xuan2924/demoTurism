<script setup lang="ts">
import type { NavigationTabItem } from './navigation.types'

defineProps<{
  tabs: NavigationTabItem[]
  activeKey: string
}>()

const emit = defineEmits<{
  (event: 'tab-click', url: string): void
}>()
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
      <view class="tabbar-bg"></view>
      <view
        v-for="tab in tabs"
        :key="tab.key"
        class="tab-item"
        :class="{ active: activeKey === tab.key }"
        @click="emit('tab-click', tab.url)"
      >
        <image
          class="tab-icon"
          :src="activeKey === tab.key ? (tab.activeIcon || tab.icon) : tab.icon"
          mode="aspectFit"
        />
        <text class="tab-text">{{ tab.label }}</text>
      </view>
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
  display: flex;
  align-items: center;
  justify-content: space-around;
}

.tabbar-bg {
  position: absolute;
  inset: 0;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.82);
  border: 1rpx solid rgba(236, 242, 238, 0.92);
  backdrop-filter: blur(22rpx);
  box-shadow: 0 18rpx 30rpx rgba(39, 88, 171, 0.12);
}

.tab-item {
  position: relative;
  z-index: 1;
  flex: 1;
  height: 92rpx;
  margin: 0 8rpx;
  border-radius: 999rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6rpx;
}

.tab-item.active {
  background: linear-gradient(135deg, rgba(231, 240, 255, 0.98), rgba(227, 238, 255, 0.98));
}

.tab-icon {
  width: 42rpx;
  height: 42rpx;
}

.tab-text {
  font-size: 20rpx;
  line-height: 1;
  color: #78867f;
  font-weight: 600;
  white-space: nowrap;
}

.tab-item.active .tab-text {
  color: #2f6fed;
}
</style>

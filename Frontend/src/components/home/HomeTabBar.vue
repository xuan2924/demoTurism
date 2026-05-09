<script setup lang="ts">
import type { HomeTabItem } from './home.types'

defineProps<{
  items: HomeTabItem[]
  activeKey: string
}>()
</script>

<template>
  <view class="tabbar">
    <view class="tabbar-bg"></view>
    <view
      v-for="item in items"
      :key="item.key"
      class="tab-item"
      :class="{ active: item.key === activeKey }"
    >
      <image
        class="tab-icon"
        :src="item.key === activeKey ? item.activeIcon : item.icon"
        mode="aspectFit"
      />
      <text
        class="tab-text"
        :class="{ active: item.key === activeKey }"
      >
        {{ item.label }}
      </text>
    </view>
  </view>
</template>

<style scoped>
.tabbar {
  position: fixed;
  left: 28rpx;
  right: 28rpx;
  bottom: calc(28rpx + env(safe-area-inset-bottom));
  height: 112rpx;
  display: flex;
  align-items: center;
  justify-content: space-around;
  z-index: 100;
}

.tabbar-bg {
  position: absolute;
  inset: 0;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  box-shadow: 0 8rpx 32rpx rgba(0, 122, 255, 0.12);
}

.tab-item {
  position: relative;
  z-index: 1;
  flex: 1;
  height: 112rpx;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  gap: 6rpx;
}

.tab-item.active::before {
  content: '';
  position: absolute;
  left: 8rpx;
  right: 8rpx;
  top: 6rpx;
  bottom: 6rpx;
  border-radius: 999rpx;
  background: #e5f3ff;
}

.tab-icon {
  position: relative;
  z-index: 1;
  width: 48rpx;
  height: 48rpx;
}

.tab-text {
  position: relative;
  z-index: 1;
  font-size: 24rpx;
  line-height: 1;
  font-weight: 600;
  color: #8a8a8a;
  white-space: nowrap;
}

.tab-text.active {
  color: #007aff;
}
</style>

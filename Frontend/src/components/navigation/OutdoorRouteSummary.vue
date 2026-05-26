<script setup lang="ts">
defineProps<{
  distance: string
  duration: string
}>()
</script>

<template>
  <view class="summary-card">
    <view class="summary-item">
      <text class="summary-label">总距离</text>
      <text class="summary-value">{{ distance }}</text>
    </view>

    <view class="summary-divider"></view>

    <view class="summary-item">
      <text class="summary-label">预计耗时</text>
      <text class="summary-value">{{ duration }}</text>
    </view>
  </view>
</template>

<style scoped>
.summary-card {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  gap: 16rpx;
  padding: 22rpx 28rpx;
  border-radius: 28rpx;
  background: var(--app-surface-strong);
  border: 1rpx solid var(--app-border);
  box-shadow: 0 16rpx 30rpx var(--app-shadow-color);
}

.summary-item {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.summary-label {
  font-size: 20rpx;
  line-height: 1;
  color: var(--app-text-muted);
}

.summary-value {
  font-size: 34rpx;
  line-height: 1.05;
  color: var(--app-primary);
  font-weight: 700;
}

.summary-divider {
  width: 1rpx;
  height: 52rpx;
  background: linear-gradient(180deg, transparent, var(--app-border), transparent);
}
</style>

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
  background: linear-gradient(180deg, rgba(250, 252, 255, 0.98), rgba(245, 249, 255, 0.98));
  border: 1rpx solid rgba(216, 225, 243, 0.95);
  box-shadow: 0 16rpx 30rpx rgba(44, 94, 182, 0.07);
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
  color: #7d8b83;
}

.summary-value {
  font-size: 34rpx;
  line-height: 1.05;
  color: #2f6fed;
  font-weight: 700;
}

.summary-divider {
  width: 1rpx;
  height: 52rpx;
  background: linear-gradient(180deg, transparent, rgba(133, 150, 141, 0.36), transparent);
}
</style>

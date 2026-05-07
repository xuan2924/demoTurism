<script setup lang="ts">
defineProps<{
  title?: string
  description?: string
  actionLabel?: string
}>()

const emit = defineEmits<{
  (event: 'send-click'): void
}>()
</script>

<template>
  <view class="dock">
    <view class="dock-copy">
      <text class="dock-title">{{ title || 'AI 行程助手' }}</text>
      <text class="dock-description">
        {{ description || '说说你想去哪，我来帮你规划路线。' }}
      </text>
    </view>

    <view class="dock-action" @click="emit('send-click')">
      <text class="dock-action-text">{{ actionLabel || '去问问' }}</text>
    </view>
  </view>
</template>

<style scoped>
.dock {
  padding: 16rpx 20rpx;
  border-radius: 26rpx;
  background: linear-gradient(135deg, #4d84d1 0%, #6c9de1 58%, #8bb5ef 100%);
  box-shadow: 0 8rpx 18rpx rgba(90, 132, 198, 0.14);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
}

.dock-copy {
  min-width: 0;
  flex: 1;
}

.dock-title,
.dock-description {
  display: block;
}

.dock-title {
  font-size: 32rpx;
  line-height: 1.2;
  color: #f8fbff;
  font-weight: 800;
}

.dock-description {
  margin-top: 6rpx;
  font-size: 22rpx;
  line-height: 1.45;
  color: rgba(246, 250, 255, 0.86);
}

.dock-action {
  flex-shrink: 0;
  min-width: 132rpx;
  min-height: 54rpx;
  padding: 0 18rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.22);
  box-shadow: inset 0 0 0 1rpx rgba(255, 255, 255, 0.18);
  display: flex;
  align-items: center;
  justify-content: center;
}

.dock-action-text {
  font-size: 24rpx;
  line-height: 1;
  color: #f7fbff;
  font-weight: 700;
}
</style>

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
  background:
    linear-gradient(135deg, rgba(61, 127, 192, 0.24) 0%, rgba(61, 127, 192, 0.1) 58%, rgba(61, 127, 192, 0.04) 100%),
    var(--app-surface-panel);
  border: 1rpx solid var(--app-border);
  box-shadow: 0 8rpx 18rpx var(--app-shadow-color);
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
  color: var(--home-dock-title);
  font-weight: var(--home-section-weight);
}

.dock-description {
  margin-top: 6rpx;
  font-size: 22rpx;
  line-height: 1.45;
  color: var(--home-dock-desc);
}

.dock-action {
  flex-shrink: 0;
  min-width: 132rpx;
  min-height: 54rpx;
  padding: 0 18rpx;
  border-radius: 999rpx;
  background: var(--app-primary-soft);
  box-shadow: inset 0 0 0 1rpx rgba(255, 255, 255, 0.12);
  display: flex;
  align-items: center;
  justify-content: center;
}

.dock-action-text {
  font-size: 24rpx;
  line-height: 1;
  color: var(--home-dock-action-text);
  font-weight: var(--home-chip-weight);
}
</style>

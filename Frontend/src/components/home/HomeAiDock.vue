<script setup lang="ts">
import type { HomePromptItem } from './home.types'

defineProps<{
  prompts: HomePromptItem[]
}>()

const emit = defineEmits<{
  (event: 'prompt-select', key: string): void
  (event: 'voice-click'): void
  (event: 'send-click'): void
}>()
</script>

<template>
  <view class="dock">
    <view class="dock-top">
      <view class="dock-copy">
        <text class="dock-title">AI 快捷入口</text>
      </view>
    </view>

    <view class="dock-prompts">
      <view
        v-for="prompt in prompts"
        :key="prompt.key"
        class="dock-prompt"
        @click="emit('prompt-select', prompt.key)"
      >
        <text class="dock-prompt-label">{{ prompt.label }}</text>
        <text class="dock-prompt-helper">{{ prompt.helper }}</text>
      </view>
    </view>

    <view class="dock-actions">
      <view class="dock-hint">
        <text class="dock-hint-text">例如：帮我规划一条半日游路线</text>
      </view>
      <view class="dock-buttons">
        <view class="dock-button is-secondary" @click="emit('voice-click')">
          <image class="dock-button-icon" src="/static/icons/mic.svg" mode="aspectFit" />
        </view>
        <view class="dock-button is-primary" @click="emit('send-click')">
          <image class="dock-button-icon" src="/static/icons/send.svg" mode="aspectFit" />
        </view>
      </view>
    </view>
  </view>
</template>

<style scoped>
.dock {
  padding: 18rpx 20rpx;
  border-radius: 26rpx;
  background: rgba(251, 253, 255, 0.99);
  box-shadow: 0 8rpx 20rpx rgba(115, 146, 190, 0.08);
  border: 1rpx solid rgba(210, 222, 242, 0.9);
}

.dock-top,
.dock-actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12rpx;
}

.dock-copy {
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.dock-title {
  font-size: 34rpx;
  line-height: 1.25;
  color: #2f4f7f;
  font-weight: 700;
}

.dock-prompts {
  margin-top: 14rpx;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12rpx;
}

.dock-prompt {
  min-width: 0;
  padding: 14rpx 14rpx;
  border-radius: 18rpx;
  background: #f7faff;
  box-shadow: inset 0 0 0 1rpx rgba(217, 227, 243, 0.95);
}

.dock-prompt-label,
.dock-prompt-helper {
  display: block;
}

.dock-prompt-label {
  font-size: 24rpx;
  color: #405f8f;
  font-weight: 700;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.dock-prompt-helper {
  margin-top: 4rpx;
  font-size: 21rpx;
  line-height: 1.35;
  color: #8a9bb3;
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.dock-actions {
  margin-top: 14rpx;
}

.dock-hint {
  flex: 1;
  min-width: 0;
  padding: 14rpx 16rpx;
  border-radius: 999rpx;
  background: #f0f5fd;
}

.dock-hint-text {
  display: block;
  font-size: 22rpx;
  color: #7186aa;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.dock-buttons {
  display: flex;
  align-items: center;
  gap: 10rpx;
}

.dock-button {
  width: 54rpx;
  height: 54rpx;
  border-radius: 18rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.dock-button.is-secondary {
  background: #eef4fd;
}

.dock-button.is-primary {
  background: #6ea7f0;
  box-shadow: none;
}

.dock-button-icon {
  width: 24rpx;
  height: 24rpx;
}
</style>

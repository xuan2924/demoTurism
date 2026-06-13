<script setup lang="ts">
import { computed } from 'vue'
import { buildDiaryVideoPreviewState } from '../../utils/diary-video.js'

interface Props {
  outro: string
  outroVideo: string
}

interface Emits {
  'update:outro': [value: string]
  'pick-video': []
  'remove-video': []
  'generate-ai-video': []
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()

const videoPreviewState = computed(() => buildDiaryVideoPreviewState(props.outroVideo))
</script>

<template>
  <view class="outro-block">
    <view class="outro-head">
      <text class="outro-badge">结语</text>
      <text class="outro-tip">收住整篇路线的情绪和最后印象</text>
    </view>
    <textarea
      class="outro-textarea"
      :value="outro"
      maxlength="300"
      auto-height
      placeholder="等前面的景点段落都写完，再用几句话把这一程收尾。"
      placeholder-class="outro-placeholder"
      @input="emit('update:outro', $event.detail.value)"
    />

    <view class="video-block">
      <view class="video-head">
        <view class="video-copy">
          <text class="video-badge">结语视频</text>
          <text class="video-tip">可选，只保留 1 个 mp4，最长 15 秒</text>
        </view>
        <view class="video-ai-button" @click="emit('generate-ai-video')">
          <text class="video-ai-button-text">AI生成视频</text>
        </view>
      </view>

      <view v-if="videoPreviewState.hasVideo" class="video-card">
        <video class="video-player" :src="outroVideo" controls />
        <view class="video-actions">
          <view class="video-action ghost" @click="emit('remove-video')">
            <text class="video-action-text danger">删除视频</text>
          </view>
        </view>
      </view>

      <view v-else class="video-empty" @click="emit('pick-video')">
        <text class="video-empty-plus">+</text>
        <text class="video-empty-title">上传结语视频</text>
        <text class="video-empty-subtitle">只支持 mp4，大小不超过 100MB</text>
      </view>
    </view>
  </view>
</template>

<style scoped>
.outro-block {
  margin-top: 24rpx;
  padding: 24rpx;
  border-radius: 28rpx;
  background: var(--app-surface-panel);
}

.outro-head {
  display: flex;
  flex-direction: column;
  gap: 10rpx;
}

.outro-badge {
  align-self: flex-start;
  padding: 6rpx 16rpx;
  border-radius: 999rpx;
  background: var(--app-primary-soft);
  font-size: 22rpx;
  color: var(--app-primary);
}

.outro-tip {
  font-size: 22rpx;
  line-height: 1.45;
  color: var(--app-text-soft);
}

.outro-textarea {
  width: 100%;
  min-height: 168rpx;
  margin-top: 18rpx;
  font-size: 28rpx;
  line-height: 1.8;
  color: var(--app-text);
}

.outro-placeholder {
  color: var(--app-text-soft);
}

.video-block {
  margin-top: 24rpx;
}

.video-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
}

.video-copy {
  min-width: 0;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 10rpx;
}

.video-badge {
  align-self: flex-start;
  padding: 6rpx 16rpx;
  border-radius: 999rpx;
  background: var(--app-primary-soft);
  font-size: 22rpx;
  color: var(--app-primary);
}

.video-tip {
  font-size: 22rpx;
  line-height: 1.45;
  color: var(--app-text-soft);
}

.video-ai-button {
  flex-shrink: 0;
  min-width: 156rpx;
  height: 58rpx;
  padding: 0 20rpx;
  border-radius: 18rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(62, 121, 173, 0.1);
  border: 2rpx solid rgba(62, 121, 173, 0.16);
}

.video-ai-button-text {
  font-size: 22rpx;
  color: var(--app-primary);
}

.video-card,
.video-empty {
  margin-top: 18rpx;
  border-radius: 24rpx;
  overflow: hidden;
  background: var(--app-surface-elevated);
}

.video-card {
  padding: 20rpx;
}

.video-player {
  width: 100%;
  height: 320rpx;
  border-radius: 18rpx;
  background: #000000;
}

.video-actions {
  margin-top: 16rpx;
  display: flex;
  justify-content: flex-end;
}

.video-action {
  min-width: 132rpx;
  height: 54rpx;
  padding: 0 18rpx;
  border-radius: 18rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.video-action.ghost {
  background: var(--app-surface-panel);
}

.video-action-text {
  font-size: 22rpx;
}

.video-action-text.danger {
  color: var(--app-danger);
}

.video-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 220rpx;
  padding: 28rpx;
  border: 2rpx dashed rgba(120, 174, 232, 0.3);
}

.video-empty-plus {
  font-size: 44rpx;
  line-height: 1;
  color: var(--app-primary);
}

.video-empty-title {
  margin-top: 12rpx;
  font-size: 28rpx;
  color: var(--app-text);
}

.video-empty-subtitle {
  margin-top: 10rpx;
  font-size: 22rpx;
  line-height: 1.5;
  color: var(--app-text-muted);
}
</style>

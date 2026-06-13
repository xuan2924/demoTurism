<script setup lang="ts">
interface Props {
  visible: boolean
}

interface Emits {
  close: []
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()
</script>

<template>
  <view v-if="props.visible" class="dialog-mask" @touchmove.stop.prevent>
    <view class="dialog-panel" @click.stop>
      <view class="dialog-close" @click="emit('close')">
        <view class="dialog-close-line dialog-close-line-a"></view>
        <view class="dialog-close-line dialog-close-line-b"></view>
      </view>

      <view class="dialog-spinner">
        <view class="dialog-spinner-ring"></view>
        <view class="dialog-spinner-dot"></view>
      </view>

      <text class="dialog-title">生成视频中</text>
      <text class="dialog-subtitle">正在整理结语画面和节奏，请稍候片刻。</text>
    </view>
  </view>
</template>

<style scoped>
.dialog-mask {
  position: fixed;
  inset: 0;
  z-index: 30;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 36rpx;
  box-sizing: border-box;
  background: rgba(19, 35, 54, 0.34);
  backdrop-filter: blur(10rpx);
}

.dialog-panel {
  position: relative;
  width: 100%;
  max-width: 560rpx;
  padding: 42rpx 36rpx 38rpx;
  border-radius: 34rpx;
  box-sizing: border-box;
  background:
    radial-gradient(circle at top, rgba(143, 201, 255, 0.2), transparent 38%),
    linear-gradient(180deg, rgba(255, 255, 255, 0.96), rgba(241, 247, 253, 0.96));
  box-shadow: 0 24rpx 60rpx rgba(33, 63, 94, 0.18);
}

.dialog-close {
  position: absolute;
  top: 22rpx;
  right: 22rpx;
  width: 56rpx;
  height: 56rpx;
  border-radius: 18rpx;
  background: rgba(62, 121, 173, 0.08);
}

.dialog-close-line {
  position: absolute;
  top: 26rpx;
  left: 14rpx;
  width: 28rpx;
  height: 4rpx;
  border-radius: 999rpx;
  background: var(--app-primary);
}

.dialog-close-line-a {
  transform: rotate(45deg);
}

.dialog-close-line-b {
  transform: rotate(-45deg);
}

.dialog-spinner {
  position: relative;
  width: 156rpx;
  height: 156rpx;
  margin: 16rpx auto 0;
}

.dialog-spinner-ring,
.dialog-spinner-dot {
  position: absolute;
  inset: 0;
  border-radius: 999rpx;
}

.dialog-spinner-ring {
  border: 10rpx solid rgba(62, 121, 173, 0.12);
  border-top-color: #3f8ed8;
  border-right-color: #7bb7f0;
  animation: spinnerRotate 1s linear infinite;
}

.dialog-spinner-dot {
  inset: 18rpx;
  background:
    radial-gradient(circle at 30% 30%, rgba(255, 255, 255, 0.96), rgba(255, 255, 255, 0)),
    linear-gradient(135deg, rgba(73, 163, 255, 0.26), rgba(37, 75, 114, 0.08));
}

.dialog-title,
.dialog-subtitle {
  display: block;
  text-align: center;
}

.dialog-title {
  margin-top: 28rpx;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 34rpx;
  color: var(--app-text);
}

.dialog-subtitle {
  margin-top: 16rpx;
  font-size: 24rpx;
  line-height: 1.6;
  color: var(--app-text-muted);
}

@keyframes spinnerRotate {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}
</style>

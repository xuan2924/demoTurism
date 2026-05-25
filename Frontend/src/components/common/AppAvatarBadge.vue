<script setup lang="ts">
import { computed } from 'vue'

const props = withDefaults(defineProps<{
  text?: string
  size?: number
  fontSize?: number
  coreInset?: number
  ringRotation?: number
}>(), {
  text: '旅',
  size: 64,
  fontSize: undefined,
  coreInset: undefined,
  ringRotation: 12,
})

const normalizedText = computed(() => {
  const source = props.text.trim() || '旅'
  return source.slice(0, 1).toUpperCase()
})

const styleVars = computed(() => {
  const size = props.size
  const coreInset = props.coreInset ?? Math.max(3, Math.round(size * 0.08))
  const fontSize = props.fontSize ?? Math.max(18, Math.round(size * 0.42))
  const ringRadius = Math.max(10, Math.round(size * 0.26))
  const coreRadius = Math.max(8, Math.round((size - coreInset * 2) * 0.32))

  return {
    '--avatar-size': `${size}rpx`,
    '--avatar-font-size': `${fontSize}rpx`,
    '--avatar-core-inset': `${coreInset}rpx`,
    '--avatar-ring-radius': `${ringRadius}rpx`,
    '--avatar-core-radius': `${coreRadius}rpx`,
    '--avatar-ring-rotate': `${props.ringRotation}deg`,
  }
})
</script>

<template>
  <view class="avatar-badge" :style="styleVars">
    <view class="avatar-ring"></view>
    <view class="avatar-core">
      <text class="avatar-text">{{ normalizedText }}</text>
    </view>
  </view>
</template>

<style scoped>
.avatar-badge {
  position: relative;
  width: var(--avatar-size);
  height: var(--avatar-size);
  display: block;
  flex-shrink: 0;
}

.avatar-ring {
  position: absolute;
  inset: 0;
  border-radius: var(--avatar-ring-radius);
  background: linear-gradient(145deg, rgba(103, 182, 255, 0.55) 0%, rgba(82, 134, 196, 0.18) 100%);
  transform: rotate(var(--avatar-ring-rotate));
}

.avatar-core {
  position: absolute;
  inset: var(--avatar-core-inset);
  border-radius: var(--avatar-core-radius);
  display: flex;
  align-items: center;
  justify-content: center;
  background: radial-gradient(circle at 30% 30%, #fbfdff 0%, #9dd7ff 42%, #4b8bc8 100%);
  box-shadow:
    inset 0 8rpx 14rpx rgba(255, 255, 255, 0.32),
    0 8rpx 18rpx rgba(74, 123, 177, 0.22);
}

.avatar-text {
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: var(--avatar-font-size);
  line-height: 1;
  color: #ffffff;
  text-shadow: 0 4rpx 10rpx rgba(34, 72, 118, 0.24);
}
</style>

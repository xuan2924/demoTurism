<script setup lang="ts">
import type { HomeActionMosaicItem } from './home.types'

defineProps<{
  items: HomeActionMosaicItem[]
}>()

const emit = defineEmits<{
  (event: 'select', key: string): void
}>()
</script>

<template>
  <view class="mosaic">
    <view
      v-for="item in items"
      :key="item.key"
      class="mosaic-card"
      :class="[`is-${item.variant}`]"
      @click="emit('select', item.key)"
    >
      <text class="mosaic-eyebrow">{{ item.eyebrow }}</text>
      <text class="mosaic-title">{{ item.title }}</text>
      <text class="mosaic-subtitle">{{ item.subtitle }}</text>
    </view>
  </view>
</template>

<style scoped>
.mosaic {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10rpx;
}

.mosaic-card {
  position: relative;
  overflow: hidden;
  border-radius: 20rpx;
  padding: 12rpx 10rpx 10rpx;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  min-height: 116rpx;
  box-shadow: 0 10rpx 24rpx rgba(97, 132, 180, 0.1);
  border: 1rpx solid rgba(210, 222, 242, 0.9);
}

.is-ocean {
  background: #ffffff;
}

.is-sand {
  background: #ffffff;
}

.is-forest {
  background: #ffffff;
}

.mosaic-eyebrow,
.mosaic-title,
.mosaic-subtitle {
  position: relative;
}

.mosaic-eyebrow {
  display: block;
  font-size: 16rpx;
  letter-spacing: 0;
  font-weight: 700;
  text-transform: uppercase;
  color: rgba(23, 66, 125, 0.66);
  text-align: center;
  line-height: 1.2;
}

.mosaic-title {
  margin-top: 8rpx;
  font-size: 32rpx;
  line-height: 1.2;
  color: #2f4f7f;
  font-weight: 800;
  text-align: center;
}

.mosaic-subtitle {
  margin-top: 4rpx;
  font-size: 22rpx;
  line-height: 1.35;
  color: #7f8fa8;
  text-align: center;
}
</style>

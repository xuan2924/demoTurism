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
  gap: 6rpx;
}

.mosaic-card {
  position: relative;
  overflow: hidden;
  border-radius: 16rpx;
  padding: 10rpx 10rpx 8rpx;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  min-height: 92rpx;
  box-shadow: 0 8rpx 20rpx rgba(115, 146, 190, 0.08);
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
  font-size: 10rpx;
  letter-spacing: 1.2rpx;
  font-weight: 700;
  text-transform: uppercase;
  color: rgba(23, 66, 125, 0.66);
  text-align: center;
}

.mosaic-title {
  margin-top: 8rpx;
  font-size: 26rpx;
  line-height: 1.15;
  color: #2f4f7f;
  font-weight: 700;
  text-align: center;
}

.mosaic-subtitle {
  margin-top: 3rpx;
  font-size: 14rpx;
  line-height: 1.35;
  color: #7f8fa8;
  text-align: center;
}
</style>

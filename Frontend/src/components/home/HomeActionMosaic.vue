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
      <view class="mosaic-card-top">
        <text class="mosaic-eyebrow">{{ item.eyebrow }}</text>
        <image class="mosaic-icon" :src="item.icon" mode="aspectFit" />
      </view>
      <text class="mosaic-title">{{ item.title }}</text>
      <text class="mosaic-subtitle">{{ item.subtitle }}</text>
      <view class="mosaic-footer">
        <text class="mosaic-badge">{{ item.badge }}</text>
        <text class="mosaic-arrow">→</text>
      </view>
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
  padding: 14rpx 12rpx;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  min-height: 132rpx;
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

.mosaic-card-top,
.mosaic-title,
.mosaic-subtitle,
.mosaic-footer {
  position: relative;
}

.mosaic-card-top {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8rpx;
}

.mosaic-eyebrow {
  display: none;
  font-size: 14rpx;
  letter-spacing: 2rpx;
  font-weight: 700;
  text-transform: uppercase;
  color: rgba(23, 66, 125, 0.66);
}

.mosaic-icon {
  width: 34rpx;
  height: 34rpx;
  flex-shrink: 0;
  opacity: 0.9;
}

.mosaic-title {
  margin-top: 10rpx;
  font-size: 28rpx;
  line-height: 1.15;
  color: #2f4f7f;
  font-weight: 700;
  text-align: center;
}

.mosaic-subtitle {
  margin-top: 6rpx;
  font-size: 18rpx;
  line-height: 1.35;
  color: #7f8fa8;
  text-align: center;
}

.mosaic-footer {
  margin-top: auto;
  padding-top: 10rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6rpx;
}

.mosaic-badge {
  max-width: 108rpx;
  padding: 6rpx 10rpx;
  border-radius: 999rpx;
  background: #eef4fd;
  color: #6d84a9;
  font-size: 16rpx;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.mosaic-arrow {
  font-size: 20rpx;
  color: #8ca0bd;
  line-height: 1;
  font-weight: 700;
}
</style>

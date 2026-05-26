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
  box-shadow: 0 10rpx 24rpx var(--app-shadow-color);
  border: 1rpx solid var(--app-border);
}

.is-ocean {
  background: var(--app-surface-strong);
}

.is-sand {
  background: var(--app-surface-strong);
}

.is-forest {
  background: var(--app-surface-strong);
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
  font-weight: var(--home-chip-weight);
  text-transform: uppercase;
  color: var(--home-mosaic-eyebrow);
  text-align: center;
  line-height: 1.2;
}

.mosaic-title {
  margin-top: 8rpx;
  font-size: 32rpx;
  line-height: 1.2;
  color: var(--home-mosaic-title);
  font-weight: var(--home-section-weight);
  text-align: center;
}

.mosaic-subtitle {
  margin-top: 4rpx;
  font-size: 22rpx;
  line-height: 1.35;
  color: var(--home-mosaic-subtitle);
  text-align: center;
}
</style>

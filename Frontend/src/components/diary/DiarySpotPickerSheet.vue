<script setup lang="ts">
import { computed, shallowRef } from 'vue'
import type { SpotItem } from '../../utils/spot-api'

interface Props {
  visible: boolean
  spots: SpotItem[]
}

interface Emits {
  close: []
  'select-spot': [spot: SpotItem]
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()

const keyword = shallowRef('')

const visibleSpots = computed(() => {
  const normalizedKeyword = keyword.value.trim().toLowerCase()
  if (!normalizedKeyword) {
    return props.spots
  }
  return props.spots.filter((spot) =>
    spot.name.toLowerCase().includes(normalizedKeyword) || spot.initial.toLowerCase().includes(normalizedKeyword),
  )
})

function resetAndClose() {
  keyword.value = ''
  emit('close')
}
</script>

<template>
  <view v-if="visible" class="picker-layer">
    <view class="picker-mask" @click="resetAndClose"></view>

    <view class="picker-sheet">
      <view class="picker-handle"></view>

      <view class="picker-head">
        <view>
          <text class="picker-title">选择景点</text>
          <text class="picker-subtitle">搜索后点击景点名称即可插入段落</text>
        </view>
        <view class="picker-close" @click="resetAndClose">
          <text class="picker-close-text">关闭</text>
        </view>
      </view>

      <view class="picker-search">
        <text class="picker-search-icon">⌕</text>
        <input
          v-model="keyword"
          class="picker-search-input"
          maxlength="20"
          placeholder="搜索景点名称"
          placeholder-class="picker-search-placeholder"
        />
      </view>

      <scroll-view show-scrollbar="false" scroll-y class="picker-list">
        <view v-if="visibleSpots.length" class="picker-grid">
          <view
            v-for="spot in visibleSpots"
            :key="spot.id"
            class="picker-chip"
            @click="emit('select-spot', spot)"
          >
            <text class="picker-chip-name">{{ spot.name }}</text>
            <text class="picker-chip-initial">{{ spot.initial }}</text>
          </view>
        </view>

        <view v-else class="picker-empty">
          <text class="picker-empty-title">没有匹配的景点</text>
          <text class="picker-empty-subtitle">换一个关键词试试</text>
        </view>
      </scroll-view>
    </view>
  </view>
</template>

<style scoped>
.picker-layer {
  position: fixed;
  inset: 0;
  z-index: 30;
}

.picker-mask {
  position: absolute;
  inset: 0;
  background: rgba(10, 18, 29, 0.32);
}

.picker-sheet {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  height: 72vh;
  border-radius: 36rpx 36rpx 0 0;
  background: var(--app-surface-strong);
  box-shadow: 0 -18rpx 44rpx var(--app-shadow-color);
  display: flex;
  flex-direction: column;
  padding: 18rpx 28rpx calc(24rpx + env(safe-area-inset-bottom));
  box-sizing: border-box;
}

.picker-handle {
  width: 92rpx;
  height: 10rpx;
  margin: 0 auto 22rpx;
  border-radius: 999rpx;
  background: rgba(120, 174, 232, 0.28);
}

.picker-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16rpx;
}

.picker-title {
  display: block;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 34rpx;
  color: var(--app-text);
}

.picker-subtitle {
  display: block;
  margin-top: 10rpx;
  font-size: 22rpx;
  line-height: 1.45;
  color: var(--app-text-muted);
}

.picker-close {
  min-width: 96rpx;
  height: 54rpx;
  padding: 0 18rpx;
  border-radius: 18rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--app-surface-panel);
}

.picker-close-text {
  font-size: 22rpx;
  color: var(--app-primary);
}

.picker-search {
  margin-top: 22rpx;
  height: 82rpx;
  border-radius: 24rpx;
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 0 24rpx;
  background: var(--app-surface-panel);
  border: 1rpx solid var(--app-border);
}

.picker-search-icon {
  font-size: 30rpx;
  color: var(--app-text-soft);
}

.picker-search-input {
  flex: 1;
  height: 100%;
  font-size: 28rpx;
  color: var(--app-text);
}

.picker-search-placeholder {
  color: var(--app-text-soft);
}

.picker-list {
  flex: 1;
  min-height: 0;
  margin-top: 22rpx;
}

.picker-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14rpx;
  padding-bottom: 20rpx;
}

.picker-chip {
  min-height: 106rpx;
  padding: 20rpx 22rpx;
  border-radius: 24rpx;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 12rpx;
  background: var(--app-surface-panel);
  box-shadow: 0 10rpx 20rpx var(--app-shadow-color);
}

.picker-chip-name {
  font-size: 28rpx;
  line-height: 1.35;
  color: var(--app-text);
}

.picker-chip-initial {
  font-size: 20rpx;
  letter-spacing: 2rpx;
  text-transform: uppercase;
  color: var(--app-text-soft);
}

.picker-empty {
  padding-top: 120rpx;
  text-align: center;
}

.picker-empty-title {
  display: block;
  font-size: 28rpx;
  color: var(--app-text-muted);
}

.picker-empty-subtitle {
  display: block;
  margin-top: 12rpx;
  font-size: 22rpx;
  color: var(--app-text-soft);
}
</style>


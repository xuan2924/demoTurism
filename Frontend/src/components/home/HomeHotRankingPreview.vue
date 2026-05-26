<script setup lang="ts">
import { computed } from 'vue'

import type { HomeHotPreviewItem } from './home.types'

const props = defineProps<{
  items: HomeHotPreviewItem[]
  loading: boolean
  errorMessage: string
}>()

const emit = defineEmits<{
  (event: 'retry'): void
  (event: 'view-more'): void
  (event: 'open-detail', spotId: number): void
}>()

const previewItems = computed(() => props.items.slice(0, 4))
</script>

<template>
  <view class="ranking">
    <view class="ranking-head">
      <view class="ranking-copy">
        <text class="ranking-title">景区热点榜</text>
      </view>
      <view class="ranking-more" @click="emit('view-more')">
        <text class="ranking-more-text">更多</text>
      </view>
    </view>

    <view v-if="loading && !items.length" class="ranking-state">
      <text class="ranking-state-title">正在整理今天的热门景点</text>
      <text class="ranking-state-sub">稍等片刻，系统正在刷新城市热度。</text>
    </view>

    <view v-else-if="errorMessage" class="ranking-state">
      <text class="ranking-state-title">{{ errorMessage }}</text>
      <text class="ranking-state-sub">网络恢复后再试一次，或者直接查看完整榜单。</text>
      <view class="ranking-retry" @click="emit('retry')">
        <text class="ranking-retry-text">重新加载</text>
      </view>
    </view>

    <view v-else-if="!items.length" class="ranking-state">
      <text class="ranking-state-title">还没有可展示的热门景点</text>
      <text class="ranking-state-sub">稍后回来看看，榜单会随着数据更新。</text>
    </view>

    <template v-else>
      <view class="ranking-list">
        <view
          v-for="item in previewItems"
          :key="item.id"
          class="ranking-row"
          @click="emit('open-detail', item.id)"
        >
          <image class="ranking-row-image" :src="item.imageUrl" mode="aspectFill" />
          <view class="ranking-row-copy">
            <view class="ranking-row-head">
              <text class="ranking-row-title">{{ item.name }}</text>
              <text class="ranking-row-rank">#{{ item.rank }}</text>
            </view>
            <text v-if="item.description" class="ranking-row-description">{{ item.description }}</text>
            <text class="ranking-row-meta">{{ item.metaText }}</text>
          </view>
        </view>
      </view>
    </template>
  </view>
</template>

<style scoped>
.ranking {
  width: 100%;
  height: 100%;
  min-height: 0;
  padding: 18rpx;
  border-radius: 28rpx;
  background: var(--app-surface-elevated);
  box-shadow: 0 10rpx 26rpx var(--app-shadow-color);
  border: 1rpx solid var(--app-border);
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
}

.ranking-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12rpx;
}

.ranking-copy {
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.ranking-title {
  margin-top: 0;
  font-size: 34rpx;
  line-height: 1.25;
  color: var(--home-ranking-title);
  font-weight: var(--home-section-weight);
}

.ranking-more {
  min-height: 48rpx;
  padding: 0 18rpx;
  border-radius: 999rpx;
  background: var(--app-primary-soft);
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.ranking-more-text {
  font-size: 22rpx;
  color: var(--home-ranking-more-text);
  line-height: 1;
}

.ranking-state {
  margin-top: 16rpx;
  padding: 24rpx 22rpx;
  border-radius: 28rpx;
  background: var(--app-surface-overlay);
}

.ranking-state-title,
.ranking-state-sub {
  display: block;
}

.ranking-state-title {
  font-size: 28rpx;
  line-height: 1.35;
  color: var(--home-ranking-state-title);
  font-weight: var(--home-item-weight);
}

.ranking-state-sub {
  margin-top: 8rpx;
  font-size: 24rpx;
  line-height: 1.5;
  color: var(--home-ranking-state-sub);
}

.ranking-retry {
  margin-top: 16rpx;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 54rpx;
  padding: 0 22rpx;
  border-radius: 999rpx;
  background: var(--app-primary);
}

.ranking-retry-text {
  font-size: 24rpx;
  font-weight: 700;
  color: #f4f9ff;
  line-height: 1;
}

.ranking-list {
  margin-top: 8rpx;
  display: flex;
  flex-direction: column;
  gap: 6rpx;
  flex: 1;
  min-height: 0;
}

.ranking-row {
  flex: 1 1 0;
  display: grid;
  grid-template-columns: 88rpx minmax(0, 1fr);
  gap: 12rpx;
  align-items: center;
  padding: 8rpx 10rpx;
  border-radius: 18rpx;
  background: var(--app-surface-soft);
  min-height: 0;
  box-sizing: border-box;
  cursor: pointer;
}

.ranking-row-image {
  width: 88rpx;
  height: 88rpx;
  border-radius: 18rpx;
  background: var(--app-primary-soft);
}

.ranking-row-copy {
  min-width: 0;
}

.ranking-row-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12rpx;
}

.ranking-row-title,
.ranking-row-rank,
.ranking-row-description,
.ranking-row-meta {
  display: block;
}

.ranking-row-title {
  font-size: 29rpx;
  line-height: 1.28;
  color: var(--home-ranking-row-title);
  font-weight: var(--home-item-weight);
  min-width: 0;
  flex: 1;
}

.ranking-row-rank {
  flex-shrink: 0;
  padding: 5rpx 12rpx;
  border-radius: 999rpx;
  background: var(--app-primary-soft);
  font-size: 20rpx;
  line-height: 1.2;
  color: var(--home-ranking-row-rank-text);
  font-weight: var(--home-chip-weight);
}

.ranking-row-description {
  margin-top: 6rpx;
  font-size: 23rpx;
  line-height: 1.38;
  color: var(--home-ranking-row-desc);
  white-space: normal;
  display: -webkit-box;
  overflow: hidden;
  text-overflow: ellipsis;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
}

.ranking-row-meta {
  margin-top: 6rpx;
  font-size: 22rpx;
  line-height: 1.35;
  color: var(--home-ranking-row-meta);
}
</style>

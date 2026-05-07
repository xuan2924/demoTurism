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
}>()

const previewItems = computed(() => props.items.slice(0, 3))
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
        <view v-for="item in previewItems" :key="item.id" class="ranking-row">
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
  padding: 18rpx;
  border-radius: 28rpx;
  background: rgba(251, 253, 255, 0.98);
  box-shadow: 0 8rpx 20rpx rgba(115, 146, 190, 0.08);
  border: 1rpx solid rgba(210, 222, 242, 0.9);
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
  font-size: 30rpx;
  color: #2f4f7f;
  font-weight: 700;
}

.ranking-more {
  padding: 8rpx 14rpx;
  border-radius: 999rpx;
  background: #eef4fd;
  flex-shrink: 0;
}

.ranking-more-text {
  font-size: 18rpx;
  color: #6d84a9;
  line-height: 1;
}

.ranking-state {
  margin-top: 12rpx;
  padding: 20rpx 18rpx;
  border-radius: 28rpx;
  background: rgba(255, 255, 255, 0.82);
}

.ranking-state-title,
.ranking-state-sub {
  display: block;
}

.ranking-state-title {
  font-size: 22rpx;
  color: #244a89;
  font-weight: 700;
}

.ranking-state-sub {
  margin-top: 8rpx;
  font-size: 18rpx;
  line-height: 1.5;
  color: #657da5;
}

.ranking-retry {
  margin-top: 14rpx;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 10rpx 16rpx;
  border-radius: 999rpx;
  background: #1f68d6;
}

.ranking-retry-text {
  font-size: 16rpx;
  font-weight: 700;
  color: #f4f9ff;
  line-height: 1;
}

.ranking-list {
  margin-top: 10rpx;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.ranking-row {
  display: grid;
  grid-template-columns: 84rpx minmax(0, 1fr);
  gap: 12rpx;
  align-items: center;
  padding: 12rpx;
  border-radius: 18rpx;
  background: #f7faff;
}

.ranking-row-image {
  width: 84rpx;
  height: 84rpx;
  border-radius: 16rpx;
  background: #dfeaf8;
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
  font-size: 24rpx;
  line-height: 1.25;
  color: #2f4f7f;
  font-weight: 700;
  min-width: 0;
  flex: 1;
}

.ranking-row-rank {
  flex-shrink: 0;
  padding: 4rpx 12rpx;
  border-radius: 999rpx;
  background: #eef4fd;
  font-size: 16rpx;
  line-height: 1.2;
  color: #5f7fb0;
  font-weight: 700;
}

.ranking-row-description {
  margin-top: 4rpx;
  font-size: 18rpx;
  line-height: 1.35;
  color: #7387a6;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.ranking-row-meta {
  margin-top: 4rpx;
  font-size: 18rpx;
  line-height: 1.35;
  color: #8192aa;
}
</style>

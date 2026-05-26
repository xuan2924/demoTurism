<script setup lang="ts">
import SpotReviewCard from './SpotReviewCard.vue'

import type { SpotReviewItem } from '../../utils/spot-api'

defineProps<{
  items: SpotReviewItem[]
  loading: boolean
  hasMore: boolean
  errorMessage: string
}>()

const emit = defineEmits<{
  (event: 'load-more'): void
  (event: 'retry'): void
  (event: 'open-note', noteId: number): void
}>()
</script>

<template>
  <view class="feed">
    <view class="feed-head">
      <text class="feed-title">游客评论</text>
    </view>

    <view v-if="loading && !items.length" class="feed-state">
      <text class="feed-state-title">评论加载中</text>
      <text class="feed-state-subtitle">正在整理这个景区的公开游记片段。</text>
    </view>

    <view v-else-if="errorMessage && !items.length" class="feed-state">
      <text class="feed-state-title">{{ errorMessage }}</text>
      <text class="feed-state-subtitle">评论暂时没拉起来，可以重试当前景区评论区。</text>
      <view class="feed-action" @click="emit('retry')">
        <text class="feed-action-text">重试</text>
      </view>
    </view>

    <view v-else-if="!items.length" class="feed-state">
      <text class="feed-state-title">还没有公开评论</text>
      <text class="feed-state-subtitle">这个景区暂时没有被公开游记引用的评论段落。</text>
    </view>

    <view v-else class="feed-list">
      <SpotReviewCard
        v-for="review in items"
        :key="review.id"
        :review="review"
        @open-note="emit('open-note', $event)"
      />

      <view v-if="errorMessage" class="feed-inline-error">
        <text class="feed-inline-error-text">{{ errorMessage }}</text>
        <view class="feed-inline-action" @click="emit('retry')">
          <text class="feed-inline-action-text">重试评论</text>
        </view>
      </view>

      <view v-else-if="hasMore" class="feed-loadmore">
        <view class="feed-action" :class="{ 'is-disabled': loading }" @click="emit('load-more')">
          <text class="feed-action-text">{{ loading ? '加载中...' : '查看更多评论' }}</text>
        </view>
      </view>

      <view v-else class="feed-end">
        <text class="feed-end-text">评论已全部展示</text>
      </view>
    </view>
  </view>
</template>

<style scoped>
.feed {
  margin-top: 24rpx;
  display: flex;
  flex-direction: column;
  gap: 18rpx;
}

.feed-head {
  display: flex;
  flex-direction: column;
  gap: 0;
}

.feed-title {
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 34rpx;
  color: var(--spot-ink-strong);
}

.feed-state,
.feed-inline-error {
  padding: 24rpx;
  border-radius: 24rpx;
  background: var(--app-surface-overlay);
  border: 1rpx solid var(--spot-border);
}

.feed-state-title,
.feed-state-subtitle,
.feed-inline-error-text,
.feed-end-text {
  display: block;
}

.feed-state-title {
  font-size: 28rpx;
  font-weight: 700;
  color: var(--spot-ink);
}

.feed-state-subtitle {
  margin-top: 10rpx;
  font-size: 24rpx;
  line-height: 1.5;
  color: var(--spot-muted);
}

.feed-list {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.feed-action,
.feed-inline-action {
  margin-top: 16rpx;
  min-height: 56rpx;
  padding: 0 20rpx;
  border-radius: 999rpx;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, var(--app-primary) 0%, var(--app-primary-strong) 100%);
}

.feed-action.is-disabled {
  opacity: 0.72;
}

.feed-action-text,
.feed-inline-action-text {
  font-size: 23rpx;
  line-height: 1;
  font-weight: 700;
  color: #f4f9ff;
}

.feed-inline-error-text,
.feed-end-text {
  font-size: 23rpx;
  line-height: 1.5;
  color: var(--spot-muted-strong);
}

.feed-loadmore {
  display: flex;
  justify-content: center;
}

.feed-end {
  padding: 8rpx 0 2rpx;
  display: flex;
  justify-content: center;
}

.feed-end-text {
  text-align: center;
}
</style>

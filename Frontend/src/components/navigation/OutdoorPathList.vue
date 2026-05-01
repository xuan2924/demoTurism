<script setup lang="ts">
import type { PathListItem } from './navigation.types'

defineProps<{
  items: PathListItem[]
}>()
</script>

<template>
  <view class="path-card">
    <view v-if="items.length === 0" class="path-empty">
      <text class="path-empty-text">请选择起点和终点后计算路线</text>
    </view>

    <view v-else class="path-list">
      <view v-for="item in items" :key="item.idx" class="path-row">
        <view class="path-index" :style="{ background: item.color }">
          {{ item.idx }}
        </view>
        <view class="path-main">
          <text class="path-name">{{ item.name }}</text>
          <text class="path-meta" :style="{ color: item.color }">{{ item.meta }}</text>
          <view v-if="item.details?.length" class="path-detail-list">
            <view v-for="detail in item.details" :key="detail.key" class="path-detail-row">
              <text class="path-detail-name">{{ detail.name }}</text>
              <text class="path-detail-meta">{{ detail.meta }}</text>
            </view>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<style scoped>
.path-card {
  display: flex;
  flex-direction: column;
  gap: 18rpx;
  padding: 24rpx;
  border-radius: 32rpx;
  background: linear-gradient(180deg, rgba(250, 252, 255, 0.98), rgba(244, 248, 255, 0.98));
  border: 1rpx solid rgba(216, 225, 243, 0.95);
  box-shadow: 0 18rpx 32rpx rgba(44, 94, 182, 0.07);
}

.path-empty {
  min-height: 220rpx;
  padding: 20rpx;
  border-radius: 28rpx;
  background:
    linear-gradient(180deg, rgba(245, 249, 255, 0.92), rgba(240, 246, 255, 0.98));
  border: 1rpx dashed rgba(135, 170, 231, 0.46);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 14rpx;
  text-align: center;
}

.path-empty-text {
  font-size: 24rpx;
  line-height: 1.5;
  color: #7e8c84;
}

.path-list {
  display: flex;
  flex-direction: column;
  gap: 14rpx;
}

.path-row {
  display: flex;
  align-items: flex-start;
  gap: 16rpx;
  padding: 16rpx 0;
  border-bottom: 1rpx solid rgba(222, 230, 225, 0.9);
}

.path-row:last-child {
  padding-bottom: 0;
  border-bottom: none;
}

.path-index {
  width: 40rpx;
  height: 40rpx;
  border-radius: 14rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  color: #ffffff;
  font-size: 22rpx;
  font-weight: 700;
  box-shadow: 0 10rpx 18rpx rgba(59, 130, 246, 0.18);
}

.path-main {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.path-detail-list {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
  margin-top: 4rpx;
  padding: 12rpx 14rpx;
  border-radius: 20rpx;
  background: rgba(236, 242, 251, 0.72);
}

.path-detail-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16rpx;
}

.path-name,
.path-meta,
.path-detail-name,
.path-detail-meta {
  display: block;
  white-space: normal;
  word-break: break-all;
}

.path-name {
  font-size: 26rpx;
  line-height: 1.4;
  color: #20332a;
  font-weight: 600;
}

.path-meta {
  font-size: 22rpx;
  line-height: 1.35;
}

.path-detail-name {
  flex: 1;
  font-size: 22rpx;
  line-height: 1.4;
  color: #35507b;
}

.path-detail-meta {
  flex-shrink: 0;
  font-size: 20rpx;
  line-height: 1.4;
  color: #60748f;
}
</style>

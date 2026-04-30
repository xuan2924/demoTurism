<script setup lang="ts">
import { computed } from 'vue'

import { useHomeHotRanking } from '../../composables/useHomeHotRanking'
import { getAuthSession } from '../../utils/auth-api'
import { getSpotImageUrl, type HomeHotRankingItem } from '../../utils/spot-api'

interface HotCardItem extends HomeHotRankingItem {
  rank: number
  subtitle: string
  imageUrl: string
}

const actions = [
  { icon: '/static/icons/chip-nearby.svg', text: '附近' },
  { icon: '/static/icons/chip-diary.svg', text: '日记' },
  { icon: '/static/icons/chip-food.svg', text: '美食' },
]

const {
  hotRankingItems,
  isLoading,
  errorMessage,
  formatRatingSummary,
} = useHomeHotRanking(3)

const hotList = computed<HotCardItem[]>(() => hotRankingItems.value.map((item, index) => ({
  ...item,
  rank: index + 1,
  subtitle: formatRatingSummary(item),
  imageUrl: getSpotImageUrl(item.id),
})))

function handleAvatarClick() {
  if (getAuthSession()) {
    uni.navigateTo({ url: '/pages/profile/index' })
    return
  }

  uni.navigateTo({ url: '/pages/login/index' })
}

function openHotRankingPage() {
  uni.navigateTo({ url: '/pages/index/hot-ranking' })
}
</script>

<template>
  <view class="page">
    <view class="top-area">
      <view class="menu-btn">
        <view class="menu-line"></view>
        <view class="menu-line"></view>
        <view class="menu-line"></view>
      </view>
      <view class="search-bar">
        <view class="search-icon">
          <view class="search-circle"></view>
          <view class="search-handle"></view>
        </view>
      </view>
      <view class="avatar" @click="handleAvatarClick"></view>
    </view>

    <view class="welcome">
      <text class="hello">用户，你好</text>
      <text class="title">接下来要做些什么？</text>
    </view>

    <view class="quick-actions">
      <view class="action-chip" v-for="item in actions" :key="item.text">
        <image class="chip-icon" :src="item.icon" mode="aspectFit" />
        <text class="chip-text">{{ item.text }}</text>
      </view>
    </view>

    <view class="hot-card">
      <text class="hot-title">景点热门榜</text>
      <view v-if="isLoading && !hotList.length" class="hot-empty">
        <text class="hot-empty-text">加载中...</text>
      </view>
      <view v-else-if="errorMessage" class="hot-empty">
        <text class="hot-empty-text">{{ errorMessage }}</text>
      </view>
      <view v-else-if="!hotList.length" class="hot-empty">
        <text class="hot-empty-text">暂无热门景点</text>
      </view>
      <template v-else>
        <view class="hot-item" v-for="item in hotList" :key="item.id">
          <view class="rank">{{ item.rank }}</view>
          <view class="item-main">
            <text class="item-title">{{ item.name }}</text>
            <text class="item-sub">{{ item.subtitle }}</text>
          </view>
          <image class="item-cover" :src="item.imageUrl" mode="aspectFill" />
        </view>
        <view class="more-row" @click="openHotRankingPage">
          <text class="more-text">查看更多</text>
          <text class="more-arrow">›</text>
        </view>
      </template>
    </view>

    <view class="ai-card">
      <text class="ai-placeholder">问问万能的AI</text>
      <view class="ai-actions">
        <view class="left-actions">
          <image class="action-svg plus-svg" src="/static/icons/plus.svg" mode="aspectFit" />
          <image class="action-svg sliders-svg" src="/static/icons/sliders.svg" mode="aspectFit" />
        </view>
        <view class="right-actions">
          <view class="circle-btn"><image class="circle-svg" src="/static/icons/mic.svg" mode="aspectFit" /></view>
          <view class="circle-btn"><image class="circle-svg" src="/static/icons/send.svg" mode="aspectFit" /></view>
        </view>
      </view>
    </view>

    <view class="tabbar">
      <view class="tabbar-bg"></view>
      <view class="tab-item active">
        <image class="tab-icon" src="/static/icons/home-active.svg" mode="aspectFit" />
        <text class="tab-text active">首页</text>
      </view>
      <view class="tab-item">
        <image class="tab-icon" src="/static/icons/nav.svg" mode="aspectFit" />
        <text class="tab-text">导航</text>
      </view>
      <view class="tab-item">
        <image class="tab-icon" src="/static/icons/trip.svg" mode="aspectFit" />
        <text class="tab-text">我的行程</text>
      </view>
      <view class="tab-item">
        <image class="tab-icon" src="/static/icons/location.svg" mode="aspectFit" />
        <text class="tab-text">发现</text>
      </view>
    </view>
  </view>
</template>

<style scoped>
:global(html),
:global(body),
:global(#app) {
  height: 100%;
  overflow: hidden;
}

:global(body) {
  margin: 0;
}

.page {
  height: 100vh;
  background: #e7edf1;
  padding: calc(var(--status-bar-height) + 46rpx) 45rpx calc(170rpx + env(safe-area-inset-bottom));
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.top-area {
  display: grid;
  grid-template-columns: 72rpx minmax(0, 1fr) 72rpx;
  align-items: center;
  column-gap: 16rpx;
  width: 100%;
}

.menu-btn {
  width: 72rpx;
  height: 72rpx;
  border-radius: 50%;
  border: 2rpx solid rgba(188, 188, 188, 0.9);
  box-sizing: border-box;
  background: rgba(255, 255, 255, 0.14);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8rpx;
  flex-shrink: 0;
}

.menu-line {
  width: 26rpx;
  height: 4rpx;
  border-radius: 999rpx;
  background: #3c3c3c;
}

.search-bar {
  width: 390rpx;
  height: 72rpx;
  border-radius: 36rpx;
  border: 2rpx solid rgba(183, 183, 183, 0.95);
  background: rgba(255, 255, 255, 0.18);
  box-sizing: border-box;
  padding: 0 24rpx;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  justify-self: center;
}

.search-icon {
  position: relative;
  width: 46rpx;
  height: 46rpx;
}

.search-circle {
  position: absolute;
  left: 0;
  top: 0;
  width: 34rpx;
  height: 34rpx;
  border: 4rpx solid #4a4d52;
  border-radius: 50%;
  box-sizing: border-box;
}

.search-handle {
  position: absolute;
  right: 3rpx;
  bottom: 3rpx;
  width: 7rpx;
  height: 20rpx;
  border-radius: 999rpx;
  background: #4a4d52;
  transform: rotate(-45deg);
  transform-origin: center;
}

.avatar {
  width: 72rpx;
  height: 72rpx;
  border-radius: 50%;
  border: 2rpx solid #8fd2ff;
  background: radial-gradient(circle at 34% 30%, #c8f0ff 0%, #8cd0ff 58%, #65bef4 100%);
  box-shadow: 0 8rpx 14rpx rgba(126, 198, 243, 0.2), inset 0 6rpx 10rpx rgba(245, 252, 255, 0.5);
  flex-shrink: 0;
}

.welcome {
  margin-top: 132rpx;
}

.hello,
.title {
  display: block;
  color: #000;
}

.hello {
  font-size: 40rpx;
  line-height: 54rpx;
  font-weight: 500;
}

.title {
  margin-top: 8rpx;
  font-size: 60rpx;
  line-height: 82rpx;
  font-weight: 600;
}

.quick-actions {
  margin-top: 64rpx;
  display: flex;
  gap: 18rpx;
  align-items: center;
  justify-content: space-between;
}

.action-chip {
  flex: 1;
  height: 84rpx;
  border-radius: 42rpx;
  border: 2rpx solid #cfcfcf;
  background: rgba(255, 255, 255, 0.9);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10rpx;
  box-sizing: border-box;
  padding: 0 14rpx;
}

.chip-icon {
  width: 36rpx;
  height: 36rpx;
}

.chip-text {
  font-size: 36rpx;
  font-weight: 400;
  color: #111;
  line-height: 1;
  white-space: nowrap;
}

.hot-card {
  margin-top: 70rpx;
  width: 100%;
  border-radius: 37rpx;
  background: #cfeeff;
  box-shadow: none;
  padding: 22rpx 37rpx 30rpx;
  box-sizing: border-box;
}

.hot-title {
  display: block;
  text-align: center;
  font-size: 40rpx;
  line-height: 62rpx;
  color: #111;
  font-weight: 700;
}

.hot-empty {
  margin-top: 28rpx;
  min-height: 168rpx;
  border-radius: 26rpx;
  background: rgba(255, 255, 255, 0.45);
  display: flex;
  align-items: center;
  justify-content: center;
}

.hot-empty-text {
  font-size: 28rpx;
  color: #5e666d;
}

.hot-item {
  margin-top: 24rpx;
  display: flex;
  align-items: flex-start;
}

.rank {
  width: 38rpx;
  height: 38rpx;
  border-radius: 8rpx;
  background: #007aff;
  font-size: 18rpx;
  font-weight: 600;
  color: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
  line-height: 1;
}

.item-main {
  margin-left: 18rpx;
  flex: 1;
  min-width: 0;
}

.item-title,
.item-sub {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.item-title {
  font-size: 36rpx;
  line-height: 44rpx;
  color: #000;
}

.item-sub {
  margin-top: 6rpx;
  font-size: 29rpx;
  line-height: 36rpx;
  color: #5e666d;
}

.item-cover {
  width: 100rpx;
  height: 68rpx;
  border-radius: 14rpx;
  background: linear-gradient(145deg, #c8e6ff 0%, #a8d4f5 50%, #7ec8e3 100%);
  overflow: hidden;
  flex-shrink: 0;
}

.more-row {
  margin-top: 20rpx;
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: center;
  gap: 6rpx;
  color: #007aff;
  line-height: 1;
}

.more-arrow {
  font-size: 32rpx;
  font-weight: 600;
}

.more-text {
  font-size: 26rpx;
  font-weight: 500;
  line-height: 1;
}

.ai-card {
  margin-top: auto;
  width: 100%;
  min-height: 218rpx;
  border-radius: 56rpx;
  background: #ffffff;
  box-shadow: 0 28rpx 72rpx rgba(144, 155, 168, 0.24), 0 0 0 2rpx rgba(239, 242, 246, 0.98), inset 0 1rpx 0 rgba(255, 255, 255, 0.95);
  padding: 34rpx 34rpx 28rpx;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  border: 1rpx solid rgba(242, 244, 247, 0.98);
}

.ai-placeholder {
  font-size: 34rpx;
  font-weight: 400;
  color: #7a7a7a;
  line-height: 1;
}

.ai-actions {
  margin-top: 58rpx;
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
}

.left-actions,
.right-actions {
  display: flex;
  align-items: center;
}

.left-actions {
  gap: 38rpx;
}

.right-actions {
  gap: 16rpx;
}

.action-svg {
  width: 50rpx;
  height: 50rpx;
}

.plus-svg {
  width: 54rpx;
  height: 54rpx;
}

.sliders-svg {
  width: 52rpx;
  height: 52rpx;
}

.circle-btn {
  width: 64rpx;
  height: 64rpx;
  border-radius: 50%;
  border: 2rpx solid #d5d5d5;
  background: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
}

.circle-svg {
  width: 34rpx;
  height: 34rpx;
}

.tabbar {
  position: fixed;
  left: 45rpx;
  right: 45rpx;
  bottom: calc(40rpx + env(safe-area-inset-bottom));
  height: 100rpx;
  z-index: 8;
  display: flex;
  align-items: center;
  justify-content: space-around;
}

.tabbar-bg {
  position: absolute;
  inset: 0;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.78);
  backdrop-filter: blur(20rpx);
  box-shadow: 0 15rpx 50rpx rgba(0, 0, 0, 0.12);
}

.tab-item {
  position: relative;
  z-index: 1;
  flex: 1;
  height: 100rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4rpx;
}

.tab-item.active::before {
  content: '';
  position: absolute;
  left: 8rpx;
  right: 8rpx;
  top: 6rpx;
  bottom: 6rpx;
  border-radius: 999rpx;
  background: #e5f3ff;
}

.tab-icon {
  position: relative;
  z-index: 1;
  width: 44rpx;
  height: 44rpx;
}

.tab-text {
  position: relative;
  z-index: 1;
  font-size: 20rpx;
  line-height: 1;
  font-weight: 500;
  color: #8a8a8a;
  white-space: nowrap;
}

.tab-text.active {
  color: #007aff;
}
</style>

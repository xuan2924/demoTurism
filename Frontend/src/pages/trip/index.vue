<template>
  <view class="page">
    <scroll-view show-scrollbar="false" scroll-y class="content-scroll">
      <view class="scroll-inner">
      <view class="top-row">
        <view class="page-title">
          <text class="title-text">我的行程</text>
          <text class="subtitle-text">规划您的完美旅行</text>
        </view>
        <view class="avatar" @click="uni.navigateTo({ url: '/pages/profile/index' })"></view>
      </view>

      <view class="trip-list">
        <view class="trip-card" v-for="(item, index) in tripCards" :key="index" @click="goDetail(item)">
          <view class="card-left">
            <text class="trip-title">{{ item.title }}</text>
            <view class="trip-tags">
              <view class="tag">
                <text class="tag-text">{{ item.days }}</text>
              </view>
              <view class="tag">
                <text class="tag-text">{{ item.spots }}</text>
              </view>
            </view>
            <view class="card-footer">
              <text class="view-detail">查看详情 →</text>
            </view>
          </view>
          <view class="card-right">
            <view class="trip-image"></view>
          </view>
        </view>
      </view>

      <view class="ai-section">
        <view class="ai-card">
          <view class="ai-content">
            <text class="ai-title">AI智能规划</text>
            <text class="ai-desc">告诉AI您的旅行偏好，自动生成专属行程</text>
          </view>
          <view class="ai-actions">
            <view class="ai-btn"><image class="ai-svg" src="/static/icons/mic.svg" mode="aspectFit" /></view>
            <view class="ai-btn primary"><image class="ai-svg" src="/static/icons/send.svg" mode="aspectFit" /></view>
          </view>
        </view>
      </view>

      <view class="bottom-space"></view>
      </view>
    </scroll-view>

    <view class="tabbar">
      <view class="tabbar-bg"></view>
      <view class="tab-item" :class="{ active: tab.active }" v-for="tab in tabs" :key="tab.text">
        <image class="tab-icon" :src="tab.active ? tab.iconActive : tab.icon" mode="aspectFit" />
        <text class="tab-text" :class="{ active: tab.active }">{{ tab.text }}</text>
      </view>
    </view>

  </view>
</template>

<script setup lang="ts">
interface TripCard {
  title: string
  days: string
  spots: string
}

interface TabItem {
  text: string
  icon: string
  iconActive: string
  active: boolean
}

const tripCards: TripCard[] = [
  { title: '北京三日深度游', days: '3天2晚', spots: '8个景点' },
  { title: '京郊周末放松', days: '2天1晚', spots: '5个景点' },
  { title: '文化探索之旅', days: '5天4晚', spots: '12个景点' },
]

const tabs: TabItem[] = [
  { text: '首页', icon: '/static/icons/home.svg', iconActive: '/static/icons/home-active.svg', active: false },
  { text: '导航', icon: '/static/icons/nav.svg', iconActive: '/static/icons/nav-active.svg', active: false },
  { text: '我的行程', icon: '/static/icons/trip.svg', iconActive: '/static/icons/trip-active.svg', active: true },
  { text: '发现', icon: '/static/icons/location.svg', iconActive: '/static/icons/location-active.svg', active: false },
]

function goDetail(item: TripCard) {
  uni.navigateTo({
    url: `/pages/trip/detail?data=${encodeURIComponent(JSON.stringify(item))}`
  })
}
</script>

<style scoped>
.page {
  position: relative;
  height: 100vh;
  background: #E7EDF1;
}

.content-scroll {
  height: 100%;
}

.scroll-inner {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
}

.top-row {
  margin: calc(var(--status-bar-height) + 40rpx) 45rpx 0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.page-title {
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}

.title-text {
  font-size: 48rpx;
  font-weight: 700;
  color: #333;
  letter-spacing: 1rpx;
}

.subtitle-text {
  font-size: 26rpx;
  color: #8A8A8A;
}

.avatar {
  width: 80rpx;
  height: 80rpx;
  border-radius: 50%;
  border: 3rpx solid #a7d6ff;
  box-sizing: border-box;
  background: radial-gradient(circle at 35% 30%, #d9f4ff 0%, #89d7ff 68%, #5ab7f5 100%);
  box-shadow: 0 4rpx 12rpx rgba(140, 215, 255, 0.3);
}

.trip-list {
  margin: 40rpx 45rpx 0;
  display: flex;
  flex-direction: column;
  gap: 28rpx;
}

.trip-card {
  width: 100%;
  min-height: 240rpx;
  border-radius: 16rpx;
  background: #FFFFFF;
  box-shadow: 0 4rpx 16rpx rgba(0, 122, 255, 0.08);
  display: flex;
  overflow: hidden;
}

.card-left {
  flex: 1;
  padding: 32rpx;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.trip-title {
  font-size: 36rpx;
  font-weight: 600;
  color: #333;
  line-height: 1.3;
}

.trip-tags {
  display: flex;
  gap: 12rpx;
  margin-top: 16rpx;
}

.tag {
  padding: 8rpx 16rpx;
  background: #E7EDF1;
  border-radius: 20rpx;
}

.tag-text {
  font-size: 22rpx;
  color: #007AFF;
  font-weight: 500;
}

.card-footer {
  margin-top: 16rpx;
}

.view-detail {
  font-size: 26rpx;
  color: #007AFF;
  font-weight: 500;
}

.card-right {
  width: 200rpx;
  padding: 20rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.trip-image {
  width: 160rpx;
  height: 160rpx;
  border-radius: 16rpx;
  background: linear-gradient(135deg, #E7EDF1 0%, #D0E4F5 50%, #B8DAF5 100%);
}

.ai-section {
  margin: 40rpx 45rpx 0;
}

.ai-card {
  background: #FFFFFF;
  border-radius: 16rpx;
  padding: 32rpx;
  box-shadow: 0 4rpx 16rpx rgba(0, 122, 255, 0.08);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.ai-content {
  flex: 1;
}

.ai-title {
  font-size: 32rpx;
  font-weight: 600;
  color: #333;
  display: block;
}

.ai-desc {
  font-size: 24rpx;
  color: #8A8A8A;
  margin-top: 8rpx;
  display: block;
  line-height: 1.4;
}

.ai-actions {
  display: flex;
  gap: 16rpx;
}

.ai-btn {
  width: 72rpx;
  height: 72rpx;
  border-radius: 50%;
  background: #E7EDF1;
  display: flex;
  align-items: center;
  justify-content: center;
}

.ai-btn.primary {
  background: #007AFF;
}

.ai-svg {
  width: 32rpx;
  height: 32rpx;
}

.bottom-space {
  height: calc(170rpx + env(safe-area-inset-bottom));
}

.tabbar {
  position: fixed;
  left: 45rpx;
  right: 45rpx;
  bottom: calc(40rpx + env(safe-area-inset-bottom));
  height: 100rpx;
  display: flex;
  align-items: center;
  justify-content: space-around;
  z-index: 100;
}

.tabbar-bg {
  position: absolute;
  inset: 0;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  box-shadow: 0 8rpx 32rpx rgba(0, 122, 255, 0.12);
}

.tab-item {
  position: relative;
  z-index: 1;
  flex: 1;
  height: 100rpx;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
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
  background: #E5F3FF;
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
  color: #8A8A8A;
  white-space: nowrap;
}

.tab-text.active {
  color: #007AFF;
}

</style>


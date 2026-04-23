<template>
  <view class="page">
    <scroll-view scroll-y class="content-scroll">
      <view class="scroll-inner">
      <view class="top-row">
        <view class="add-btn">
          <view class="add-line vertical"></view>
          <view class="add-line horizontal"></view>
        </view>
        <view class="avatar" @click="uni.navigateTo({ url: '/pages/profile/index' })"></view>
      </view>

      <view class="trip-list">
        <view class="trip-card" v-for="(item, index) in tripCards" :key="index">
          <text class="trip-title">{{ item.title }}</text>
          <view class="trip-meta">
            <view class="trip-meta-line"></view>
            <view class="trip-meta-texts">
              <text class="trip-meta-text">{{ item.days }}</text>
              <text class="trip-meta-text">{{ item.spots }}</text>
            </view>
          </view>
          <view class="trip-image"></view>
        </view>
      </view>

      <view class="ai-bar">
        <text class="ai-text">AI智能规划行程</text>
        <view class="ai-actions">
          <view class="ai-btn"><image class="ai-svg" src="/static/icons/mic.svg" mode="aspectFit" /></view>
          <view class="ai-btn"><image class="ai-svg" src="/static/icons/send.svg" mode="aspectFit" /></view>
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
  { title: '北京邮电大学3个月游', days: '4天3晚', spots: '100个地点' },
  { title: '北京邮电大学3个月游', days: '4天3晚', spots: '100个地点' },
  { title: '北京邮电大学3个月游', days: '4天3晚', spots: '100个地点' },
]

const tabs: TabItem[] = [
  { text: '首页', icon: '/static/icons/home.svg', iconActive: '/static/icons/home-active.svg', active: false },
  { text: '导航', icon: '/static/icons/nav.svg', iconActive: '/static/icons/nav-active.svg', active: false },
  { text: '我的行程', icon: '/static/icons/trip.svg', iconActive: '/static/icons/trip-active.svg', active: true },
  { text: '发现', icon: '/static/icons/location.svg', iconActive: '/static/icons/location-active.svg', active: false },
]
</script>

<style scoped>
.page {
  position: relative;
  height: 100vh;
  background: #e7edf1;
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
  margin: calc(var(--status-bar-height) + 51rpx) 45rpx 0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.add-btn {
  width: 75rpx;
  height: 75rpx;
  border-radius: 50%;
  border: 2rpx solid #cbcbcb;
  background: rgba(235, 235, 235, 0.47);
  position: relative;
}

.add-line {
  position: absolute;
  left: 50%;
  top: 50%;
  background: #333333;
}

.add-line.vertical {
  width: 4rpx;
  height: 26rpx;
  transform: translate(-50%, -50%);
}

.add-line.horizontal {
  width: 26rpx;
  height: 4rpx;
  transform: translate(-50%, -50%);
}

.avatar {
  width: 75rpx;
  height: 75rpx;
  border-radius: 50%;
  border: 2rpx solid #a7d6ff;
  box-sizing: border-box;
  background:
    radial-gradient(circle at 35% 35%, rgba(217, 244, 255, 1) 0%, rgba(137, 215, 255, 1) 72%, rgba(90, 183, 245, 1) 100%);
  box-shadow: 0 7rpx 14rpx rgba(140, 215, 255, 0.3), inset 0 7rpx 18rpx rgba(97, 202, 255, 0.83);
}

.trip-list {
  margin: 31rpx 41rpx 0;
  display: flex;
  flex-direction: column;
  gap: 22rpx;
}

.trip-card {
  width: 100%;
  height: 274rpx;
  border-radius: 28rpx;
  background: #ffffff;
  box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.08);
  position: relative;
  overflow: hidden;
}

.trip-title {
  display: block;
  margin: 45rpx 0 0 45rpx;
  font-size: 45rpx;
  line-height: 54rpx;
  font-weight: 600;
  color: #000000;
}

.trip-meta {
  margin: 36rpx 0 0 45rpx;
  display: flex;
  align-items: center;
}

.trip-meta-line {
  width: 4rpx;
  height: 76rpx;
  background: #d0d0d0;
  border-radius: 4rpx;
}

.trip-meta-texts {
  margin-left: 16rpx;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.trip-meta-text {
  display: block;
  font-size: 30rpx;
  line-height: 35rpx;
  font-weight: 600;
  color: #727272;
}

.trip-image {
  position: absolute;
  right: 29rpx;
  bottom: -18rpx;
  width: 251rpx;
  height: 167rpx;
  border-radius: 19rpx;
  transform: rotate(15deg);
  background:
    linear-gradient(180deg, rgba(20, 160, 245, 0.95) 0%, rgba(117, 188, 236, 0.85) 39%, rgba(244, 186, 120, 0.78) 100%),
    linear-gradient(160deg, rgba(75, 84, 97, 0.65) 0 36%, rgba(220, 230, 238, 0.18) 36% 100%);
}

.ai-bar {
  width: auto;
  height: 90rpx;
  margin: auto 45rpx 0;
  border-radius: 28rpx;
  background: #ffffff;
  box-shadow: 0 0 32rpx rgba(0, 0, 0, 0.25);
  box-sizing: border-box;
  padding: 0 32rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.ai-text {
  font-size: 30rpx;
  line-height: 41rpx;
  font-weight: 400;
  color: #727272;
}

.ai-actions {
  display: flex;
  align-items: center;
  gap: 20rpx;
}

.ai-btn {
  width: 56rpx;
  height: 56rpx;
  border-radius: 50%;
  border: 2rpx solid #c0c0c0;
  background: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
}

.ai-svg {
  width: 30rpx;
  height: 30rpx;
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
  z-index: 10;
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

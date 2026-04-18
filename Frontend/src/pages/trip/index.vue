<template>
  <view class="page">
    <scroll-view scroll-y class="content-scroll">
      <view class="status-bar">
        <text class="status-time">9:41</text>
        <view class="status-icons">
          <view class="signal">
            <view class="signal-bar"></view>
            <view class="signal-bar"></view>
            <view class="signal-bar"></view>
          </view>
          <view class="wifi"></view>
          <view class="battery"></view>
        </view>
      </view>

      <view class="top-row">
        <view class="add-btn">
          <view class="add-line vertical"></view>
          <view class="add-line horizontal"></view>
        </view>
        <view class="avatar"></view>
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
          <view class="ai-btn">
            <view class="mic-head"></view>
            <view class="mic-stem"></view>
          </view>
          <view class="ai-btn">
            <view class="send-icon"></view>
          </view>
        </view>
      </view>

      <view class="bottom-space"></view>
    </scroll-view>

    <view class="tabbar">
      <view class="tabbar-bg"></view>
      <view class="tab-item" v-for="tab in tabs" :key="tab.text">
        <view class="tab-selected" v-if="tab.active"></view>
        <text class="tab-icon">{{ tab.icon }}</text>
        <text class="tab-text" :class="{ active: tab.active }">{{ tab.text }}</text>
      </view>
    </view>

    <view class="home-indicator"></view>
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
  active: boolean
}

const tripCards: TripCard[] = [
  { title: '北京邮电大学3个月游', days: '4天3晚', spots: '100个地点' },
  { title: '北京邮电大学3个月游', days: '4天3晚', spots: '100个地点' },
  { title: '北京邮电大学3个月游', days: '4天3晚', spots: '100个地点' },
]

const tabs: TabItem[] = [
  { text: '首页', icon: '⌂', active: false },
  { text: '导航', icon: '⌖', active: false },
  { text: '我的行程', icon: '⚉', active: true },
  { text: '日记广场', icon: '▥', active: false },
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

.status-bar {
  padding: calc(var(--status-bar-height) + 10rpx) 45rpx 0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.status-time {
  font-size: 52rpx;
  line-height: 1;
  font-weight: 600;
  color: #141414;
}

.status-icons {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.signal {
  display: flex;
  align-items: flex-end;
  gap: 4rpx;
}

.signal-bar {
  width: 4rpx;
  border-radius: 999rpx;
  background: #141414;
}

.signal-bar:nth-child(1) {
  height: 11rpx;
}

.signal-bar:nth-child(2) {
  height: 16rpx;
}

.signal-bar:nth-child(3) {
  height: 21rpx;
}

.wifi {
  width: 22rpx;
  height: 16rpx;
  border: 3rpx solid #141414;
  border-top-left-radius: 18rpx;
  border-top-right-radius: 18rpx;
  border-bottom: 0;
}

.battery {
  width: 43rpx;
  height: 20rpx;
  border: 3rpx solid #141414;
  border-radius: 7rpx;
  position: relative;
}

.battery::after {
  content: '';
  position: absolute;
  right: -7rpx;
  top: 5rpx;
  width: 4rpx;
  height: 9rpx;
  border-radius: 2rpx;
  background: #141414;
}

.top-row {
  margin: 51rpx 45rpx 0;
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
  margin: 31rpx 39rpx 0;
  display: flex;
  flex-direction: column;
  gap: 15rpx;
}

.trip-card {
  width: 668rpx;
  height: 274rpx;
  border-radius: 28rpx;
  background: #d8f2ff;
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
  margin: 44rpx 0 0 45rpx;
  display: flex;
  align-items: center;
}

.trip-meta-line {
  width: 4rpx;
  height: 86rpx;
  background: #a1aeba;
  border-radius: 4rpx;
}

.trip-meta-texts {
  margin-left: 22rpx;
  display: flex;
  flex-direction: column;
  gap: 15rpx;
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
  width: 668rpx;
  height: 90rpx;
  margin: 272rpx 41rpx 0;
  border-radius: 28rpx;
  background: #ffffff;
  box-shadow: 0 0 32rpx rgba(0, 0, 0, 0.25);
  box-sizing: border-box;
  padding: 0 41rpx;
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
  gap: 19rpx;
}

.ai-btn {
  width: 52rpx;
  height: 52rpx;
  border-radius: 50%;
  border: 2rpx solid #c0c0c0;
  background: #f3f3f3;
  position: relative;
}

.mic-head {
  position: absolute;
  left: 50%;
  top: 12rpx;
  width: 13rpx;
  height: 18rpx;
  border: 2rpx solid #3e3e3e;
  border-radius: 8rpx;
  transform: translateX(-50%);
}

.mic-stem {
  position: absolute;
  left: 50%;
  bottom: 10rpx;
  width: 2rpx;
  height: 10rpx;
  background: #3e3e3e;
  transform: translateX(-50%);
}

.mic-stem::after {
  content: '';
  position: absolute;
  left: -6rpx;
  bottom: -2rpx;
  width: 14rpx;
  height: 2rpx;
  background: #3e3e3e;
}

.send-icon {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 0;
  height: 0;
  border-top: 9rpx solid transparent;
  border-bottom: 9rpx solid transparent;
  border-left: 18rpx solid #3e3e3e;
  transform: translate(-42%, -50%) rotate(20deg);
}

.bottom-space {
  height: 220rpx;
}

.tabbar {
  position: fixed;
  left: 47rpx;
  width: 657rpx;
  height: 93rpx;
  bottom: calc(54rpx + env(safe-area-inset-bottom));
  border-radius: 58rpx;
  display: flex;
  align-items: center;
  padding: 0 4rpx;
  box-sizing: border-box;
  z-index: 10;
}

.tabbar-bg {
  position: absolute;
  inset: 0;
  border-radius: 58rpx;
  background: rgba(255, 255, 255, 0.65);
  box-shadow: 0 15rpx 75rpx rgba(0, 0, 0, 0.12);
}

.tab-item {
  width: 172rpx;
  height: 93rpx;
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  z-index: 1;
}

.tab-selected {
  position: absolute;
  left: -4rpx;
  top: 0;
  width: 181rpx;
  height: 93rpx;
  border-radius: 100rpx;
  background: #e5f3ff;
}

.tab-icon {
  font-size: 34rpx;
  line-height: 1;
  color: #8a8a8a;
}

.tab-text {
  margin-top: 2rpx;
  font-size: 19rpx;
  line-height: 22rpx;
  font-weight: 600;
  color: #8a8a8a;
}

.tab-text.active,
.tab-icon.active {
  color: #0088ff;
}

.tab-item:nth-child(4) .tab-icon {
  color: #0088ff;
}

.home-indicator {
  position: fixed;
  left: 255rpx;
  width: 269rpx;
  height: 9rpx;
  border-radius: 99rpx;
  bottom: calc(10rpx + env(safe-area-inset-bottom));
  background: #1a1a1a;
  opacity: 0.6;
  z-index: 9;
}
</style>

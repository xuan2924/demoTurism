<template>
  <view class="page">
    <scroll-view scroll-y class="content-scroll">
      <view class="status-bar">
        <text class="status-time">9:41</text>
        <view class="status-right">
          <view class="signal">
            <view class="signal-bar short"></view>
            <view class="signal-bar mid"></view>
            <view class="signal-bar high"></view>
          </view>
          <view class="wifi"></view>
          <view class="battery"></view>
        </view>
      </view>

      <view class="profile-header">
        <view class="avatar"></view>
        <view class="profile-info">
          <text class="user-name">测试用户</text>
          <text class="user-account">账号：123456789</text>
        </view>
        <view class="arrow-right"></view>
      </view>

      <view class="card interest-card">
        <text class="card-title">我的兴趣</text>
        <view class="interest-row">
          <view class="tag-chip" v-for="(item, index) in interestTags" :key="`interest-${index}`">
            <text class="tag-text">{{ item }}</text>
          </view>
        </view>
        <view class="add-interest-btn">
          <text class="add-interest-text">添加兴趣</text>
        </view>
      </view>

      <view class="card checkin-card">
        <text class="card-title">我打卡的地点</text>
        <view class="checkin-grid">
          <view class="tag-chip checkin-chip" v-for="(item, index) in checkinTags" :key="`checkin-${index}`">
            <text class="tag-text">{{ item }}</text>
          </view>
        </view>
      </view>

      <view class="action-list">
        <view class="action-btn" v-for="item in actionButtons" :key="item">
          <text class="action-text">{{ item }}</text>
        </view>
      </view>

      <view class="content-bottom-space"></view>
    </scroll-view>

    <view class="tabbar">
      <view class="tabbar-bg">
        <view class="tabbar-fill"></view>
        <view class="tabbar-glass"></view>
      </view>
      <view class="tab-item" v-for="tab in tabs" :key="tab.text">
        <view class="tab-icon" :class="tab.iconClass"></view>
        <text class="tab-text">{{ tab.text }}</text>
      </view>
    </view>

    <view class="home-indicator-wrap">
      <view class="home-indicator"></view>
    </view>
  </view>
</template>

<script setup lang="ts">
interface TabItem {
  text: string
  iconClass: string
}

const interestTags = ['自然风景', '自然风景', '自然风景']
const checkinTags = Array.from({ length: 12 }, () => '故宫博物院')
const actionButtons = ['退出登录', '注销账号', '关于我们']

const tabs: TabItem[] = [
  { text: '首页', iconClass: 'home-icon' },
  { text: '导航', iconClass: 'nav-icon' },
  { text: '我的行程', iconClass: 'trip-icon' },
  { text: '日记广场', iconClass: 'diary-icon' },
]
</script>

<style scoped>
.page {
  position: relative;
  height: 100vh;
  background: #e7edf1;
  overflow: hidden;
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
  font-family: SF Pro, PingFang SC, sans-serif;
  font-size: 32rpx;
  line-height: 42rpx;
  font-weight: 600;
  color: #000000;
}

.status-right {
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
  border-radius: 8rpx;
  background: #1d1d1f;
}

.signal-bar.short {
  height: 10rpx;
}

.signal-bar.mid {
  height: 14rpx;
}

.signal-bar.high {
  height: 18rpx;
}

.wifi {
  width: 20rpx;
  height: 14rpx;
  border: 3rpx solid #1d1d1f;
  border-bottom: 0;
  border-top-left-radius: 14rpx;
  border-top-right-radius: 14rpx;
}

.battery {
  position: relative;
  width: 48rpx;
  height: 22rpx;
  border: 3rpx solid #1d1d1f;
  border-radius: 8rpx;
}

.battery::after {
  content: '';
  position: absolute;
  right: -6rpx;
  top: 6rpx;
  width: 4rpx;
  height: 10rpx;
  border-radius: 2rpx;
  background: #1d1d1f;
}

.profile-header {
  margin: 46rpx 52rpx 0;
  display: flex;
  align-items: center;
}

.avatar {
  width: 112rpx;
  height: 112rpx;
  border-radius: 19rpx;
  background:
    radial-gradient(circle at 35% 30%, #b2e6ff 0%, #7dcdf2 62%, #61aed7 100%);
  border: 2rpx solid rgba(115, 191, 235, 0.7);
  box-sizing: border-box;
  box-shadow:
    inset 0 8rpx 18rpx rgba(255, 255, 255, 0.35),
    0 8rpx 16rpx rgba(91, 173, 223, 0.28);
}

.profile-info {
  margin-left: 45rpx;
  display: flex;
  flex-direction: column;
}

.user-name {
  font-size: 37rpx;
  line-height: 52rpx;
  font-weight: 500;
  color: #000000;
}

.user-account {
  margin-top: 22rpx;
  font-size: 26rpx;
  line-height: 37rpx;
  font-weight: 400;
  color: #746e6e;
}

.arrow-right {
  margin-left: auto;
  width: 14rpx;
  height: 14rpx;
  border-right: 4rpx solid #000000;
  border-bottom: 4rpx solid #000000;
  transform: rotate(-45deg);
}

.card {
  width: 668rpx;
  margin-left: 41rpx;
  border-radius: 28rpx;
  background: rgba(216, 242, 255, 0.5);
  box-sizing: border-box;
}

.interest-card {
  margin-top: 45rpx;
  min-height: 256rpx;
  padding: 28rpx 30rpx 28rpx 30rpx;
}

.card-title {
  font-size: 30rpx;
  line-height: 42rpx;
  font-weight: 500;
  color: #000000;
}

.interest-row {
  margin-top: 22rpx;
  display: flex;
  align-items: center;
  gap: 14rpx;
}

.tag-chip {
  height: 56rpx;
  border-radius: 37rpx;
  border: 2rpx solid #75beff;
  background: #ffffff;
  display: flex;
  justify-content: center;
  align-items: center;
  box-sizing: border-box;
}

.interest-row .tag-chip {
  width: 144rpx;
}

.tag-text {
  font-size: 26rpx;
  line-height: 37rpx;
  font-weight: 400;
  color: #6c89a2;
}

.add-interest-btn {
  margin-top: 22rpx;
  margin-left: auto;
  width: 160rpx;
  height: 56rpx;
  border-radius: 37rpx;
  background: #000000;
  display: flex;
  align-items: center;
  justify-content: center;
}

.add-interest-text {
  font-size: 22rpx;
  line-height: 31rpx;
  font-weight: 400;
  color: #ffffff;
}

.checkin-card {
  margin-top: 22rpx;
  min-height: 510rpx;
  padding: 28rpx 30rpx 30rpx 30rpx;
}

.checkin-grid {
  margin-top: 18rpx;
  display: flex;
  flex-wrap: wrap;
  gap: 18rpx 22rpx;
  padding-left: 14rpx;
}

.checkin-chip {
  width: 160rpx;
}

.action-list {
  margin: 37rpx 0 0 41rpx;
  display: flex;
  flex-direction: column;
  gap: 22rpx;
}

.action-btn {
  width: 668rpx;
  height: 86rpx;
  border-radius: 37rpx;
  background: #3d719e;
  display: flex;
  align-items: center;
  justify-content: center;
}

.action-text {
  font-size: 37rpx;
  line-height: 52rpx;
  font-weight: 600;
  color: #ffffff;
}

.content-bottom-space {
  height: 260rpx;
}

.tabbar {
  position: fixed;
  left: 47rpx;
  bottom: calc(54rpx + env(safe-area-inset-bottom));
  width: 657rpx;
  height: 93rpx;
  z-index: 8;
  display: flex;
  align-items: center;
}

.tabbar-bg {
  position: absolute;
  inset: 0;
}

.tabbar-fill,
.tabbar-glass {
  position: absolute;
  inset: 0;
  border-radius: 552rpx;
}

.tabbar-fill {
  background: rgba(255, 255, 255, 0.65);
  box-shadow: 0 15rpx 75rpx rgba(0, 0, 0, 0.12);
}

.tabbar-glass {
  background: rgba(0, 0, 0, 0.004);
}

.tab-item {
  position: relative;
  z-index: 1;
  width: 172rpx;
  height: 93rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.tab-icon {
  width: 45rpx;
  height: 45rpx;
  position: relative;
}

.home-icon::before {
  content: '';
  position: absolute;
  left: 10rpx;
  top: 6rpx;
  width: 24rpx;
  height: 22rpx;
  border: 4rpx solid #8a8a8a;
  border-top: 0;
  border-radius: 4rpx;
}

.home-icon::after {
  content: '';
  position: absolute;
  left: 8rpx;
  top: 2rpx;
  width: 28rpx;
  height: 28rpx;
  border-left: 4rpx solid #8a8a8a;
  border-top: 4rpx solid #8a8a8a;
  transform: rotate(45deg);
}

.nav-icon::before {
  content: '';
  position: absolute;
  left: 17rpx;
  top: 4rpx;
  width: 11rpx;
  height: 30rpx;
  border: 4rpx solid #8a8a8a;
  border-bottom: 0;
  transform: rotate(12deg);
}

.nav-icon::after {
  content: '';
  position: absolute;
  left: 18rpx;
  top: 23rpx;
  width: 0;
  height: 0;
  border-left: 7rpx solid transparent;
  border-right: 7rpx solid transparent;
  border-top: 12rpx solid #8a8a8a;
}

.trip-icon::before {
  content: '';
  position: absolute;
  left: 6rpx;
  top: 14rpx;
  width: 30rpx;
  height: 4rpx;
  border-radius: 4rpx;
  background: #8a8a8a;
  transform: rotate(-16deg);
}

.trip-icon::after {
  content: '';
  position: absolute;
  left: 16rpx;
  top: 20rpx;
  width: 14rpx;
  height: 14rpx;
  border: 4rpx solid #8a8a8a;
  border-radius: 50%;
}

.diary-icon::before {
  content: '';
  position: absolute;
  left: 9rpx;
  top: 6rpx;
  width: 25rpx;
  height: 32rpx;
  border: 4rpx solid #8a8a8a;
  border-radius: 4rpx;
}

.diary-icon::after {
  content: '';
  position: absolute;
  left: 6rpx;
  top: 12rpx;
  width: 4rpx;
  height: 20rpx;
  border-radius: 4rpx;
  background: #8a8a8a;
  box-shadow: 0 8rpx 0 #8a8a8a, 0 -8rpx 0 #8a8a8a;
}

.tab-text {
  margin-top: 2rpx;
  font-family: SF Pro, PingFang SC, sans-serif;
  font-size: 19rpx;
  line-height: 22rpx;
  font-weight: 600;
  color: #8a8a8a;
}

.home-indicator-wrap {
  position: fixed;
  left: 1rpx;
  bottom: 0;
  width: 748rpx;
  height: 63rpx;
  z-index: 7;
  display: flex;
  align-items: center;
  justify-content: center;
  padding-bottom: calc(16rpx + env(safe-area-inset-bottom));
  box-sizing: border-box;
}

.home-indicator {
  width: 269rpx;
  height: 9rpx;
  border-radius: 10rpx;
  background: #b4b4b7;
}
</style>

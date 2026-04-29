<template>
  <view class="page">
    <view class="page-header">
      <view class="header-spacer"></view>
      <text class="page-title">我的</text>
      <view class="settings-btn" @click="goToSettings">
        <image class="settings-icon" src="/static/icons/settings.svg" mode="aspectFit" />
      </view>
    </view>

    <scroll-view scroll-y class="content-scroll">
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
        <view class="add-interest-row">
          <view class="add-interest-btn">
            <text class="add-interest-text">添加兴趣</text>
          </view>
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

      <view class="content-bottom-space"></view>
    </scroll-view>

    <view class="tabbar">
      <view class="tabbar-bg"></view>
      <view class="tab-item" v-for="tab in tabs" :key="tab.text" @click="goToTab(tab.pagePath)">
        <image class="tab-icon" :src="tab.icon" mode="aspectFit" />
        <text class="tab-text">{{ tab.text }}</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { onBackPress } from '@dcloudio/uni-app'

interface TabItem {
  text: string
  icon: string
  pagePath: string
}

onBackPress(() => {
  if (getCurrentPages().length <= 1) {
    uni.switchTab({ url: '/pages/index/index' })
    return true
  }
  return false
})

const interestTags = ['自然风景', '历史建筑', '城市漫步']
const checkinTags = Array.from({ length: 12 }, () => '故宫博物院')
const tabs: TabItem[] = [
  { text: '首页', icon: '/static/icons/home.svg', pagePath: '/pages/index/index' },
  { text: '导航', icon: '/static/icons/nav.svg', pagePath: '/pages/navigation/outdoor' },
  { text: '我的行程', icon: '/static/icons/trip.svg', pagePath: '/pages/trip/index' },
  { text: '日记广场', icon: '/static/icons/location.svg', pagePath: '/pages/diary/index' },
]

function goToSettings() {
  uni.navigateTo({ url: '/pages/settings/index' })
}

function goToTab(pagePath: string) {
  uni.switchTab({ url: pagePath })
}

</script>

<style scoped>
.page {
  position: relative;
  height: 100vh;
  background: #e7edf1;
  overflow: hidden;
}

.page-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 10;
  height: calc(var(--status-bar-height) + 88rpx);
  padding: var(--status-bar-height) 32rpx 0;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: rgba(231, 237, 241, 0.92);
  backdrop-filter: blur(12rpx);
}

.header-spacer,
.settings-btn {
  width: 60rpx;
  height: 60rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.page-title {
  font-size: 34rpx;
  font-weight: 600;
  color: #000000;
  line-height: 1;
}

.settings-icon {
  width: 40rpx;
  height: 40rpx;
  opacity: 0.7;
}

.content-scroll {
  height: 100%;
}

.profile-header {
  margin: calc(var(--status-bar-height) + 150rpx) 41rpx 0;
  display: flex;
  align-items: center;
  gap: 30rpx;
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
  margin-top: 14rpx;
  font-size: 28rpx;
  line-height: 40rpx;
  font-weight: 400;
  color: #746e6e;
}

.arrow-right {
  margin-left: auto;
  width: 20rpx;
  height: 20rpx;
  border-right: 4rpx solid #000000;
  border-bottom: 4rpx solid #000000;
  transform: rotate(-45deg);
}

.card {
  margin: 0 41rpx;
  border-radius: 28rpx;
  background: rgba(216, 242, 255, 0.5);
  box-sizing: border-box;
}

.interest-card {
  margin-top: 70rpx;
  min-height: 256rpx;
  padding: 28rpx 30rpx;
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
  min-width: 144rpx;
  padding: 0 22rpx;
  border-radius: 37rpx;
  border: 2rpx solid #75beff;
  background: #ffffff;
  display: flex;
  justify-content: center;
  align-items: center;
  box-sizing: border-box;
}

.tag-text {
  font-size: 26rpx;
  line-height: 37rpx;
  font-weight: 400;
  color: #6c89a2;
}

.add-interest-row {
  margin-top: 22rpx;
  display: flex;
  justify-content: flex-end;
}

.add-interest-btn {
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
  padding: 28rpx 30rpx 30rpx;
}

.checkin-grid {
  margin-top: 18rpx;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 18rpx 22rpx;
}

.checkin-chip {
  width: 100%;
  min-width: 0;
  padding: 0 8rpx;
}

.content-bottom-space {
  height: calc(180rpx + env(safe-area-inset-bottom));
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

.tab-icon {
  width: 44rpx;
  height: 44rpx;
}

.tab-text {
  font-family: SF Pro, PingFang SC, sans-serif;
  font-size: 20rpx;
  line-height: 1;
  font-weight: 500;
  color: #8a8a8a;
  white-space: nowrap;
}
</style>

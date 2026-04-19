<template>
  <view class="page">
    <view class="header-main">
      <view class="status-placeholder">
        <view class="status-bar">
          <text class="status-time">9:41</text>
          <view class="status-right">
            <view class="signal"><view></view><view></view><view></view></view>
            <view class="wifi"></view>
            <view class="battery"></view>
          </view>
        </view>
      </view>

      <view class="nav-content">
        <view class="message-icon">
          <view class="message-bubble"></view>
          <view class="message-line line-1"></view>
          <view class="message-line line-2"></view>
          <view class="message-line line-3"></view>
        </view>

        <view class="switch-group">
          <view class="switch-row">
            <text class="switch-text muted">关注</text>
            <text class="switch-text active">发现</text>
            <view class="city-wrap">
              <text class="switch-text muted">北京</text>
              <view class="city-arrow"></view>
            </view>
          </view>
          <view class="switch-line"></view>
        </view>

        <view class="avatar"></view>
      </view>
    </view>

    <scroll-view scroll-y class="content-scroll">
      <view class="waterfall">
        <view class="waterfall-col">
          <view class="diary-card" v-for="item in leftCards" :key="item.id">
            <view class="card-cover"></view>
            <view class="card-main">
              <text class="card-title">{{ item.title }}</text>
              <view class="card-meta">
                <view class="author-wrap">
                  <view class="author-avatar"></view>
                  <text class="author-name">{{ item.author }}</text>
                </view>
                <view class="like-wrap">
                  <view class="like-icon"></view>
                  <text class="like-count">{{ item.likes }}</text>
                </view>
              </view>
            </view>
          </view>
        </view>

        <view class="waterfall-col">
          <view class="diary-card" v-for="item in rightCards" :key="item.id">
            <view class="card-cover"></view>
            <view class="card-main">
              <text class="card-title">{{ item.title }}</text>
              <view class="card-meta">
                <view class="author-wrap">
                  <view class="author-avatar"></view>
                  <text class="author-name">{{ item.author }}</text>
                </view>
                <view class="like-wrap">
                  <view class="like-icon"></view>
                  <text class="like-count">{{ item.likes }}</text>
                </view>
              </view>
            </view>
          </view>
        </view>
      </view>
      <view class="content-bottom-space"></view>
    </scroll-view>

    <view class="tabbar">
      <view class="tabbar-bg"></view>
      <view class="tab-item"><text class="tab-icon">⌂</text><text class="tab-text">首页</text></view>
      <view class="tab-item"><text class="tab-icon">⌖</text><text class="tab-text">导航</text></view>
      <view class="tab-item"><text class="tab-icon">◌</text><text class="tab-text">我的行程</text></view>
      <view class="tab-item tab-active">
        <view class="tab-selected-bg"></view>
        <text class="tab-icon active">▤</text>
        <text class="tab-text active">日记广场</text>
      </view>
    </view>

    <view class="home-indicator-wrap">
      <view class="home-indicator"></view>
    </view>
  </view>
</template>

<script setup lang="ts">
interface DiaryCard {
  id: string
  title: string
  author: string
  likes: string
}

const cards: DiaryCard[] = Array.from({ length: 6 }, (_, index) => ({
  id: `card-${index + 1}`,
  title: '北京邮电大学最新排名 QS1',
  author: '测试用户',
  likes: '11',
}))

const leftCards = cards.filter((_, index) => index % 2 === 0)
const rightCards = cards.filter((_, index) => index % 2 === 1)
</script>

<style scoped>
.page {
  position: relative;
  height: 100vh;
  overflow: hidden;
  background: #e7edf1;
}

.header-main {
  position: absolute;
  left: 0;
  top: 0;
  z-index: 30;
  width: 750rpx;
  height: 90px;
  min-height: 88px;
  box-sizing: border-box;
  background: #fff;
  backdrop-filter: blur(18rpx);
}

.status-placeholder {
  width: 750rpx;
  height: var(--status-bar-height);
  min-height: 44px;
  box-sizing: border-box;
  background: #fff;
}

.status-bar {
  width: 750rpx;
  height: 100%;
  padding: 0 45rpx;
  box-sizing: border-box;
  display: flex;
  flex-direction: row;
  justify-content: space-between;
  align-items: center;
}

.status-time {
  font-family: SF Pro, PingFang SC, sans-serif;
  font-size: 32rpx;
  line-height: 42rpx;
  font-weight: 600;
  color: #000;
}

.status-right {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 12rpx;
}

.signal {
  display: flex;
  align-items: flex-end;
  gap: 4rpx;
}

.signal view {
  width: 4rpx;
  border-radius: 8rpx;
  background: #1d1d1f;
}

.signal view:nth-child(1) { height: 10rpx; }
.signal view:nth-child(2) { height: 14rpx; }
.signal view:nth-child(3) { height: 18rpx; }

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

.nav-content {
  position: relative;
  height: 46px;
  padding: 0 45rpx;
  box-sizing: border-box;
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: center;
  background: #fff;
}

.message-icon {
  position: absolute;
  left: 60rpx;
  top: 50%;
  transform: translateY(-50%);
  width: 45rpx;
  height: 45rpx;
}

.message-bubble {
  position: absolute;
  inset: 0;
  border: 4rpx solid #333;
  border-radius: 50%;
}

.message-line {
  position: absolute;
  left: 12rpx;
  height: 4rpx;
  border-radius: 4rpx;
  background: #333;
}

.message-line.line-1 { top: 13rpx; width: 20rpx; }
.message-line.line-2 { top: 21rpx; width: 16rpx; }
.message-line.line-3 { top: 29rpx; width: 10rpx; }

.switch-group {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 300rpx;
  height: 58rpx;
  transform: translate(-50%, -50%);
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.switch-row {
  display: flex;
  flex-direction: row;
  flex-wrap: nowrap;
  align-items: center;
  justify-content: center;
  gap: 52rpx;
  white-space: nowrap;
}

.switch-text {
  font-family: PingFang SC, sans-serif;
  font-size: 30rpx;
  line-height: 42rpx;
  white-space: nowrap;
}

.switch-text.muted {
  color: #878787;
  font-weight: 400;
}

.switch-text.active {
  color: #000;
  font-weight: 500;
}

.city-wrap {
  display: flex;
  flex-direction: row;
  flex-wrap: nowrap;
  align-items: center;
  gap: 8rpx;
  white-space: nowrap;
}

.city-arrow {
  width: 12rpx;
  height: 12rpx;
  border-right: 3rpx solid #878787;
  border-bottom: 3rpx solid #878787;
  transform: rotate(45deg) translateY(-3rpx);
}

.switch-line {
  margin: 3rpx 0 0 112rpx;
  width: 60rpx;
  height: 2rpx;
  background: #0088ff;
}

.avatar {
  position: absolute;
  right: 45rpx;
  top: 50%;
  transform: translateY(-50%);
  width: 75rpx;
  height: 75rpx;
  border-radius: 50%;
  box-sizing: border-box;
  border: 2rpx solid #a7d6ff;
  background: radial-gradient(circle at 35% 30%, #9fe5ff 0%, #75cdee 68%, #5aaee2 100%);
  box-shadow: 0 7rpx 14rpx rgba(140, 215, 255, 0.3), inset 0 7rpx 18rpx rgba(97, 202, 255, 0.83);
}

.content-scroll {
  position: relative;
  z-index: 1;
  height: 100%;
}

.waterfall {
  padding: 90px 15rpx 0;
  box-sizing: border-box;
  display: flex;
  align-items: flex-start;
  gap: 15rpx;
}

.waterfall-col {
  width: 353rpx;
  display: flex;
  flex-direction: column;
  gap: 15rpx;
}

.diary-card {
  width: 353rpx;
  height: 534rpx;
  border-radius: 9rpx;
  overflow: hidden;
  background: #fff;
}

.card-cover {
  width: 353rpx;
  height: 379rpx;
  border-radius: 9rpx;
  background: #d9d9d9;
}

.card-main {
  padding: 15rpx 19rpx 0;
  box-sizing: border-box;
}

.card-title {
  font-family: PingFang SC, sans-serif;
  font-size: 30rpx;
  line-height: 42rpx;
  font-weight: 400;
  color: #000;
}

.card-meta {
  margin-top: 15rpx;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.author-wrap,
.like-wrap {
  display: flex;
  align-items: center;
}

.author-wrap { gap: 15rpx; }

.author-avatar {
  width: 22rpx;
  height: 22rpx;
  border-radius: 50%;
  border: 2rpx solid #a7d6ff;
  box-sizing: border-box;
  background: radial-gradient(circle at 35% 30%, #9fe5ff 0%, #75cdee 68%, #5aaee2 100%);
}

.author-name {
  font-family: PingFang SC, sans-serif;
  font-size: 19rpx;
  line-height: 27rpx;
  color: #404040;
}

.like-wrap { gap: 7rpx; }

.like-icon {
  width: 22rpx;
  height: 20rpx;
  border: 2rpx solid #333;
  border-top-left-radius: 11rpx;
  border-top-right-radius: 11rpx;
  border-bottom-left-radius: 11rpx;
  transform: rotate(-45deg) scale(0.8);
  border-right: 0;
}

.like-count {
  font-family: PingFang SC, sans-serif;
  font-size: 19rpx;
  line-height: 27rpx;
  color: #000;
}

.content-bottom-space { height: 260rpx; }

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
  border-radius: 552rpx;
  background: rgba(255, 255, 255, 0.65);
  box-shadow: 0 15rpx 75rpx rgba(0, 0, 0, 0.12);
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

.tab-selected-bg {
  position: absolute;
  left: -4rpx;
  top: 0;
  width: 181rpx;
  height: 93rpx;
  border-radius: 186rpx;
  background: #e5f3ff;
}

.tab-icon {
  position: relative;
  z-index: 1;
  font-size: 42rpx;
  line-height: 44rpx;
  color: #8a8a8a;
}

.tab-icon.active,
.tab-text.active {
  color: #0088ff;
}

.tab-text {
  position: relative;
  z-index: 1;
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

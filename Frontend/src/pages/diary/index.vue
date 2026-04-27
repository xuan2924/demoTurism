<template>
  <view class="page">
    <view class="header-main">
      <view class="nav-content">
        <image class="message-icon" src="/static/icons/chat-bubble.svg" mode="aspectFit" />

        <view class="switch-row">
          <text class="switch-text muted" @click="switchTab('nearby')">附近</text>
          <view class="switch-tab active">
            <text class="switch-text active">日记</text>
            <view class="switch-line"></view>
          </view>
          <text class="switch-text muted" @click="switchTab('food')">美食</text>
        </view>

        <view class="avatar" @click="uni.navigateTo({ url: '/pages/profile/index' })"></view>
      </view>
    </view>

    <scroll-view scroll-y class="content-scroll">
      <view class="waterfall">
        <view class="waterfall-col">
          <view class="diary-card" v-for="item in leftCards" :key="item.id" @click="goDetail(item)">
            <view class="card-cover"></view>
            <view class="card-main">
              <text class="card-title">{{ item.title }}</text>
              <view class="card-meta">
                <view class="author-wrap">
                  <view class="author-avatar"></view>
                  <text class="author-name">{{ item.author }}</text>
                </view>
                <view class="like-wrap">
                  <image class="like-icon" src="/static/icons/heart.svg" mode="aspectFit" />
                  <text class="like-count">{{ item.likes }}</text>
                </view>
              </view>
            </view>
          </view>
        </view>

        <view class="waterfall-col">
          <view class="diary-card" v-for="item in rightCards" :key="item.id" @click="goDetail(item)">
            <view class="card-cover"></view>
            <view class="card-main">
              <text class="card-title">{{ item.title }}</text>
              <view class="card-meta">
                <view class="author-wrap">
                  <view class="author-avatar"></view>
                  <text class="author-name">{{ item.author }}</text>
                </view>
                <view class="like-wrap">
                  <image class="like-icon" src="/static/icons/heart.svg" mode="aspectFit" />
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
      <view class="tab-item">
        <image class="tab-icon" src="/static/icons/home.svg" mode="aspectFit" />
        <text class="tab-text">首页</text>
      </view>
      <view class="tab-item">
        <image class="tab-icon" src="/static/icons/nav.svg" mode="aspectFit" />
        <text class="tab-text">导航</text>
      </view>
      <view class="tab-item">
        <image class="tab-icon" src="/static/icons/trip.svg" mode="aspectFit" />
        <text class="tab-text">我的行程</text>
      </view>
      <view class="tab-item active">
        <image class="tab-icon" src="/static/icons/location-active.svg" mode="aspectFit" />
        <text class="tab-text active">发现</text>
      </view>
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

function goDetail(item: DiaryCard) {
  uni.navigateTo({
    url: `/pages/diary/detail?data=${encodeURIComponent(JSON.stringify(item))}`
  })
}

function switchTab(tab: 'nearby' | 'food') {
  if (tab === 'nearby') {
    uni.navigateTo({ url: '/pages/discovery/nearby' })
  } else if (tab === 'food') {
    uni.navigateTo({ url: '/pages/discovery/food' })
  }
}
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
  height: calc(46px + var(--status-bar-height));
  box-sizing: border-box;
  background: #fff;
  backdrop-filter: blur(18rpx);
  padding-top: var(--status-bar-height);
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
  left: 45rpx;
  top: 50%;
  transform: translateY(-50%);
  width: 50rpx;
  height: 50rpx;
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

.switch-tab {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.switch-line {
  margin-top: 2rpx;
  width: 36rpx;
  height: 3rpx;
  border-radius: 2rpx;
  background: #007aff;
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
  padding: calc(var(--status-bar-height) + 46px) 15rpx calc(200rpx + env(safe-area-inset-bottom)) 15rpx;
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
  width: 26rpx;
  height: 26rpx;
}

.like-count {
  font-family: PingFang SC, sans-serif;
  font-size: 19rpx;
  line-height: 27rpx;
  color: #000;
}

.content-bottom-space { height: calc(180rpx + env(safe-area-inset-bottom)); }

.tabbar {
  position: fixed;
  left: 45rpx;
  right: 45rpx;
  bottom: calc(40rpx + env(safe-area-inset-bottom));
  height: 100rpx;
  z-index: 100;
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
  font-family: SF Pro, PingFang SC, sans-serif;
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

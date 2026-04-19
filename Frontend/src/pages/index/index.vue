<template>
  <view class="page">
    <view class="status-bar">
      <text class="status-time">9:41</text>
      <view class="status-right">
        <view class="signal"><view></view><view></view><view></view><view></view></view>
        <view class="wifi"></view>
        <view class="battery"></view>
      </view>
    </view>

    <view class="top-area">
      <view class="menu-btn"><view></view><view></view><view></view></view>
      <view class="search-bar"><view class="search-icon"></view></view>
      <view class="avatar"></view>
    </view>

    <view class="welcome">
      <text class="hello">用户，你好</text>
      <text class="title">接下来要做些什么？</text>
    </view>

    <view class="quick-actions">
      <view class="action-chip" v-for="item in actions" :key="item.text">
        <text class="chip-icon">{{ item.icon }}</text>
        <text class="chip-text">{{ item.text }}</text>
      </view>
    </view>

    <view class="hot-card">
      <text class="hot-title">景区热点榜</text>
      <view class="hot-item" v-for="item in hotList" :key="item.rank">
        <view class="rank">{{ item.rank }}</view>
        <view class="item-main">
          <text class="item-title">{{ item.name }}</text>
          <text class="item-sub">{{ item.desc }}</text>
        </view>
        <view class="item-cover"></view>
      </view>
      <view class="more-row">
        <text class="more-arrow">⌄</text>
        <text class="more-text">更多</text>
      </view>
    </view>

    <view class="ai-card">
      <text class="ai-placeholder">问问万能的AI</text>
      <view class="ai-actions">
        <view class="left-actions">
          <text class="action-symbol">＋</text>
          <text class="action-symbol">☷</text>
        </view>
        <view class="right-actions">
          <view class="circle-btn"><text>⌕</text></view>
          <view class="circle-btn"><text>➤</text></view>
        </view>
      </view>
    </view>

    <view class="tabbar">
      <view class="tabbar-bg"></view>
      <view class="tab-item active"><view class="tab-icon home-icon active-icon"></view><text class="tab-text active">首页</text></view>
      <view class="tab-item"><view class="tab-icon nav-icon"></view><text class="tab-text">导航</text></view>
      <view class="tab-item"><view class="tab-icon trip-icon"></view><text class="tab-text">我的行程</text></view>
      <view class="tab-item"><view class="tab-icon diary-icon"></view><text class="tab-text">日记广场</text></view>
    </view>
    <view class="home-indicator"></view>
  </view>
</template>

<script setup lang="ts">
interface HotItem {
  rank: number
  name: string
  desc: string
}

const actions = [
  { icon: '✎', text: '行程规划' },
  { icon: '⌖', text: '实时导航' },
  { icon: '▤', text: '日记广场' },
]

const hotList: HotItem[] = [
  { rank: 1, name: '北京邮电大学', desc: '5.0分 | 北京·北京市海淀区' },
  { rank: 2, name: '北京邮电大学', desc: '5.0分 | 北京·北京市海淀区' },
  { rank: 3, name: '北京邮电大学', desc: '5.0分 | 北京·北京市海淀区' },
]
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #e7edf1;
  padding: calc(var(--status-bar-height) + 28rpx) 45rpx 190rpx;
  box-sizing: border-box;
}

.status-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.status-time {
  font-size: 52rpx;
  line-height: 1;
  font-weight: 600;
  color: #000;
}

.status-right {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.signal {
  display: flex;
  align-items: flex-end;
  gap: 5rpx;
}

.signal view {
  width: 8rpx;
  border-radius: 8rpx;
  background: #000;
}

.signal view:nth-child(1) { height: 20rpx; }
.signal view:nth-child(2) { height: 28rpx; }
.signal view:nth-child(3) { height: 38rpx; }
.signal view:nth-child(4) { height: 48rpx; }

.wifi {
  width: 54rpx;
  height: 36rpx;
  border: 8rpx solid #000;
  border-bottom: 0;
  border-radius: 54rpx 54rpx 0 0;
}

.battery {
  position: relative;
  width: 76rpx;
  height: 36rpx;
  border: 5rpx solid #8c9296;
  border-radius: 12rpx;
}

.battery::before {
  content: '';
  position: absolute;
  inset: 5rpx;
  border-radius: 6rpx;
  background: #000;
}

.battery::after {
  content: '';
  position: absolute;
  right: -10rpx;
  top: 10rpx;
  width: 6rpx;
  height: 16rpx;
  border-radius: 4rpx;
  background: #8c9296;
}

.top-area {
  margin-top: 118rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.menu-btn,
.avatar {
  width: 74rpx;
  height: 74rpx;
  border-radius: 50%;
}

.menu-btn {
  border: 2rpx solid #cbcbcb;
  background: rgba(235, 235, 235, 0.47);
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 9rpx;
  padding: 0 22rpx;
  box-sizing: border-box;
}

.menu-btn view {
  width: 30rpx;
  height: 4rpx;
  border-radius: 4rpx;
  background: #333;
}

.search-bar {
  width: 347rpx;
  height: 74rpx;
  border-radius: 999rpx;
  border: 2rpx solid #b5b5b5;
  background: rgba(235, 235, 235, 0.49);
  display: flex;
  justify-content: flex-end;
  align-items: center;
  padding-right: 24rpx;
  box-sizing: border-box;
}

.search-icon {
  width: 31rpx;
  height: 31rpx;
  border: 4rpx solid #434649;
  border-radius: 50%;
  position: relative;
}

.search-icon::after {
  content: '';
  position: absolute;
  width: 15rpx;
  height: 4rpx;
  right: -12rpx;
  bottom: -3rpx;
  background: #434649;
  transform: rotate(45deg);
}

.avatar {
  border: 2rpx solid #a7d6ff;
  background: radial-gradient(circle at 30% 30%, #dff4ff 0%, #a8dfff 100%);
  box-shadow: 0 7rpx 14rpx rgba(140, 215, 255, 0.3), inset 0 7rpx 18rpx rgba(97, 202, 255, 0.83);
}

.welcome {
  margin-top: 112rpx;
}

.hello,
.title {
  display: block;
  color: #000;
}

.hello {
  font-size: 37rpx;
  line-height: 52rpx;
  font-weight: 500;
}

.title {
  margin-top: 7rpx;
  font-size: 52rpx;
  line-height: 73rpx;
  font-weight: 600;
}

.quick-actions {
  margin-top: 69rpx;
  display: flex;
  justify-content: space-between;
}

.action-chip {
  width: 205rpx;
  height: 74rpx;
  border-radius: 999rpx;
  border: 2rpx solid #c6c6c6;
  background: #f5f5f5;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10rpx;
  box-sizing: border-box;
}

.chip-icon {
  font-size: 30rpx;
  color: #c69655;
  line-height: 1;
}

.chip-text {
  font-size: 25rpx;
  color: #212121;
  line-height: 1;
}

.hot-card {
  margin-top: 70rpx;
  width: 660rpx;
  border-radius: 37rpx;
  background: #d8f2ff;
  padding: 22rpx 37rpx 30rpx;
  box-sizing: border-box;
}

.hot-title {
  display: block;
  text-align: center;
  font-size: 34rpx;
  line-height: 62rpx;
  color: #011632;
  font-weight: 700;
}

.hot-item {
  margin-top: 24rpx;
  display: flex;
  align-items: center;
}

.rank {
  width: 67rpx;
  height: 67rpx;
  border-radius: 13rpx;
  background: #dcb49b;
  font-size: 31rpx;
  color: #8e2f00;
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
  width: 127rpx;
  height: 83rpx;
  border-radius: 4rpx;
  background: linear-gradient(180deg, #8ab6db 0%, #6a8ea6 100%);
}

.more-row {
  margin-top: 20rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #727272;
}

.more-arrow {
  font-size: 50rpx;
  line-height: 1;
}

.more-text {
  margin-left: 10rpx;
  font-size: 28rpx;
  line-height: 1;
}

.ai-card {
  margin-top: 56rpx;
  width: 660rpx;
  height: 203rpx;
  border-radius: 47rpx;
  background: #f5f5f5;
  box-shadow: 0 0 37rpx rgba(0, 0, 0, 0.25);
  padding: 30rpx 37rpx;
  box-sizing: border-box;
}

.ai-placeholder {
  font-size: 30rpx;
  line-height: 42rpx;
  color: #727272;
}

.ai-actions {
  margin-top: 41rpx;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.left-actions,
.right-actions {
  display: flex;
  gap: 20rpx;
}

.action-symbol {
  font-size: 52rpx;
  line-height: 1;
  color: #3e3e3e;
}

.circle-btn {
  width: 52rpx;
  height: 52rpx;
  border-radius: 50%;
  border: 2rpx solid #c0c0c0;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #3e3e3e;
  background: #fff;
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
  border-radius: 999rpx;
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

.tab-item.active::before {
  content: '';
  position: absolute;
  inset: 0 -4rpx;
  border-radius: 999rpx;
  background: #e5f3ff;
}

.tab-icon {
  width: 45rpx;
  height: 45rpx;
  position: relative;
  z-index: 1;
}

.home-icon::before {
  content: '';
  position: absolute;
  left: 10rpx;
  top: 6rpx;
  width: 24rpx;
  height: 22rpx;
  border: 4rpx solid currentColor;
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
  border-left: 4rpx solid currentColor;
  border-top: 4rpx solid currentColor;
  transform: rotate(45deg);
}

.nav-icon::before {
  content: '';
  position: absolute;
  left: 17rpx;
  top: 4rpx;
  width: 11rpx;
  height: 30rpx;
  border: 4rpx solid currentColor;
  border-bottom: 0;
  transform: rotate(12deg);
}

.nav-icon::after {
  content: '';
  position: absolute;
  left: 18rpx;
  top: 23rpx;
  border-left: 7rpx solid transparent;
  border-right: 7rpx solid transparent;
  border-top: 12rpx solid currentColor;
}

.trip-icon::before {
  content: '';
  position: absolute;
  left: 6rpx;
  top: 14rpx;
  width: 30rpx;
  height: 4rpx;
  border-radius: 4rpx;
  background: currentColor;
  transform: rotate(-16deg);
}

.trip-icon::after {
  content: '';
  position: absolute;
  left: 16rpx;
  top: 20rpx;
  width: 14rpx;
  height: 14rpx;
  border: 4rpx solid currentColor;
  border-radius: 50%;
}

.diary-icon::before {
  content: '';
  position: absolute;
  left: 9rpx;
  top: 6rpx;
  width: 25rpx;
  height: 32rpx;
  border: 4rpx solid currentColor;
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
  background: currentColor;
  box-shadow: 0 8rpx 0 currentColor, 0 -8rpx 0 currentColor;
}

.tab-icon,
.tab-text {
  color: #8a8a8a;
}

.active-icon,
.tab-text.active {
  color: #0088ff;
}

.tab-text {
  position: relative;
  z-index: 1;
  margin-top: 2rpx;
  font-size: 19rpx;
  line-height: 22rpx;
  font-weight: 600;
}

.home-indicator {
  position: fixed;
  left: 241rpx;
  bottom: calc(16rpx + env(safe-area-inset-bottom));
  width: 269rpx;
  height: 9rpx;
  border-radius: 10rpx;
  background: #b4b4b7;
  z-index: 7;
}
</style>

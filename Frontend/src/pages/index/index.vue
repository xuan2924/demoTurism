<template>
  <view class="page">
    <view class="top-area">
      <view class="menu-btn">
        <view class="menu-line"></view>
        <view class="menu-line"></view>
        <view class="menu-line"></view>
      </view>
      <view class="search-bar">
        <view class="search-icon"></view>
      </view>
      <view class="avatar"></view>
    </view>

    <view class="welcome">
      <text class="hello">用户，你好</text>
      <text class="title">接下来要做些什么？</text>
    </view>

    <view class="quick-actions">
      <view class="action-chip">
        <text class="chip-icon">↗</text>
        <text class="chip-text">行程规划</text>
      </view>
      <view class="action-chip">
        <text class="chip-icon">◉</text>
        <text class="chip-text">实时导航</text>
      </view>
      <view class="action-chip">
        <text class="chip-icon">▤</text>
        <text class="chip-text">日记广场</text>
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
          <text class="action-symbol">☰</text>
        </view>
        <view class="right-actions">
          <view class="circle-btn">
            <text>◉</text>
          </view>
          <view class="circle-btn">
            <text>➤</text>
          </view>
        </view>
      </view>
    </view>

    <view class="safe-gap"></view>
  </view>
</template>

<script setup lang="ts">
interface HotItem {
  rank: number
  name: string
  desc: string
}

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
  padding: 134rpx 45rpx 40rpx;
  box-sizing: border-box;
}

.top-area {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
}

.menu-btn {
  width: 74rpx;
  height: 74rpx;
  border-radius: 37rpx;
  border: 2rpx solid #cbcbcb;
  background: rgba(235, 235, 235, 0.47);
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 9rpx;
  padding: 0 22rpx;
  box-sizing: border-box;
}

.menu-line {
  width: 30rpx;
  height: 0;
  border-top: 4rpx solid #333333;
}

.search-bar {
  width: 347rpx;
  height: 74rpx;
  border-radius: 37rpx;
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
  background: #434649;
  right: -12rpx;
  bottom: -3rpx;
  transform: rotate(45deg);
}

.avatar {
  width: 74rpx;
  height: 74rpx;
  border-radius: 50%;
  border: 2rpx solid #a7d6ff;
  background: radial-gradient(circle at 30% 30%, #dff4ff 0%, #a8dfff 100%);
  box-shadow: 0 7rpx 14rpx rgba(140, 215, 255, 0.3), inset 0 7rpx 18rpx rgba(97, 202, 255, 0.83);
}

.welcome {
  margin-top: 112rpx;
}

.hello {
  display: block;
  font-size: 37rpx;
  font-weight: 500;
  color: #000000;
  line-height: 52rpx;
}

.title {
  display: block;
  margin-top: 7rpx;
  font-size: 52rpx;
  font-weight: 600;
  color: #000000;
  line-height: 73rpx;
}

.quick-actions {
  margin-top: 69rpx;
  display: flex;
  flex-direction: row;
  justify-content: space-between;
}

.action-chip {
  width: 205rpx;
  height: 74rpx;
  border-radius: 37rpx;
  border: 2rpx solid #c6c6c6;
  background: #f5f5f5;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10rpx;
  box-sizing: border-box;
}

.chip-icon {
  font-size: 28rpx;
  color: #c69655;
}

.chip-text {
  font-size: 50rpx;
  color: #212121;
  transform: scale(0.5);
  transform-origin: left center;
}

.hot-card {
  margin-top: 70rpx;
  width: 660rpx;
  border-radius: 37rpx;
  background: #b8d8e8;
  padding: 22rpx 37rpx 30rpx;
  box-sizing: border-box;
}

.hot-title {
  display: block;
  text-align: center;
  font-size: 67rpx;
  line-height: 62rpx;
  transform: scale(0.5);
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
  font-size: 61rpx;
  transform: scale(0.5);
  color: #8e2f00;
  display: flex;
  align-items: center;
  justify-content: center;
  line-height: 1;
}

.item-main {
  margin-left: 18rpx;
  flex: 1;
}

.item-title {
  display: block;
  font-size: 72rpx;
  transform: scale(0.5);
  transform-origin: left center;
  color: #000000;
  line-height: 1.1;
}

.item-sub {
  display: block;
  margin-top: 3rpx;
  font-size: 58rpx;
  transform: scale(0.5);
  transform-origin: left center;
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
  font-size: 56rpx;
  transform: scale(0.5);
}

.ai-card {
  margin-top: 56rpx;
  width: 660rpx;
  height: 203rpx;
  border-radius: 47rpx;
  background: #f5f5f5;
  box-shadow: 0 0 37rpx rgba(0, 0, 0, 0.25);
  padding: 30rpx 37rpx 30rpx;
  box-sizing: border-box;
}

.ai-placeholder {
  font-size: 60rpx;
  transform: scale(0.5);
  transform-origin: left center;
  color: #727272;
}

.ai-actions {
  margin-top: 41rpx;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.left-actions {
  display: flex;
  gap: 24rpx;
}

.action-symbol {
  font-size: 52rpx;
  color: #3e3e3e;
}

.right-actions {
  display: flex;
  gap: 20rpx;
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
  background: #ffffff;
}

.safe-gap {
  height: 120rpx;
}
</style>

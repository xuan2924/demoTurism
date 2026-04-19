<template>
  <view class="page">
    <view class="map-area">
      <view class="map-texture"></view>
      <view class="status-bar">
        <text class="status-time">9:41</text>
        <view class="status-icons">
          <view class="signal"><view></view><view></view><view></view><view></view></view>
          <view class="wifi"></view>
          <view class="battery"></view>
        </view>
      </view>

      <view class="scene-switch">
        <view class="scene-item active"><text class="scene-text active-text">室外</text></view>
        <view class="scene-item" @click="goPage('/pages/navigation/indoor')"><text class="scene-text">室内</text></view>
      </view>
      <view class="avatar"></view>
      <view class="radar-btn"><text class="radar-icon">⌖</text></view>
    </view>

    <view class="content-area">
      <view class="panel-group">
        <view class="route-card">
          <view class="route-box">
            <view class="route-line"></view>
            <view class="route-point start"></view>
            <view class="route-point end"></view>
            <view class="route-row" v-for="point in points" :key="point.name">
              <text class="route-name">{{ point.name }}</text>
              <text class="route-close" v-if="point.closable">×</text>
            </view>
            <text class="route-swap">⇅</text>
          </view>
          <view class="route-add">
            <view class="add-icon">+</view>
            <text class="add-text">途经点</text>
          </view>
        </view>

        <view class="strategy-tabs">
          <view class="strategy-item active"><text class="strategy-text active-text">最短距离</text></view>
          <view class="strategy-item"><text class="strategy-text">最短时间</text></view>
          <view class="strategy-item"><text class="strategy-text">交通工具</text></view>
        </view>

        <view class="path-list">
          <view class="path-row" v-for="item in pathList" :key="item.idx" :class="{ first: item.idx === 1 }">
            <view class="idx">{{ item.idx }}</view>
            <view class="path-main">
              <text class="path-name">{{ item.name }}</text>
              <text class="path-sub">{{ item.meta }}</text>
            </view>
            <view class="result-box" v-if="item.idx === 1">
              <text class="result-distance">60km</text>
              <text class="result-time">3h 39min</text>
            </view>
          </view>
        </view>
      </view>

      <view class="input-bar">
        <text class="ask-text">你可以在这里询问AI路线</text>
        <view class="ask-actions"><view class="round-btn">⌕</view><view class="round-btn">➤</view></view>
      </view>
    </view>

    <view class="tabbar">
      <view class="tabbar-bg"></view>
      <view class="tab-item" @click="goTab('/pages/index/index')"><text class="tab-icon">⌂</text><text class="tab-text">首页</text></view>
      <view class="tab-item active" @click="goTab('/pages/navigation/outdoor')"><view class="tab-selected"></view><text class="tab-icon active-text">⌖</text><text class="tab-text active-text">导航</text></view>
      <view class="tab-item" @click="goTab('/pages/trip/index')"><text class="tab-icon">◌</text><text class="tab-text">我的行程</text></view>
      <view class="tab-item" @click="goTab('/pages/diary/index')"><text class="tab-icon">▤</text><text class="tab-text">日记广场</text></view>
    </view>
    <view class="home-indicator"></view>
  </view>
</template>

<script setup lang="ts">
interface RoutePoint {
  name: string
  closable: boolean
}

interface PathItem {
  idx: number
  name: string
  meta: string
}

const points: RoutePoint[] = [
  { name: '我的位置', closable: false },
  { name: '北京航空航天大学', closable: true },
  { name: '北京大学', closable: true },
  { name: '北京邮电大学', closable: false },
]

const pathList: PathItem[] = [
  { idx: 1, name: '我的位置——北京航空航天大学', meta: '20km  1h13min' },
  { idx: 2, name: '北京航空航天大学——北京大学', meta: '20km  1h13min' },
  { idx: 3, name: '北京大学——北京邮电大学', meta: '20km  1h13min' },
]

function goTab(url: string) {
  uni.switchTab({ url })
}

function goPage(url: string) {
  uni.navigateTo({ url })
}
</script>

<style scoped>
.page {
  height: 100vh;
  overflow: hidden;
  background: #e7edf1;
  position: relative;
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
}

.map-area {
  height: 640rpx;
  flex: 0 0 640rpx;
  position: relative;
  overflow: hidden;
  background: #d5ddc9;
}

.map-texture {
  position: absolute;
  inset: 0;
  background:
    linear-gradient(20deg, rgba(248, 185, 51, 0.75) 2rpx, transparent 2rpx) 0 0 / 180rpx 96rpx,
    linear-gradient(90deg, rgba(242, 174, 36, 0.7) 2rpx, transparent 2rpx) 0 0 / 120rpx 132rpx,
    linear-gradient(0deg, rgba(90, 172, 103, 0.28) 2rpx, transparent 2rpx) 0 0 / 148rpx 148rpx,
    #e1e8d9;
}

.status-bar {
  position: relative;
  z-index: 2;
  padding: calc(var(--status-bar-height) + 8rpx) 44rpx 0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.status-time {
  font-size: 48rpx;
  font-weight: 600;
  color: #000;
  line-height: 1;
}

.status-icons {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.signal {
  display: flex;
  align-items: flex-end;
  gap: 3rpx;
}

.signal view {
  width: 4rpx;
  background: #000;
  border-radius: 2rpx;
}

.signal view:nth-child(1) { height: 8rpx; }
.signal view:nth-child(2) { height: 12rpx; }
.signal view:nth-child(3) { height: 16rpx; }
.signal view:nth-child(4) { height: 20rpx; }

.wifi {
  width: 22rpx;
  height: 16rpx;
  border: 3rpx solid #000;
  border-bottom: 0;
  border-top-left-radius: 18rpx;
  border-top-right-radius: 18rpx;
}

.battery {
  position: relative;
  width: 44rpx;
  height: 22rpx;
  border: 3rpx solid #000;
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
  background: #000;
}

.scene-switch {
  position: absolute;
  top: 147rpx;
  left: 274rpx;
  width: 202rpx;
  height: 52rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.65);
  box-shadow: 0 14rpx 36rpx rgba(0, 0, 0, 0.12);
  display: flex;
  align-items: center;
  padding: 0 8rpx;
  box-sizing: border-box;
  z-index: 2;
}

.scene-item {
  width: 93rpx;
  height: 47rpx;
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.scene-item.active {
  background: #e5f3ff;
}

.scene-text {
  font-size: 30rpx;
  font-weight: 600;
  color: #8a8a8a;
  line-height: 1;
}

.active-text {
  color: #0088ff;
}

.avatar {
  position: absolute;
  top: 134rpx;
  right: 18rpx;
  width: 74rpx;
  height: 74rpx;
  border-radius: 50%;
  border: 2rpx solid #a7d6ff;
  background: radial-gradient(circle at 34% 35%, #d9f4ff 0%, #89d7ff 68%, #5ab7f5 100%);
  box-shadow: 0 8rpx 14rpx rgba(140, 215, 255, 0.3), inset 0 8rpx 18rpx rgba(97, 202, 255, 0.83);
  z-index: 2;
}

.radar-btn {
  position: absolute;
  right: 30rpx;
  bottom: 18rpx;
  width: 52rpx;
  height: 52rpx;
  border-radius: 9rpx;
  background: #fff;
  box-shadow: 0 0 4rpx rgba(0, 0, 0, 0.25), inset 0 0 4rpx rgba(0, 0, 0, 0.25);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2;
}

.radar-icon {
  font-size: 30rpx;
  color: #333;
  line-height: 1;
}

.content-area {
  flex: 1;
  min-height: 0;
  padding: 20rpx 41rpx 188rpx;
  display: flex;
  flex-direction: column;
  gap: 20rpx;
  box-sizing: border-box;
  overflow: hidden;
}

.panel-group {
  width: 668rpx;
  border-radius: 37rpx;
  background: #f5f5f5;
  box-shadow: 0 0 18rpx rgba(0, 0, 0, 0.25);
  padding: 18rpx 20rpx 24rpx;
  box-sizing: border-box;
  flex: 1;
  min-height: 0;
  overflow: hidden;
}

.route-card {
  height: 186rpx;
  display: flex;
  justify-content: space-between;
  margin-bottom: 18rpx;
}

.route-box {
  width: 486rpx;
  height: 186rpx;
  border-radius: 30rpx;
  background: #e5e3e3;
  position: relative;
  padding: 12rpx 54rpx 12rpx 34rpx;
  box-sizing: border-box;
}

.route-line {
  position: absolute;
  left: 22rpx;
  top: 30rpx;
  height: 120rpx;
  border-left: 2rpx solid #c1c1c1;
}

.route-point {
  position: absolute;
  left: 15rpx;
  width: 12rpx;
  height: 12rpx;
  border-radius: 50%;
}

.route-point.start { top: 14rpx; background: #54cb77; }
.route-point.end { bottom: 14rpx; background: #ff5b63; }

.route-row {
  height: 40rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.route-name {
  max-width: 350rpx;
  font-size: 27rpx;
  line-height: 34rpx;
  color: #333;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.route-close {
  font-size: 30rpx;
  line-height: 1;
  color: #666;
}

.route-swap {
  position: absolute;
  right: 24rpx;
  top: 74rpx;
  font-size: 38rpx;
  color: #666;
}

.route-add {
  width: 110rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8rpx;
}

.add-icon {
  width: 42rpx;
  height: 42rpx;
  border-radius: 50%;
  border: 6rpx solid #333;
  box-sizing: border-box;
  font-size: 36rpx;
  color: #333;
  line-height: 30rpx;
  text-align: center;
}

.add-text {
  font-size: 25rpx;
  line-height: 1;
  color: #222;
}

.strategy-tabs {
  display: flex;
  justify-content: space-between;
  gap: 8rpx;
  margin-bottom: 18rpx;
}

.strategy-item {
  width: 203rpx;
  height: 47rpx;
  border-radius: 9rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.strategy-item.active {
  background: #e5f3ff;
}

.strategy-text {
  font-size: 31rpx;
  font-weight: 600;
  color: #8a8a8a;
  line-height: 1;
}

.path-list {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 14rpx;
}

.path-row {
  min-height: 76rpx;
  display: flex;
  align-items: flex-start;
  gap: 12rpx;
  position: relative;
}

.path-row.first {
  padding-right: 150rpx;
}

.idx {
  width: 34rpx;
  height: 34rpx;
  border-radius: 9rpx;
  border: 2rpx solid #dfdfdf;
  font-size: 26rpx;
  font-weight: 600;
  color: #111;
  display: flex;
  align-items: center;
  justify-content: center;
  flex: 0 0 34rpx;
  margin-top: 4rpx;
}

.path-main {
  min-width: 0;
  flex: 1;
}

.path-row.first .path-main {
  padding-right: 150rpx;
  box-sizing: border-box;
}

.path-name,
.path-sub {
  display: block;
  overflow: visible;
  text-overflow: clip;
  white-space: normal;
  word-break: break-all;
}

.path-name {
  font-size: 29rpx;
  line-height: 36rpx;
  color: #000;
}

.path-sub {
  margin-top: 4rpx;
  font-size: 28rpx;
  line-height: 34rpx;
  color: #727272;
}

.result-box {
  position: absolute;
  right: 20rpx;
  top: 50%;
  transform: translateY(-50%);
  width: 150rpx;
  height: 120rpx;
  border-radius: 15rpx;
  background: #cce6fa;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12rpx;
}

.result-distance,
.result-time {
  font-size: 30rpx;
  color: #0088ff;
  font-weight: 600;
  line-height: 1;
}

.input-bar {
  width: 668rpx;
  height: 90rpx;
  border-radius: 28rpx;
  background: #fff;
  box-shadow: 0 0 32rpx rgba(0, 0, 0, 0.22);
  padding: 0 22rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex: 0 0 90rpx;
  box-sizing: border-box;
}

.ask-text {
  font-size: 32rpx;
  color: #727272;
  line-height: 1;
}

.ask-actions {
  display: flex;
  gap: 12rpx;
}

.round-btn {
  width: 52rpx;
  height: 52rpx;
  border-radius: 50%;
  border: 2rpx solid #c0c0c0;
  background: #f3f3f3;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #3e3e3e;
  font-size: 30rpx;
}

.tabbar {
  position: fixed;
  left: 47rpx;
  bottom: calc(54rpx + env(safe-area-inset-bottom));
  width: 657rpx;
  height: 93rpx;
  border-radius: 58rpx;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 6rpx;
  box-sizing: border-box;
  z-index: 10;
}

.tabbar-bg {
  position: absolute;
  inset: 0;
  border-radius: 58rpx;
  background: rgba(255, 255, 255, 0.72);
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
  cursor: pointer;
}

.tab-selected {
  position: absolute;
  inset: 0 -4rpx;
  border-radius: 999rpx;
  background: #e5f3ff;
}

.tab-icon,
.tab-text {
  position: relative;
  z-index: 1;
  color: #8a8a8a;
}

.tab-icon {
  font-size: 34rpx;
  line-height: 1;
}

.tab-text {
  margin-top: 4rpx;
  font-size: 22rpx;
  line-height: 1;
  font-weight: 600;
}

.home-indicator {
  position: fixed;
  left: 241rpx;
  width: 269rpx;
  height: 9rpx;
  border-radius: 10rpx;
  bottom: calc(16rpx + env(safe-area-inset-bottom));
  background: #b4b4b7;
  z-index: 9;
}
</style>

<template>
  <view class="page">
    <view class="map-area">
      <view class="map-texture"></view>

      <view class="status-bar">
        <text class="status-time">9:41</text>
        <view class="status-icons">
          <view class="signal">
            <view class="signal-bar"></view>
            <view class="signal-bar"></view>
            <view class="signal-bar"></view>
            <view class="signal-bar"></view>
          </view>
          <view class="wifi"></view>
          <view class="battery"></view>
        </view>
      </view>

      <view class="scene-switch">
        <view class="scene-item active">
          <text class="scene-text active-text">室外</text>
        </view>
        <view class="scene-item">
          <text class="scene-text">室内</text>
        </view>
      </view>

      <view class="avatar"></view>

      <view class="radar-btn">
        <text class="radar-icon">◎</text>
      </view>
    </view>

    <view class="panel-group">
      <view class="card route-card">
        <view class="route-left">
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
        </view>
        <view class="route-right">
          <view class="add-icon">+</view>
          <text class="add-text">途经点</text>
        </view>
      </view>

      <view class="card strategy-card">
        <view class="strategy-tabs">
          <view class="strategy-item active">
            <text class="strategy-text active-text">最短距离</text>
          </view>
          <view class="strategy-item">
            <text class="strategy-text">最短时间</text>
          </view>
          <view class="strategy-item">
            <text class="strategy-text">交通工具</text>
          </view>
        </view>

        <view class="strategy-body">
          <view class="path-list">
            <view class="path-row" v-for="item in pathList" :key="item.idx">
              <view class="idx">{{ item.idx }}</view>
              <view class="path-main">
                <text class="path-name">{{ item.name }}</text>
                <text class="path-sub">20km&nbsp;&nbsp;1h13min</text>
              </view>
            </view>
          </view>

          <view class="result-box">
            <text class="result-distance">60km</text>
            <text class="result-time">3h 39min</text>
          </view>
        </view>
      </view>

      <view class="card ask-card">
        <text class="ask-text">你可以在这里询问AI路线</text>
        <view class="ask-actions">
          <view class="round-btn">
            <text>◉</text>
          </view>
          <view class="round-btn">
            <text>➤</text>
          </view>
        </view>
      </view>
    </view>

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
interface RoutePoint {
  name: string
  closable: boolean
}

interface PathItem {
  idx: number
  name: string
}

interface TabItem {
  text: string
  icon: string
  active: boolean
}

const points: RoutePoint[] = [
  { name: '我的位置', closable: false },
  { name: '北京航空航天大学', closable: true },
  { name: '北京大学', closable: true },
  { name: '北京邮电大学', closable: false },
]

const pathList: PathItem[] = [
  { idx: 1, name: '我的位置——北京航空航天大学' },
  { idx: 2, name: '北京航空航天大学——北京大学' },
  { idx: 3, name: '北京大学——北京邮电大学' },
]

const tabs: TabItem[] = [
  { text: '首页', icon: '⌂', active: false },
  { text: '导航', icon: '⌖', active: true },
  { text: '我的行程', icon: '⚉', active: false },
  { text: '日记广场', icon: '▥', active: false },
]
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #e7edf1;
  position: relative;
  padding-bottom: calc(180rpx + env(safe-area-inset-bottom));
  box-sizing: border-box;
}

.map-area {
  height: 750rpx;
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
  color: #000000;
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

.signal-bar {
  width: 4rpx;
  background: #000000;
  border-radius: 2rpx;
}

.signal-bar:nth-child(1) {
  height: 8rpx;
}

.signal-bar:nth-child(2) {
  height: 12rpx;
}

.signal-bar:nth-child(3) {
  height: 16rpx;
}

.signal-bar:nth-child(4) {
  height: 20rpx;
}

.wifi {
  width: 22rpx;
  height: 16rpx;
  border: 3rpx solid #000000;
  border-top-left-radius: 18rpx;
  border-top-right-radius: 18rpx;
  border-bottom: 0;
}

.battery {
  width: 44rpx;
  height: 22rpx;
  border: 3rpx solid #000000;
  border-radius: 8rpx;
  position: relative;
}

.battery::after {
  content: '';
  position: absolute;
  right: -6rpx;
  top: 6rpx;
  width: 4rpx;
  height: 10rpx;
  border-radius: 2rpx;
  background: #000000;
}

.scene-switch {
  position: absolute;
  top: 147rpx;
  left: 274rpx;
  width: 202rpx;
  height: 52rpx;
  border-radius: 296rpx;
  background: rgba(255, 255, 255, 0.65);
  box-shadow: 0 14rpx 36rpx rgba(0, 0, 0, 0.12);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 8rpx;
  box-sizing: border-box;
  z-index: 2;
}

.scene-item {
  width: 93rpx;
  height: 47rpx;
  border-radius: 100rpx;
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
  background: #ffffff;
  box-shadow: 0 0 4rpx rgba(0, 0, 0, 0.25), inset 0 0 4rpx rgba(0, 0, 0, 0.25);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2;
}

.radar-icon {
  font-size: 30rpx;
  color: #333333;
  line-height: 1;
}

.panel-group {
  margin: 22rpx 41rpx 0;
  display: flex;
  flex-direction: column;
  gap: 14rpx;
}

.card {
  width: 668rpx;
  border-radius: 37rpx;
  background: #f5f5f5;
  box-shadow: 0 0 18rpx rgba(0, 0, 0, 0.25);
  box-sizing: border-box;
}

.route-card {
  height: 235rpx;
  padding: 15rpx 22rpx;
  display: flex;
  justify-content: space-between;
}

.route-left {
  width: 491rpx;
  height: 205rpx;
  border-radius: 30rpx;
  background: #e5e3e3;
  position: relative;
}

.route-box {
  position: relative;
  padding: 14rpx 24rpx 12rpx 34rpx;
}

.route-line {
  position: absolute;
  left: 22rpx;
  top: 30rpx;
  width: 0;
  height: 132rpx;
  border-left: 2rpx solid #c1c1c1;
}

.route-point {
  position: absolute;
  left: 15rpx;
  width: 12rpx;
  height: 12rpx;
  border-radius: 50%;
}

.route-point.start {
  top: 14rpx;
  background: #54cb77;
}

.route-point.end {
  bottom: 14rpx;
  background: #ff5b63;
}

.route-row {
  height: 45rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.route-name {
  font-size: 57rpx;
  color: #333333;
  transform: scale(0.5);
  transform-origin: left center;
}

.route-close {
  margin-right: 32rpx;
  font-size: 44rpx;
  color: #666666;
}

.route-swap {
  position: absolute;
  right: 34rpx;
  top: 85rpx;
  font-size: 48rpx;
  color: #666666;
}

.route-right {
  width: 118rpx;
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
  border: 6rpx solid #333333;
  box-sizing: border-box;
  font-size: 36rpx;
  color: #333333;
  line-height: 30rpx;
  text-align: center;
}

.add-text {
  font-size: 50rpx;
  color: #222222;
  transform: scale(0.5);
}

.strategy-card {
  height: 330rpx;
  padding: 15rpx 20rpx;
}

.strategy-tabs {
  display: flex;
  justify-content: space-between;
  gap: 8rpx;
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

.strategy-body {
  margin-top: 20rpx;
  display: flex;
  justify-content: space-between;
}

.path-list {
  width: 442rpx;
  display: flex;
  flex-direction: column;
  gap: 6rpx;
}

.path-row {
  display: flex;
  align-items: flex-start;
  gap: 10rpx;
}

.idx {
  width: 34rpx;
  height: 34rpx;
  border-radius: 9rpx;
  border: 2rpx solid #dfdfdf;
  font-size: 26rpx;
  font-weight: 600;
  color: #111111;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: 4rpx;
}

.path-main {
  flex: 1;
}

.path-name {
  display: block;
  font-size: 58rpx;
  color: #000000;
  transform: scale(0.5);
  transform-origin: left center;
}

.path-sub {
  display: block;
  margin-top: -2rpx;
  font-size: 58rpx;
  color: #727272;
  transform: scale(0.5);
  transform-origin: left center;
}

.result-box {
  width: 166rpx;
  height: 192rpx;
  border-radius: 15rpx;
  background: #cce6fa;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16rpx;
  margin-top: 38rpx;
}

.result-distance,
.result-time {
  font-size: 72rpx;
  color: #0088ff;
  transform: scale(0.5);
  font-weight: 600;
  line-height: 1;
}

.ask-card {
  height: 90rpx;
  padding: 0 22rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.ask-text {
  font-size: 67rpx;
  color: #727272;
  transform: scale(0.5);
  transform-origin: left center;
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
  left: 41rpx;
  right: 41rpx;
  bottom: calc(20rpx + env(safe-area-inset-bottom));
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
  background: rgba(255, 255, 255, 0.65);
  box-shadow: 0 14rpx 36rpx rgba(0, 0, 0, 0.12);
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
  width: 181rpx;
  height: 93rpx;
  left: -4rpx;
  top: 0;
  border-radius: 100rpx;
  background: #e5f3ff;
}

.tab-icon {
  font-size: 34rpx;
  line-height: 1;
  color: #8a8a8a;
}

.tab-text {
  margin-top: 4rpx;
  font-size: 22rpx;
  line-height: 1;
  color: #8a8a8a;
  font-weight: 600;
}

.tab-text.active {
  color: #0088ff;
}

.home-indicator {
  position: fixed;
  left: 254rpx;
  width: 268rpx;
  height: 10rpx;
  border-radius: 99rpx;
  bottom: calc(2rpx + env(safe-area-inset-bottom));
  background: #1a1a1a;
  opacity: 0.8;
  z-index: 9;
}
</style>

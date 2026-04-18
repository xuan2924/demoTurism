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
        <view class="scene-item">
          <text class="scene-text">室外</text>
        </view>
        <view class="scene-item active">
          <text class="scene-text active-text">室内</text>
        </view>
      </view>

      <view class="avatar"></view>

      <view class="floor-nav">
        <view class="floor-item active">
          <text class="floor-text active-text">F3</text>
          <view class="floor-line"></view>
        </view>
        <view class="floor-item" v-for="item in floors" :key="item">
          <text class="floor-text">{{ item }}</text>
          <view class="floor-line" v-if="item !== 'B1'"></view>
        </view>
      </view>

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
            <view class="route-row" v-for="point in points" :key="point">
              <text class="route-name">{{ point }}</text>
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
        <view class="path-list">
          <view class="path-row" v-for="item in pathList" :key="item.idx">
            <view class="idx">{{ item.idx }}</view>
            <text class="path-name">{{ item.name }}</text>
          </view>
        </view>

        <view class="switch-list">
          <view class="switch-btn" v-for="item in floorSwitches" :key="item">
            <text class="switch-text">{{ item }}</text>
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
interface PathItem {
  idx: number
  name: string
}

interface TabItem {
  text: string
  icon: string
  active: boolean
}

const floors = ['F2', 'F1', 'B1']

const points = ['我的位置', '忽略这部分空白', 'S301教室']

const pathList: PathItem[] = [
  { idx: 1, name: '我的位置——F1楼梯口' },
  { idx: 2, name: 'F1楼梯口——F3楼梯口' },
  { idx: 3, name: 'F3楼梯口——S301教室' },
]

const floorSwitches = ['切换到F1地图', '切换到F3地图']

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
  height: 804rpx;
  position: relative;
  overflow: hidden;
  background: #d7ddce;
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
  top: 158rpx;
  left: 294rpx;
  width: 216rpx;
  height: 56rpx;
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
  width: 100rpx;
  height: 50rpx;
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
  top: 144rpx;
  right: 20rpx;
  width: 80rpx;
  height: 80rpx;
  border-radius: 50%;
  border: 2rpx solid #a7d6ff;
  background: radial-gradient(circle at 34% 35%, #d9f4ff 0%, #89d7ff 68%, #5ab7f5 100%);
  box-shadow: 0 8rpx 14rpx rgba(140, 215, 255, 0.3), inset 0 8rpx 18rpx rgba(97, 202, 255, 0.83);
  z-index: 2;
}

.floor-nav {
  position: absolute;
  top: 384rpx;
  right: 36rpx;
  width: 48rpx;
  height: 194rpx;
  border-radius: 12rpx;
  background: rgba(255, 255, 255, 0.9);
  z-index: 2;
  overflow: hidden;
}

.floor-item {
  width: 40rpx;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.floor-item.active {
  margin-top: 8rpx;
  border-radius: 16rpx;
  background: #d9ecfb;
}

.floor-item.active .floor-line {
  background: transparent;
}

.floor-text {
  margin-top: 4rpx;
  font-size: 40rpx;
  color: #999999;
  transform: scale(0.5);
  line-height: 1;
}

.floor-line {
  width: 40rpx;
  height: 2rpx;
  margin-top: 4rpx;
  background: #cfcfcf;
}

.radar-btn {
  position: absolute;
  right: 32rpx;
  top: 728rpx;
  width: 56rpx;
  height: 56rpx;
  border-radius: 10rpx;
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
  margin: 24rpx 44rpx 0;
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.card {
  width: 716rpx;
  border-radius: 36rpx;
  background: #f5f5f5;
  box-shadow: 0 0 18rpx rgba(0, 0, 0, 0.25);
  box-sizing: border-box;
}

.route-card {
  height: 252rpx;
  padding: 16rpx 24rpx;
  display: flex;
  justify-content: space-between;
}

.route-left {
  width: 526rpx;
  height: 220rpx;
  border-radius: 30rpx;
  background: #e5e3e3;
  position: relative;
}

.route-box {
  position: relative;
  padding: 12rpx 24rpx 12rpx 34rpx;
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
  height: 64rpx;
  display: flex;
  align-items: center;
}

.route-name {
  font-size: 46rpx;
  color: #333333;
  line-height: 1;
}

.route-swap {
  position: absolute;
  right: 30rpx;
  top: 82rpx;
  font-size: 46rpx;
  color: #666666;
}

.route-right {
  width: 74rpx;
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
  font-size: 30rpx;
  color: #222222;
  line-height: 1;
}

.strategy-card {
  height: 354rpx;
  padding: 40rpx;
  display: flex;
  justify-content: space-between;
}

.path-list {
  width: 432rpx;
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}

.path-row {
  display: flex;
  align-items: flex-start;
  gap: 12rpx;
}

.idx {
  width: 28rpx;
  height: 28rpx;
  border-radius: 8rpx;
  border: 2rpx solid #dfdfdf;
  font-size: 24rpx;
  font-weight: 600;
  color: #111111;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: 2rpx;
}

.path-name {
  font-size: 44rpx;
  color: #333333;
  line-height: 1;
}

.switch-list {
  width: 172rpx;
  height: 244rpx;
  background: #000000;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.switch-btn {
  width: 172rpx;
  height: 38rpx;
  border-radius: 18rpx;
  border: 2rpx solid #d7d7d7;
  background: #f2f2f2;
  display: flex;
  justify-content: center;
  align-items: center;
  box-sizing: border-box;
}

.switch-text {
  font-size: 34rpx;
  color: #a8a8a8;
  transform: scale(0.5);
  line-height: 1;
}

.ask-card {
  height: 96rpx;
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

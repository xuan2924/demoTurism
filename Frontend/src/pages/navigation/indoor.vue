<template>
  <view class="page">
    <view class="map-area">
      <view class="map-texture"></view>

      <view class="scene-switch">
        <view class="scene-item" @click="goOutdoor"><text class="scene-text">室外</text></view>
        <view class="scene-item active"><text class="scene-text active-text">室内</text></view>
      </view>
      <view class="avatar" @click="uni.navigateTo({ url: '/pages/profile/index' })"></view>
      <view class="floor-nav">
        <view class="floor-item" :class="{ active: floor === currentFloor }" v-for="(floor, idx) in allFloors" :key="floor">
          <text class="floor-text" :class="{ 'active-text': floor === currentFloor }">{{ floor }}</text>
          <view class="floor-line" v-if="idx !== allFloors.length - 1"></view>
        </view>
      </view>
      <view class="radar-btn"><text class="radar-icon">⌖</text></view>
    </view>

    <view class="content-area">
      <view class="panel-group">
        <view class="route-card">
          <view class="route-box">
            <view class="route-line"></view>
            <view class="route-point start"></view>
            <view class="route-point end"></view>
            <view class="route-row" v-for="(point, i) in points" :key="i">
              <text class="route-name">{{ point.name }}</text>
              <text class="route-close" v-if="point.closable" @click="removePoint(i)">×</text>
            </view>
            <text class="route-swap">⇅</text>
          </view>
          <view class="route-add" @click="addPoint">
            <view class="add-icon"><image class="add-icon-svg" src="/static/icons/plus.svg" mode="aspectFit" /></view>
            <text class="add-text">途经点</text>
          </view>
        </view>

        <scroll-view show-scrollbar="false" scroll-y class="path-list">
          <view class="path-row" v-for="item in pathList" :key="item.idx" :class="{ first: item.idx === 1 }">
            <view class="idx">{{ item.idx }}</view>
            <view class="path-main">
              <text class="path-name">{{ item.name }}</text>
            </view>
            <view class="path-switch" v-if="item.switchText">
              <text class="switch-text">{{ item.switchText }}</text>
            </view>
          </view>
        </scroll-view>
      </view>

      <view class="input-bar input-bar-bottom">
        <text class="ask-text">你可以在这里询问AI路线</text>
        <view class="ask-actions">
          <view class="round-btn"><image class="round-svg" src="/static/icons/mic.svg" mode="aspectFit" /></view>
          <view class="round-btn"><image class="round-svg" src="/static/icons/send.svg" mode="aspectFit" /></view>
        </view>
      </view>
    </view>

    <view class="tabbar">
      <view class="tabbar-bg"></view>
      <view class="tab-item">
        <image class="tab-icon" src="/static/icons/home.svg" mode="aspectFit" />
        <text class="tab-text">首页</text>
      </view>
      <view class="tab-item active">
        <image class="tab-icon" src="/static/icons/nav-active.svg" mode="aspectFit" />
        <text class="tab-text active-text">导航</text>
      </view>
      <view class="tab-item">
        <image class="tab-icon" src="/static/icons/trip.svg" mode="aspectFit" />
        <text class="tab-text">我的行程</text>
      </view>
      <view class="tab-item">
        <image class="tab-icon" src="/static/icons/location.svg" mode="aspectFit" />
        <text class="tab-text">发现</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, shallowRef } from 'vue'
import { onBackPress, onShow } from '@dcloudio/uni-app'

interface RoutePoint {
  name: string
  closable: boolean
}

interface PathItem {
  idx: number
  name: string
  switchText?: string
}

const MAX_WAYPOINTS = 5
const selectedSpotName = shallowRef('')

const allFloors = ['F3', 'F2', 'F1', 'B1']
const currentFloor = 'F3'
const points = ref<RoutePoint[]>([
  { name: '我的位置', closable: false },
  { name: 'S301教室', closable: false },
])
const pathList: PathItem[] = [
  { idx: 1, name: '我的位置——F1楼梯口', switchText: '切换到F1地图' },
  { idx: 2, name: 'F1楼梯口——F3楼梯口' },
  { idx: 3, name: 'F3楼梯口——S301教室', switchText: '切换到F3地图' },
]

onShow(() => {
  selectedSpotName.value = uni.getStorageSync('selectedSpot') || ''
})

function addPoint() {
  const waypointCount = points.value.length - 2
  if (waypointCount >= MAX_WAYPOINTS) return
  points.value.splice(points.value.length - 1, 0, { name: '新途经点', closable: true })
}

function removePoint(index: number) {
  if (!points.value[index]?.closable) return
  points.value.splice(index, 1)
}

function goOutdoor() {
  const pages = getCurrentPages()
  if (pages.length > 1) {
    uni.navigateBack({ delta: 1 })
  } else {
    uni.switchTab({ url: '/pages/navigation/outdoor' })
  }
}

onBackPress(() => {
  if (getCurrentPages().length <= 1) {
    uni.switchTab({ url: '/pages/navigation/outdoor' })
    return true
  }
  return false
})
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

.scene-switch {
  position: absolute;
  top: calc(var(--status-bar-height) + 80rpx);
  left: 50%;
  transform: translateX(-50%);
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
  top: calc(var(--status-bar-height) + 70rpx);
  right: 45rpx;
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
  top: 50%;
  right: 53rpx;
  transform: translateY(-50%);
  width: 64rpx;
  border-radius: 18rpx;
  background: rgba(255, 255, 255, 0.92);
  box-shadow: 0 6rpx 18rpx rgba(0, 0, 0, 0.12);
  z-index: 2;
  padding: 6rpx 8rpx;
  display: flex;
  flex-direction: column;
  align-items: stretch;
  box-sizing: border-box;
}

.floor-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.floor-item .floor-text {
  width: 100%;
  height: 44rpx;
  border-radius: 14rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24rpx;
  line-height: 1;
  color: #8a8a8a;
  box-sizing: border-box;
}

.floor-item.active .floor-text {
  background: #d9ecfb;
  color: #0088ff;
  font-weight: 600;
}

.floor-line {
  width: 32rpx;
  height: 2rpx;
  background: #d9d9d9;
  margin: 4rpx 0;
}

.radar-btn {
  position: absolute;
  right: 32rpx;
  bottom: 18rpx;
  width: 56rpx;
  height: 56rpx;
  border-radius: 10rpx;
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
  padding: 20rpx 45rpx calc(170rpx + env(safe-area-inset-bottom));
  display: flex;
  flex-direction: column;
  gap: 20rpx;
  box-sizing: border-box;
  overflow: hidden;
}

.panel-group {
  width: 100%;
  border-radius: 37rpx;
  background: #f5f5f5;
  box-shadow: 0 0 18rpx rgba(0, 0, 0, 0.25);
  padding: 18rpx 20rpx 24rpx;
  box-sizing: border-box;
  flex: 0 1 auto;
  min-height: 0;
  display: flex;
  flex-direction: column;
}

.route-card {
  display: flex;
  justify-content: space-between;
  align-items: stretch;
  margin-bottom: 22rpx;
}

.route-box {
  width: 486rpx;
  border-radius: 30rpx;
  background: #e5e3e3;
  position: relative;
  padding: 18rpx 110rpx 18rpx 34rpx;
  box-sizing: border-box;
}

.route-line {
  position: absolute;
  left: 22rpx;
  top: 46rpx;
  bottom: 46rpx;
  border-left: 2rpx solid #c1c1c1;
}

.route-point {
  position: absolute;
  left: 15rpx;
  width: 12rpx;
  height: 12rpx;
  border-radius: 50%;
}

.route-point.start { top: 40rpx; background: #54cb77; }
.route-point.end { bottom: 40rpx; background: #ff5b63; }

.route-row {
  height: 56rpx;
  display: flex;
  align-items: center;
}

.route-name {
  flex: 1;
  min-width: 0;
  font-size: 30rpx;
  line-height: 1;
  color: #333;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.route-swap {
  position: absolute;
  right: 28rpx;
  top: 50%;
  transform: translateY(-50%);
  font-size: 38rpx;
  color: #666;
  line-height: 1;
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
  width: 48rpx;
  height: 48rpx;
  border-radius: 50%;
  border: 3rpx solid #333;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  justify-content: center;
}

.add-icon-svg {
  width: 28rpx;
  height: 28rpx;
}

.add-text {
  font-size: 25rpx;
  line-height: 1;
  color: #222;
}

.path-list {
  flex: 1;
  height: 0;
  width: 100%;
  margin-top: 12rpx;
  margin-bottom: 12rpx;
}

.path-row {
  min-height: 56rpx;
  display: flex;
  align-items: center;
  gap: 12rpx;
  margin-top: 36rpx;
}

.path-row:first-child {
  margin-top: 0;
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
}

.path-main {
  min-width: 0;
  flex: 1;
}

.path-name {
  display: block;
  font-size: 29rpx;
  line-height: 36rpx;
  color: #000;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.path-switch {
  flex: 0 0 auto;
  height: 38rpx;
  padding: 0 16rpx;
  border-radius: 18rpx;
  border: 2rpx solid #d7d7d7;
  background: #f2f2f2;
  display: flex;
  justify-content: center;
  align-items: center;
  box-sizing: border-box;
}

.switch-text {
  font-size: 18rpx;
  line-height: 1;
  color: #a8a8a8;
}

.input-bar {
  width: 100%;
  height: 90rpx;
  border-radius: 28rpx;
  background: #fff;
  box-shadow: 0 0 32rpx rgba(0, 0, 0, 0.22);
  padding: 0 32rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex: 0 0 90rpx;
  box-sizing: border-box;
}

.input-bar-bottom {
  margin-top: auto;
}

.ask-text {
  font-size: 30rpx;
  color: #727272;
  line-height: 1;
}

.ask-actions {
  display: flex;
  align-items: center;
  gap: 20rpx;
}

.round-btn {
  width: 56rpx;
  height: 56rpx;
  border-radius: 50%;
  border: 2rpx solid #c0c0c0;
  background: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
}

.round-svg {
  width: 30rpx;
  height: 30rpx;
}

.tabbar {
  position: fixed;
  left: 45rpx;
  right: 45rpx;
  bottom: calc(40rpx + env(safe-area-inset-bottom));
  height: 100rpx;
  display: flex;
  justify-content: space-around;
  align-items: center;
  z-index: 10;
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
  justify-content: center;
  align-items: center;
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
  font-size: 20rpx;
  line-height: 1;
  font-weight: 500;
  color: #8a8a8a;
  white-space: nowrap;
}

.tab-text.active-text {
  color: #0088ff;
}

</style>


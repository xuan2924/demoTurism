<template>
  <view class="page">
    <view class="header-main">
      <view class="nav-content">
        <view class="back-btn" @click="goBack">
          <image class="back-icon" src="/static/icons/chevron-down.svg" mode="aspectFit" style="transform: rotate(90deg);" />
        </view>
        <text class="nav-title">行程详情</text>
        <view class="nav-right"></view>
      </view>
    </view>

    <scroll-view show-scrollbar="false" scroll-y class="content-scroll">
      <!-- 行程封面 -->
      <view class="cover-area">
        <view class="cover-content">
          <text class="trip-title">{{ tripData.title }}</text>
          <view class="trip-stats">
            <view class="stat-item">
              <text class="stat-value">{{ tripData.days }}</text>
              <text class="stat-label">行程天数</text>
            </view>
            <view class="stat-divider"></view>
            <view class="stat-item">
              <text class="stat-value">{{ tripData.spots }}</text>
              <text class="stat-label">包含地点</text>
            </view>
          </view>
        </view>
      </view>

      <!-- 日期概览 -->
      <view class="day-list">
        <view class="day-item" v-for="(day, index) in dayList" :key="index">
          <view class="day-header">
            <text class="day-number">Day {{ index + 1 }}</text>
            <text class="day-date">{{ day.date }}</text>
          </view>
          <view class="spot-list">
            <view class="spot-item" v-for="(spot, sIndex) in day.spots" :key="sIndex">
              <view class="spot-marker">
                <view class="marker-dot"></view>
                <view class="marker-line" v-if="sIndex < day.spots.length - 1"></view>
              </view>
              <view class="spot-content">
                <text class="spot-name">{{ spot.name }}</text>
                <text class="spot-time">{{ spot.time }}</text>
              </view>
            </view>
          </view>
        </view>
      </view>

      <!-- 操作按钮 -->
      <view class="action-section">
        <view class="action-btn primary">
          <text class="action-text">开始导航</text>
        </view>
        <view class="action-btn secondary">
          <text class="action-text">编辑行程</text>
        </view>
      </view>

      <view class="content-bottom-space"></view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'

interface TripData {
  title: string
  days: string
  spots: string
}

interface DaySpot {
  name: string
  time: string
}

interface DayPlan {
  date: string
  spots: DaySpot[]
}

const tripData = ref<TripData>({
  title: '',
  days: '',
  spots: ''
})

const dayList = ref<DayPlan[]>([
  {
    date: '2024年3月15日',
    spots: [
      { name: '天安门广场', time: '09:00' },
      { name: '故宫博物院', time: '10:30' },
      { name: '景山公园', time: '14:00' }
    ]
  },
  {
    date: '2024年3月16日',
    spots: [
      { name: '八达岭长城', time: '08:00' },
      { name: '十三陵', time: '13:00' }
    ]
  },
  {
    date: '2024年3月17日',
    spots: [
      { name: '颐和园', time: '09:00' },
      { name: '圆明园遗址公园', time: '12:00' },
      { name: '北京大学', time: '15:00' }
    ]
  }
])

function goBack() {
  uni.navigateBack()
}

onLoad((options) => {
  if (options.data) {
    try {
      const parsed = JSON.parse(decodeURIComponent(options.data))
      tripData.value = parsed
    } catch (e) {
      console.error('解析行程数据失败', e)
    }
  }
})
</script>

<style scoped>
.page {
  position: relative;
  height: 100vh;
  overflow: hidden;
  background: #E7EDF1;
}

.header-main {
  position: fixed;
  left: 0;
  top: 0;
  z-index: 100;
  width: 750rpx;
  height: calc(46px + var(--status-bar-height));
  box-sizing: border-box;
  background: rgba(231, 237, 241, 0.95);
  backdrop-filter: blur(10px);
  padding-top: var(--status-bar-height);
}

.nav-content {
  position: relative;
  height: 46px;
  padding: 0 32rpx;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  justify-content: center;
}

.back-btn {
  position: absolute;
  left: 32rpx;
  width: 44rpx;
  height: 44rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.back-icon {
  width: 44rpx;
  height: 44rpx;
}

.nav-title {
  font-size: 32rpx;
  font-weight: 600;
  color: #333;
}

.nav-right {
  position: absolute;
  right: 32rpx;
  width: 44rpx;
  height: 44rpx;
}

.content-scroll {
  position: relative;
  z-index: 1;
  height: 100%;
  padding-top: calc(46px + var(--status-bar-height));
}

.cover-area {
  height: 340rpx;
  background: linear-gradient(135deg, #D0E4F5 0%, #B8DAF5 50%, #9ED0F5 100%);
  position: relative;
  display: flex;
  align-items: flex-end;
  padding: 32rpx;
  box-sizing: border-box;
}

.trip-title {
  font-size: 44rpx;
  font-weight: 700;
  color: #333;
  display: block;
}

.trip-stats {
  display: flex;
  align-items: center;
  gap: 32rpx;
  margin-top: 20rpx;
}

.stat-item {
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}

.stat-value {
  font-size: 32rpx;
  font-weight: 600;
  color: #333;
}

.stat-label {
  font-size: 22rpx;
  color: #666;
}

.stat-divider {
  width: 2rpx;
  height: 40rpx;
  background: rgba(0, 122, 255, 0.2);
}

.day-list {
  padding: 32rpx 45rpx;
}

.day-item {
  background: #FFFFFF;
  border-radius: 16rpx;
  padding: 28rpx;
  margin-bottom: 24rpx;
  box-shadow: 0 4rpx 16rpx rgba(0, 122, 255, 0.08);
}

.day-header {
  display: flex;
  align-items: center;
  gap: 16rpx;
  margin-bottom: 24rpx;
  padding-bottom: 20rpx;
  border-bottom: 2rpx solid #E7EDF1;
}

.day-number {
  font-size: 28rpx;
  font-weight: 700;
  color: #007AFF;
}

.day-date {
  font-size: 24rpx;
  color: #666;
}

.spot-list {
  display: flex;
  flex-direction: column;
}

.spot-item {
  display: flex;
  gap: 20rpx;
}

.spot-marker {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 24rpx;
}

.marker-dot {
  width: 16rpx;
  height: 16rpx;
  border-radius: 50%;
  background: #007AFF;
  flex-shrink: 0;
}

.marker-line {
  width: 2rpx;
  flex: 1;
  min-height: 40rpx;
  background: #E7EDF1;
}

.spot-content {
  flex: 1;
  padding-bottom: 24rpx;
}

.spot-name {
  font-size: 28rpx;
  font-weight: 600;
  color: #333;
  display: block;
}

.spot-time {
  font-size: 22rpx;
  color: #666;
  margin-top: 4rpx;
  display: block;
}

.action-section {
  display: flex;
  gap: 20rpx;
  padding: 0 45rpx 32rpx;
}

.action-btn {
  flex: 1;
  height: 88rpx;
  border-radius: 16rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.action-btn.primary {
  background: #007AFF;
}

.action-btn.secondary {
  background: #FFFFFF;
  border: 2rpx solid #E7EDF1;
}

.action-text {
  font-size: 30rpx;
  font-weight: 600;
}

.action-btn.primary .action-text {
  color: #FFFFFF;
}

.action-btn.secondary .action-text {
  color: #007AFF;
}

.content-bottom-space { height: calc(100rpx + env(safe-area-inset-bottom)); }
</style>


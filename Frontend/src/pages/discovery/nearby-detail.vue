<template>
  <view class="page">
    <view class="header-main">
      <view class="nav-content">
        <view class="back-btn" @click="goBack">
          <image class="back-icon" src="/static/icons/chevron-down.svg" mode="aspectFit" style="transform: rotate(90deg);" />
        </view>
        <text class="nav-title">地点详情</text>
        <view class="nav-right"></view>
      </view>
    </view>

    <scroll-view show-scrollbar="false" scroll-y class="content-scroll">
      <!-- 封面图 -->
      <view class="cover-area">
        <view class="cover-gradient"></view>
        <view class="cover-content">
          <text class="spot-name">{{ spotData.name }}</text>
          <view class="spot-meta">
            <text class="rating">⭐ {{ spotData.rating }}</text>
            <text class="distance">{{ spotData.distance }}</text>
          </view>
        </view>
      </view>

      <!-- 基本信息 -->
      <view class="info-card">
        <text class="info-title">基本信息</text>
        <view class="info-row">
          <text class="info-label">地址</text>
          <text class="info-value">{{ spotData.address }}</text>
        </view>
        <view class="info-row">
          <text class="info-label">类型</text>
          <text class="info-value">{{ categoryText }}</text>
        </view>
      </view>

      <!-- 导航按钮 -->
      <view class="action-card">
        <view class="nav-action" @click="startNavigation">
          <image class="action-icon" src="/static/icons/nav.svg" mode="aspectFit" />
          <text class="action-text">开始导航</text>
        </view>
      </view>

      <view class="content-bottom-space"></view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { normalizeNavigationDestination } from '../../utils/navigation-destination'

interface NearbySpot {
  id: string
  name: string
  rating: string
  distance: string
  address: string
  category: string
  image: string
}

const spotData = ref<NearbySpot>({
  id: '',
  name: '',
  rating: '',
  distance: '',
  address: '',
  category: '',
  image: ''
})

const categoryMap: Record<string, string> = {
  hotel: '酒店',
  shop: '购物',
  parking: '停车场',
  bank: '银行',
  hospital: '医院'
}

const categoryText = computed(() => categoryMap[spotData.value.category] || '其他')

function goBack() {
  uni.navigateBack()
}

function startNavigation() {
  const destination = normalizeNavigationDestination(spotData.value)
  if (!destination) {
    uni.showToast({ title: '地点数据不完整', icon: 'none' })
    return
  }

  uni.setStorageSync('navDestination', destination)
  uni.switchTab({ url: '/pages/navigation/outdoor' })
}

onLoad((options) => {
  if (options.data) {
    try {
      const parsed = JSON.parse(decodeURIComponent(options.data))
      spotData.value = parsed
    } catch (e) {
      console.error('解析地点数据失败', e)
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
  position: absolute;
  left: 0;
  top: 0;
  z-index: 30;
  width: 750rpx;
  height: calc(46px + var(--status-bar-height));
  box-sizing: border-box;
  background: #fff;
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
  height: 400rpx;
  background: linear-gradient(135deg, #D0E4F5 0%, #B8DAF5 50%, #9ED0F5 100%);
  position: relative;
  display: flex;
  align-items: flex-end;
  padding: 32rpx;
  box-sizing: border-box;
}

.cover-gradient {
  position: absolute;
  inset: 0;
  background: linear-gradient(to top, rgba(0,0,0,0.4) 0%, transparent 50%);
}

.cover-content {
  position: relative;
  z-index: 1;
  width: 100%;
}

.spot-name {
  font-size: 48rpx;
  font-weight: 700;
  color: #fff;
  display: block;
}

.spot-meta {
  display: flex;
  gap: 24rpx;
  margin-top: 12rpx;
}

.rating, .distance {
  font-size: 28rpx;
  color: #fff;
}

.info-card, .action-card {
  margin: 24rpx 32rpx;
  background: #fff;
  border-radius: 16rpx;
  padding: 24rpx;
  box-shadow: 0 4rpx 16rpx rgba(0, 122, 255, 0.08);
}

.info-title {
  font-size: 32rpx;
  font-weight: 600;
  color: #333;
  display: block;
  margin-bottom: 20rpx;
}

.info-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16rpx 0;
  border-bottom: 1rpx solid #f0f0f0;
}

.info-row:last-child {
  border-bottom: none;
}

.info-label {
  font-size: 28rpx;
  color: #666;
}

.info-value {
  font-size: 28rpx;
  color: #333;
  max-width: 380rpx;
  text-align: right;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.nav-action {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16rpx;
  background: #007aff;
  border-radius: 12rpx;
  padding: 24rpx;
}

.action-icon {
  width: 40rpx;
  height: 40rpx;
}

.action-text {
  font-size: 32rpx;
  font-weight: 600;
  color: #fff;
}

.content-bottom-space { height: calc(100rpx + env(safe-area-inset-bottom)); }
</style>

<template>
  <view class="page">
    <view class="page-glow page-glow-left"></view>
    <view class="page-glow page-glow-right"></view>
    <view class="page-grid"></view>

    <scroll-view show-scrollbar="false" scroll-y class="content-scroll">
      <view class="scroll-inner">
        <view class="page-header">
          <view class="header-main">
            <view class="back-btn" @click="goBack">
              <image class="back-icon" src="/static/icons/chevron-down.svg" mode="aspectFit" style="transform: rotate(90deg);" />
            </view>
            <view class="header-copy">
              <text class="header-eyebrow">PLACE DETAIL</text>
              <text class="nav-title">地点详情</text>
            </view>
          </view>
        </view>

        <view class="hero-shell">
          <view class="hero-card">
            <view class="hero-glow"></view>
            <view class="hero-cover">
              <image v-if="spotData.image" class="hero-image" :src="spotData.image" mode="aspectFill" />
              <view v-else class="hero-fallback"></view>
              <view class="hero-cover-overlay"></view>
            </view>
            <view class="hero-copy">
              <text class="hero-eyebrow">{{ categoryText.toUpperCase() }}</text>
              <text class="spot-name">{{ spotData.name }}</text>
              <view class="spot-meta">
                <view class="meta-chip rating-chip">
                  <text class="meta-chip-text">★ {{ spotData.rating || '--' }}</text>
                </view>
                <view class="meta-chip">
                  <text class="meta-chip-text">{{ spotData.distance || '--' }}</text>
                </view>
                <view class="meta-chip soft">
                  <text class="meta-chip-text soft">{{ categoryText }}</text>
                </view>
              </view>
            </view>
          </view>
        </view>

        <view class="info-card">
          <view class="card-head">
            <text class="card-eyebrow">PROFILE</text>
            <text class="info-title">基本信息</text>
          </view>
          <view class="info-grid">
            <view class="info-item">
              <text class="info-label">地址</text>
              <text class="info-value address">{{ spotData.address || '暂无地址' }}</text>
            </view>
            <view class="info-item">
              <text class="info-label">类型</text>
              <text class="info-value">{{ categoryText }}</text>
            </view>
          </view>
        </view>

        <view class="content-bottom-space"></view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'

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
  image: '',
})

const categoryMap: Record<string, string> = {
  hotel: '酒店',
  shop: '购物',
  parking: '停车场',
  bank: '银行',
  hospital: '医院',
}

const categoryText = computed(() => categoryMap[spotData.value.category] || '其他')

function goBack() {
  uni.navigateBack()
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
  background:
    radial-gradient(circle at top left, rgba(150, 211, 255, 0.28), transparent 32%),
    radial-gradient(circle at top right, rgba(186, 225, 255, 0.32), transparent 28%),
    linear-gradient(180deg, var(--app-page-grad-top) 0%, var(--app-page-bg) 38%, var(--app-page-grad-bottom) 100%);
}

.page-glow {
  position: absolute;
  z-index: 0;
  width: 320rpx;
  height: 320rpx;
  border-radius: 50%;
  filter: blur(8rpx);
  opacity: 0.42;
}

.page-glow-left {
  top: 88rpx;
  left: -120rpx;
  background: radial-gradient(circle, rgba(125, 199, 255, 0.28) 0%, rgba(125, 199, 255, 0) 72%);
}

.page-glow-right {
  top: 34rpx;
  right: -90rpx;
  background: radial-gradient(circle, rgba(191, 231, 255, 0.7) 0%, rgba(191, 231, 255, 0) 74%);
}

.page-grid {
  position: absolute;
  inset: 0;
  z-index: 0;
  opacity: 0.14;
  background-image:
    linear-gradient(rgba(255, 255, 255, 0.45) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.38) 1px, transparent 1px);
  background-size: 40rpx 40rpx;
  mask-image: linear-gradient(180deg, rgba(0, 0, 0, 0.35), transparent 78%);
}

.content-scroll {
  position: relative;
  z-index: 1;
  height: 100%;
}

.scroll-inner {
  min-height: 100vh;
  box-sizing: border-box;
}

.page-header {
  margin: calc(var(--status-bar-height) + 30rpx) 30rpx 0;
}

.header-main {
  display: flex;
  align-items: center;
  gap: 18rpx;
}

.back-btn {
  width: 64rpx;
  height: 64rpx;
  border-radius: 18rpx;
  background: var(--app-surface-overlay);
  box-shadow: 0 8rpx 16rpx var(--app-shadow-color);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.back-icon {
  width: 34rpx;
  height: 34rpx;
}

.header-copy {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.header-eyebrow,
.hero-eyebrow,
.card-eyebrow {
  display: block;
  font-size: 20rpx;
  letter-spacing: 5rpx;
  color: var(--app-text-soft);
}

.nav-title {
  font-size: 48rpx;
  font-weight: 700;
  color: var(--app-text);
}

.hero-shell {
  margin: 24rpx 30rpx 0;
}

.hero-card {
  position: relative;
  overflow: hidden;
  padding: 18rpx 18rpx 28rpx;
  border-radius: 34rpx;
  background: linear-gradient(180deg, var(--app-surface-elevated), var(--app-surface-soft));
  box-shadow:
    0 16rpx 32rpx var(--app-shadow-color),
    inset 0 1rpx 0 rgba(255, 255, 255, 0.14);
}

.hero-glow {
  position: absolute;
  right: -42rpx;
  top: -34rpx;
  width: 180rpx;
  height: 180rpx;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(182, 226, 255, 0.4) 0%, rgba(182, 226, 255, 0) 70%);
}

.hero-cover {
  position: relative;
  width: 100%;
  height: 280rpx;
  border-radius: 26rpx;
  overflow: hidden;
  background: linear-gradient(135deg, #d0e4f5 0%, #b8daf5 50%, #9ed0f5 100%);
}

.hero-image,
.hero-fallback {
  width: 100%;
  height: 100%;
}

.hero-fallback {
  background:
    linear-gradient(160deg, rgba(255, 255, 255, 0.16), rgba(255, 255, 255, 0)),
    linear-gradient(135deg, #d0e4f5 0%, #b8daf5 50%, #9ed0f5 100%);
}

.hero-cover-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(18, 43, 67, 0) 0%, rgba(18, 43, 67, 0.24) 100%);
}

.hero-copy {
  position: relative;
  z-index: 1;
  margin-top: 22rpx;
}

.spot-name {
  font-size: 44rpx;
  font-weight: 700;
  color: var(--app-text);
  display: block;
  line-height: 1.25;
}

.spot-meta {
  display: flex;
  gap: 12rpx;
  margin-top: 16rpx;
  flex-wrap: wrap;
}

.meta-chip {
  min-height: 48rpx;
  padding: 0 16rpx;
  border-radius: 999rpx;
  background: var(--app-surface-elevated);
  border: 1rpx solid var(--app-border);
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.meta-chip.rating-chip {
  background: var(--app-warning-soft);
  border-color: rgba(248, 215, 149, 0.72);
}

.meta-chip.soft {
  background: var(--app-primary-soft);
}

.meta-chip-text {
  font-size: 22rpx;
  font-weight: 700;
  color: var(--app-text-muted);
}

.meta-chip-text.soft {
  color: var(--app-primary);
}

.info-card {
  margin: 24rpx 30rpx 0;
  padding: 28rpx;
  border-radius: 30rpx;
  background: linear-gradient(180deg, var(--app-surface-elevated), var(--app-surface-soft));
  box-shadow:
    0 14rpx 28rpx var(--app-shadow-color),
    inset 0 1rpx 0 rgba(255, 255, 255, 0.14);
}

.card-head {
  display: flex;
  flex-direction: column;
  gap: 10rpx;
}

.info-title {
  font-size: 34rpx;
  font-weight: 700;
  color: var(--app-text);
  display: block;
}

.info-grid {
  margin-top: 22rpx;
  display: flex;
  flex-direction: column;
  gap: 14rpx;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 10rpx;
  padding: 20rpx 22rpx;
  border-radius: 20rpx;
  background: rgba(244, 248, 253, 0.98);
  border: 1rpx solid rgba(209, 225, 239, 0.72);
}

.info-label {
  font-size: 22rpx;
  color: #73869c;
}

.info-value {
  font-size: 28rpx;
  color: var(--app-text);
  font-weight: 700;
  word-break: break-all;
}

.info-value.address {
  line-height: 1.6;
}

.content-bottom-space {
  height: calc(120rpx + env(safe-area-inset-bottom));
}
</style>

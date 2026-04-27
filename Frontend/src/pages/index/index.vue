<template>
  <view class="page">
    <view class="top-area">
      <view class="city-selector">
        <text class="city-name">北京</text>
        <view class="city-arrow"></view>
      </view>
      <view class="avatar" @click="uni.navigateTo({ url: '/pages/profile/index' })"></view>
    </view>

    <view class="welcome">
      <text class="hello">用户，你好</text>
      <text class="title">接下来要做些什么？</text>
    </view>

    <view class="quick-actions">
      <view class="action-chip" v-for="item in actions" :key="item.text">
        <image class="chip-icon" :src="item.icon" mode="aspectFit" />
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
        <text class="more-text">查看更多</text>
        <text class="more-arrow">›</text>
      </view>
    </view>

    <view class="ai-card">
      <text class="ai-placeholder">问问万能的AI</text>
      <view class="ai-actions">
        <view class="circle-btn"><image class="circle-svg" src="/static/icons/mic.svg" mode="aspectFit" /></view>
        <view class="circle-btn"><image class="circle-svg" src="/static/icons/send.svg" mode="aspectFit" /></view>
      </view>
    </view>

    <view class="tabbar">
      <view class="tabbar-bg"></view>
      <view class="tab-item active">
        <image class="tab-icon" src="/static/icons/home-active.svg" mode="aspectFit" />
        <text class="tab-text active">首页</text>
      </view>
      <view class="tab-item">
        <image class="tab-icon" src="/static/icons/nav.svg" mode="aspectFit" />
        <text class="tab-text">导航</text>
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
import { ref, onMounted } from 'vue'
import { getHotSpots } from '../../utils/spot-api'

interface HotItem {
  rank: number
  name: string
  desc: string
}

const actions = [
  { icon: '/static/icons/chip-nearby.svg', text: '附近' },
  { icon: '/static/icons/chip-diary.svg', text: '日记' },
  { icon: '/static/icons/chip-food.svg', text: '美食' },
]

const hotList = ref<HotItem[]>([])

// 加载热门景点
async function loadHotSpots() {
  try {
    const spots = await getHotSpots(10)
    hotList.value = spots.slice(0, 3).map((name, i) => ({
      rank: i + 1,
      name,
      desc: '5.0分 | 北京·北京市海淀区' // TODO: 后续接入真实评分数据
    }))
  } catch (error) {
    console.error('加载热门景点失败:', error)
    // 使用兜底数据
    hotList.value = [
      { rank: 1, name: '颐和园', desc: '5.0分 | 北京·北京市海淀区' },
      { rank: 2, name: '故宫', desc: '4.9分 | 北京·北京市东城区' },
      { rank: 3, name: '长城', desc: '4.8分 | 北京·北京市延庆区' },
    ]
  }
}

onMounted(() => {
  loadHotSpots()
})
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #e7edf1;
  padding: calc(var(--status-bar-height) + 28rpx) 45rpx calc(170rpx + env(safe-area-inset-bottom));
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
}

.top-area {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.city-selector {
  display: flex;
  align-items: center;
  gap: 8rpx;
  padding: 12rpx 20rpx;
  background: #f5f5f5;
  border-radius: 999rpx;
}

.city-name {
  font-size: 28rpx;
  font-weight: 500;
  color: #333;
  line-height: 1;
}

.city-arrow {
  width: 0;
  height: 0;
  border-left: 8rpx solid transparent;
  border-right: 8rpx solid transparent;
  border-top: 10rpx solid #666;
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

.hello,
.title {
  display: block;
  color: #000;
}

.hello {
  font-size: 28rpx;
  line-height: 40rpx;
  font-weight: 400;
  color: #666;
}

.title {
  margin-top: 4rpx;
  font-size: 52rpx;
  line-height: 73rpx;
  font-weight: 700;
}

.quick-actions {
  margin-top: 69rpx;
  display: flex;
  gap: 20rpx;
}

.action-chip {
  flex: 1;
  height: 88rpx;
  border-radius: 20rpx;
  background: #ffffff;
  box-shadow: 0 2rpx 12rpx rgba(0, 0, 0, 0.06);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10rpx;
  box-sizing: border-box;
}

.chip-icon {
  width: 32rpx;
  height: 32rpx;
  opacity: 0.7;
}

.chip-text {
  font-size: 26rpx;
  font-weight: 500;
  color: #333;
  line-height: 1;
}

.hot-card {
  margin-top: 70rpx;
  width: 100%;
  border-radius: 37rpx;
  background: #ffffff;
  box-shadow: 0 4rpx 24rpx rgba(0, 0, 0, 0.08);
  padding: 22rpx 37rpx 30rpx;
  box-sizing: border-box;
}

.hot-title {
  display: block;
  text-align: center;
  font-size: 34rpx;
  line-height: 62rpx;
  color: #111;
  font-weight: 700;
}

.hot-item {
  margin-top: 24rpx;
  display: flex;
  align-items: center;
}

.rank {
  width: 56rpx;
  height: 56rpx;
  border-radius: 12rpx;
  background: #007aff;
  font-size: 28rpx;
  font-weight: 600;
  color: #ffffff;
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
  width: 100rpx;
  height: 68rpx;
  border-radius: 14rpx;
  background: linear-gradient(145deg, #c8e6ff 0%, #a8d4f5 50%, #7ec8e3 100%);
}

.more-row {
  margin-top: 20rpx;
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: center;
  gap: 6rpx;
  color: #007aff;
  line-height: 1;
}

.more-arrow {
  font-size: 32rpx;
  font-weight: 600;
}

.more-text {
  font-size: 26rpx;
  font-weight: 500;
  line-height: 1;
}

.ai-card {
  margin-top: auto;
  width: 100%;
  height: 140rpx;
  border-radius: 16rpx;
  background: #ffffff;
  box-shadow: 0 4rpx 20rpx rgba(0, 122, 255, 0.08);
  padding: 28rpx 32rpx;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  border: 1rpx solid rgba(0, 122, 255, 0.1);
}

.ai-placeholder {
  font-size: 28rpx;
  font-weight: 500;
  color: #333;
  line-height: 1;
}

.ai-actions {
  margin-top: auto;
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 16rpx;
}

.left-actions,
.right-actions {
  display: flex;
  align-items: center;
  gap: 24rpx;
}

.action-svg {
  width: 44rpx;
  height: 44rpx;
}

.circle-btn {
  width: 56rpx;
  height: 56rpx;
  border-radius: 50%;
  border: 2rpx solid #e0e0e0;
  background: #f8f8f8;
  display: flex;
  align-items: center;
  justify-content: center;
}

.circle-svg {
  width: 30rpx;
  height: 30rpx;
}

.tabbar {
  position: fixed;
  left: 45rpx;
  right: 45rpx;
  bottom: calc(40rpx + env(safe-area-inset-bottom));
  height: 100rpx;
  z-index: 8;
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

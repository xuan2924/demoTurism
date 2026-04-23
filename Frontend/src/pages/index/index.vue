<template>
  <view class="page">
    <view class="top-area">
      <view class="menu-btn"><view></view><view></view><view></view></view>
      <view class="search-bar"><view class="search-icon"></view></view>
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
        <image class="more-arrow" src="/static/icons/chevron-down.svg" mode="aspectFit" />
        <text class="more-text">更多</text>
      </view>
    </view>

    <view class="ai-card">
      <text class="ai-placeholder">问问万能的AI</text>
      <view class="ai-actions">
        <view class="left-actions">
          <image class="action-svg" src="/static/icons/plus.svg" mode="aspectFit" />
          <image class="action-svg" src="/static/icons/sliders.svg" mode="aspectFit" />
        </view>
        <view class="right-actions">
          <view class="circle-btn"><image class="circle-svg" src="/static/icons/mic.svg" mode="aspectFit" /></view>
          <view class="circle-btn"><image class="circle-svg" src="/static/icons/send.svg" mode="aspectFit" /></view>
        </view>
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
  align-items: center;
  justify-content: center;
  gap: 8rpx;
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
  gap: 20rpx;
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
  width: 30rpx;
  height: 30rpx;
}

.chip-text {
  font-size: 25rpx;
  color: #212121;
  line-height: 1;
}

.hot-card {
  margin-top: 70rpx;
  width: 100%;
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
  width: 56rpx;
  height: 56rpx;
  border-radius: 12rpx;
  background: #f3c8a8;
  font-size: 28rpx;
  font-weight: 600;
  color: #b54a14;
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
  border-radius: 17rpx;
  background: linear-gradient(180deg, #8ab6db 0%, #6a8ea6 100%);
}

.more-row {
  margin-top: 16rpx;
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: center;
  gap: 8rpx;
  color: #727272;
  line-height: 1;
}

.more-arrow {
  width: 22rpx;
  height: 16rpx;
}

.more-text {
  font-size: 24rpx;
  line-height: 1;
}

.ai-card {
  margin-top: auto;
  width: 100%;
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
  border: 2rpx solid #c0c0c0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #fff;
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
  color: #0088ff;
}

</style>

<template>
  <view class="page">
    <view class="header-main">
      <view class="nav-content">
        <image class="message-icon" src="/static/icons/chat-bubble.svg" mode="aspectFit" />

        <view class="switch-row">
          <view class="switch-tab active">
            <text class="switch-text active">附近</text>
            <view class="switch-line"></view>
          </view>
          <text class="switch-text muted" @click="switchTab('diary')">日记</text>
          <text class="switch-text muted" @click="switchTab('food')">美食</text>
        </view>

        <view class="avatar" @click="goProfile"></view>
      </view>
    </view>

    <scroll-view show-scrollbar="false" scroll-y class="content-scroll">
      <!-- 分类横向滚动 -->
      <scroll-view scroll-x class="category-scroll" enhanced show-scrollbar="false">
        <view class="category-row">
          <view
            class="category-item"
            :class="{ active: currentCategory === 'all' }"
            @click="switchCategory('all')"
          >
            <view class="category-icon-wrap">
              <image class="category-icon" src="/static/icons/location.svg" mode="aspectFit" />
            </view>
            <text class="category-name">全部</text>
          </view>
          <view
            class="category-item"
            :class="{ active: currentCategory === 'hotel' }"
            @click="switchCategory('hotel')"
          >
            <view class="category-icon-wrap">
              <image class="category-icon" src="/static/icons/hotel.svg" mode="aspectFit" />
            </view>
            <text class="category-name">酒店</text>
          </view>
          <view
            class="category-item"
            :class="{ active: currentCategory === 'shop' }"
            @click="switchCategory('shop')"
          >
            <view class="category-icon-wrap">
              <image class="category-icon" src="/static/icons/shop.svg" mode="aspectFit" />
            </view>
            <text class="category-name">购物</text>
          </view>
          <view
            class="category-item"
            :class="{ active: currentCategory === 'parking' }"
            @click="switchCategory('parking')"
          >
            <view class="category-icon-wrap">
              <image class="category-icon" src="/static/icons/parking.svg" mode="aspectFit" />
            </view>
            <text class="category-name">停车场</text>
          </view>
          <view
            class="category-item"
            :class="{ active: currentCategory === 'bank' }"
            @click="switchCategory('bank')"
          >
            <view class="category-icon-wrap">
              <image class="category-icon" src="/static/icons/bank.svg" mode="aspectFit" />
            </view>
            <text class="category-name">银行</text>
          </view>
          <view
            class="category-item"
            :class="{ active: currentCategory === 'hospital' }"
            @click="switchCategory('hospital')"
          >
            <view class="category-icon-wrap">
              <image class="category-icon" src="/static/icons/hospital.svg" mode="aspectFit" />
            </view>
            <text class="category-name">医院</text>
          </view>
        </view>
      </scroll-view>

      <!-- 附近列表 -->
      <view class="nearby-list">
        <view class="nearby-card" v-for="item in filteredItems" :key="item.id" @click="goDetail(item)">
          <view class="nearby-cover">
            <image class="nearby-img" :src="item.image" mode="aspectFill" />
          </view>
          <view class="nearby-info">
            <text class="nearby-name">{{ item.name }}</text>
            <view class="nearby-meta">
              <text class="nearby-distance">{{ item.distance }}</text>
              <text class="nearby-rating">⭐ {{ item.rating }}</text>
            </view>
            <text class="nearby-address">{{ item.address }}</text>
          </view>
          <view class="nearby-action">
            <view class="nav-btn" @click.stop="goDetail(item)">
              <image class="nav-icon" src="/static/icons/nav.svg" mode="aspectFit" />
              <text class="nav-text">导航</text>
            </view>
          </view>
        </view>
      </view>

      <view class="content-bottom-space"></view>
    </scroll-view>

    <view class="tabbar">
      <view class="tabbar-bg"></view>
      <view class="tab-item" :class="{ active: tab.active }" v-for="tab in tabs" :key="tab.text">
        <image class="tab-icon" :src="tab.active ? tab.iconActive : tab.icon" mode="aspectFit" />
        <text class="tab-text" :class="{ active: tab.active }">{{ tab.text }}</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'

interface NearbyItem {
  id: string
  name: string
  rating: string
  distance: string
  address: string
  category: string
  image: string
}

interface TabItem {
  text: string
  icon: string
  iconActive: string
  active: boolean
}

const currentCategory = ref('all')

const tabs: TabItem[] = [
  { text: '首页', icon: '/static/icons/home.svg', iconActive: '/static/icons/home-active.svg', active: false },
  { text: '导航', icon: '/static/icons/nav.svg', iconActive: '/static/icons/nav-active.svg', active: false },
  { text: '我的行程', icon: '/static/icons/trip.svg', iconActive: '/static/icons/trip-active.svg', active: false },
  { text: '发现', icon: '/static/icons/location.svg', iconActive: '/static/icons/location-active.svg', active: true },
]

const items: NearbyItem[] = [
  { id: '1', name: '如家酒店', rating: '4.5', distance: '500m', address: '海淀区中关村大街1号', category: 'hotel', image: '' },
  { id: '2', name: '北京新光天地', rating: '4.6', distance: '800m', address: '朝阳区建国路89号', category: 'shop', image: '' },
  { id: '3', name: '路侧停车场', rating: '-', distance: '200m', address: '中关村大街辅路', category: 'parking', image: '' },
  { id: '4', name: '招商银行ATM', rating: '-', distance: '300m', address: '海淀区中关村大街5号', category: 'bank', image: '' },
  { id: '5', name: '北京大学医院', rating: '4.3', distance: '1.2km', address: '海淀区颐和园路5号', category: 'hospital', image: '' },
  { id: '6', name: '7天酒店', rating: '4.2', distance: '600m', address: '海淀区中关村南大街6号', category: 'hotel', image: '' },
]

const filteredItems = computed(() => {
  if (currentCategory.value === 'all') return items
  return items.filter(i => i.category === currentCategory.value)
})

function switchCategory(cat: string) {
  currentCategory.value = cat
}

function switchTab(tab: 'nearby' | 'diary' | 'food') {
  if (tab === 'diary') {
    uni.switchTab({ url: '/pages/diary/index' })
  } else if (tab === 'food') {
    uni.navigateTo({ url: '/pages/discovery/food' })
  }
}

function goDetail(item: NearbyItem) {
  uni.navigateTo({
    url: `/pages/discovery/nearby-detail?data=${encodeURIComponent(JSON.stringify(item))}`
  })
}

function goProfile() {
  uni.navigateTo({ url: '/pages/profile/index' })
}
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
  padding: 0 45rpx;
  box-sizing: border-box;
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: center;
  background: #fff;
}

.message-icon {
  position: absolute;
  left: 45rpx;
  top: 50%;
  transform: translateY(-50%);
  width: 50rpx;
  height: 50rpx;
}

.switch-row {
  display: flex;
  flex-direction: row;
  flex-wrap: nowrap;
  align-items: center;
  justify-content: center;
  gap: 52rpx;
  white-space: nowrap;
}

.switch-text {
  font-family: PingFang SC, sans-serif;
  font-size: 30rpx;
  line-height: 42rpx;
  white-space: nowrap;
}

.switch-text.muted {
  color: #878787;
  font-weight: 400;
}

.switch-text.active {
  color: #000;
  font-weight: 500;
}

.switch-tab {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.switch-line {
  margin-top: 2rpx;
  width: 36rpx;
  height: 3rpx;
  border-radius: 2rpx;
  background: #007aff;
}

.avatar {
  position: absolute;
  right: 45rpx;
  top: 50%;
  transform: translateY(-50%);
  width: 75rpx;
  height: 75rpx;
  border-radius: 50%;
  box-sizing: border-box;
  border: 2rpx solid #a7d6ff;
  background: radial-gradient(circle at 35% 30%, #9fe5ff 0%, #75cdee 68%, #5aaee2 100%);
  box-shadow: 0 7rpx 14rpx rgba(140, 215, 255, 0.3), inset 0 7rpx 18rpx rgba(97, 202, 255, 0.83);
}

.content-scroll {
  position: relative;
  z-index: 1;
  height: 100%;
  padding-top: calc(46px + var(--status-bar-height));
}

.category-scroll {
  background: #fff;
  padding: 16rpx 0;
}

.category-row {
  display: flex;
  gap: 32rpx;
  padding: 0 32rpx;
}

.category-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
  flex-shrink: 0;
}

.category-icon-wrap {
  width: 80rpx;
  height: 80rpx;
  border-radius: 20rpx;
  background: #f5f5f5;
  display: flex;
  align-items: center;
  justify-content: center;
}

.category-item.active .category-icon-wrap {
  background: #e5f3ff;
}

.category-icon {
  width: 44rpx;
  height: 44rpx;
}

.category-name {
  font-size: 24rpx;
  color: #666;
}

.category-item.active .category-name {
  color: #007aff;
}

.nearby-list {
  padding: 24rpx 24rpx;
  display: flex;
  flex-direction: row;
  flex-wrap: wrap;
  gap: 20rpx;
}

.nearby-card {
  width: calc(50% - 10rpx);
  border-radius: 16rpx;
  background: #fff;
  padding: 16rpx;
  box-shadow: 0 2rpx 12rpx rgba(0, 0, 0, 0.06);
  box-sizing: border-box;
}

.nearby-cover {
  width: 100%;
  height: 140rpx;
  border-radius: 12rpx;
  background: linear-gradient(135deg, #D0E4F5 0%, #B8DAF5 50%, #9ED0F5 100%);
  flex-shrink: 0;
}

.nearby-img {
  width: 100%;
  height: 100%;
  border-radius: 12rpx;
}

.nearby-info {
  width: 100%;
  min-width: 0;
  display: flex;
  flex-direction: column;
  justify-content: center;
  margin-top: 12rpx;
}

.nearby-name {
  font-size: 28rpx;
  font-weight: 600;
  color: #333;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.nearby-meta {
  margin-top: 8rpx;
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.nearby-distance {
  font-size: 22rpx;
  color: #007aff;
}

.nearby-rating {
  font-size: 22rpx;
  color: #ff9800;
}

.nearby-address {
  margin-top: 6rpx;
  font-size: 22rpx;
  color: #999;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.nearby-action {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: 12rpx;
}

.nav-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4rpx;
  padding: 10rpx 24rpx;
  background: #007aff;
  border-radius: 12rpx;
  min-width: 80rpx;
}

.nav-icon {
  width: 28rpx;
  height: 28rpx;
}

.nav-text {
  font-size: 22rpx;
  color: #fff;
}

.content-bottom-space { height: calc(180rpx + env(safe-area-inset-bottom)); }

.tabbar {
  position: fixed;
  left: 45rpx;
  right: 45rpx;
  bottom: calc(40rpx + env(safe-area-inset-bottom));
  height: 100rpx;
  display: flex;
  align-items: center;
  justify-content: space-around;
  z-index: 100;
}

.tabbar-bg {
  position: absolute;
  inset: 0;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  box-shadow: 0 8rpx 32rpx rgba(0, 122, 255, 0.12);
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
  background: #E5F3FF;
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
  font-weight: 500;
  color: #8A8A8A;
  white-space: nowrap;
}

.tab-text.active {
  color: #007AFF;
}
</style>

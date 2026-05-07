<template>
  <view class="page">
    <view class="header-main">
      <view class="nav-content">
        <image class="message-icon" src="/static/icons/chat-bubble.svg" mode="aspectFit" />

        <view class="switch-row">
          <text class="switch-text muted" @click="switchTab('nearby')">附近</text>
          <text class="switch-text muted" @click="switchTab('diary')">日记</text>
          <view class="switch-tab active">
            <text class="switch-text active">美食</text>
            <view class="switch-line"></view>
          </view>
        </view>

        <view class="avatar" @click="goProfile"></view>
      </view>
    </view>

    <scroll-view show-scrollbar="false" scroll-y class="content-scroll">
      <view class="category-tabs">
        <view
          class="category-item"
          :class="{ active: currentCategory === 'all' }"
          @click="switchCategory('all')"
        >
          <text class="category-text">全部</text>
        </view>
        <view
          class="category-item"
          :class="{ active: currentCategory === 'local' }"
          @click="switchCategory('local')"
        >
          <text class="category-text">本地菜</text>
        </view>
        <view
          class="category-item"
          :class="{ active: currentCategory === 'snack' }"
          @click="switchCategory('snack')"
        >
          <text class="category-text">小吃</text>
        </view>
        <view
          class="category-item"
          :class="{ active: currentCategory === 'dessert' }"
          @click="switchCategory('dessert')"
        >
          <text class="category-text">甜品</text>
        </view>
      </view>

      <view class="food-grid">
        <view class="food-card" v-for="item in filteredFoods" :key="item.id" @click="goFoodDetail(item)">
          <view class="food-cover">
            <image class="food-img" :src="item.image" mode="aspectFill" />
          </view>
          <view class="food-info">
            <text class="food-name">{{ item.name }}</text>
            <view class="food-meta-row">
              <text class="food-rating">⭐ {{ item.rating }}</text>
              <text class="food-price">{{ item.price }}元/人</text>
            </view>
            <view class="food-tag-row">
              <text class="food-distance">{{ item.distance }}</text>
              <text class="food-area">{{ item.tags.split('·')[0] }}</text>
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

interface FoodItem {
  id: string
  name: string
  rating: string
  price: string
  distance: string
  tags: string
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

const foods: FoodItem[] = [
  { id: '1', name: '北京烤鸭', rating: '4.8', price: '200', distance: '500m', tags: '朝阳区·烤鸭', category: 'local', image: '' },
  { id: '2', name: '炸酱面', rating: '4.5', price: '30', distance: '300m', tags: '东城区·面食', category: 'local', image: '' },
  { id: '3', name: '豆汁儿', rating: '4.2', price: '15', distance: '800m', tags: '西城区·小吃', category: 'snack', image: '' },
  { id: '4', name: '驴打滚', rating: '4.6', price: '20', distance: '600m', tags: '东城区·糕点', category: 'dessert', image: '' },
  { id: '5', name: '卤煮火烧', rating: '4.4', price: '35', distance: '1.2km', tags: '西城区·小吃', category: 'snack', image: '' },
  { id: '6', name: '艾窝窝', rating: '4.3', price: '18', distance: '900m', tags: '东城区·糕点', category: 'dessert', image: '' },
]

const filteredFoods = computed(() => {
  if (currentCategory.value === 'all') return foods
  return foods.filter(f => f.category === currentCategory.value)
})

function switchCategory(cat: string) {
  currentCategory.value = cat
}

function switchTab(tab: 'nearby' | 'diary' | 'food') {
  if (tab === 'nearby') {
    uni.navigateTo({ url: '/pages/discovery/nearby' })
  } else if (tab === 'diary') {
    uni.switchTab({ url: '/pages/diary/index' })
  }
}

function goFoodDetail(item: FoodItem) {
  uni.showToast({ title: item.name, icon: 'none' })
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
  position: fixed;
  left: 0;
  top: 0;
  z-index: 100;
  width: 750rpx;
  height: calc(46px + var(--status-bar-height));
  box-sizing: border-box;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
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
  font-size: 30rpx;
  line-height: 42rpx;
  white-space: nowrap;
}

.switch-text.muted {
  color: #8A8A8A;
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
  background: #007AFF;
}

.avatar {
  position: absolute;
  right: 45rpx;
  top: 50%;
  transform: translateY(-50%);
  width: 75rpx;
  height: 75rpx;
  border-radius: 50%;
  border: 2rpx solid #a7d6ff;
  background: radial-gradient(circle at 35% 30%, #d9f4ff 0%, #89d7ff 68%, #5ab7f5 100%);
  box-shadow: 0 7rpx 14rpx rgba(140, 215, 255, 0.3);
}

.content-scroll {
  position: relative;
  z-index: 1;
  height: 100%;
  padding-top: calc(46px + var(--status-bar-height));
}

.category-tabs {
  display: flex;
  gap: 20rpx;
  padding: 20rpx 32rpx;
  background: #fff;
  overflow-x: auto;
}

.category-item {
  flex-shrink: 0;
  padding: 10rpx 24rpx;
  border-radius: 999rpx;
  background: #F0F4F8;
  transition: all 0.2s ease;
}

.category-item.active {
  background: #007AFF;
}

.category-text {
  font-size: 26rpx;
  color: #666;
}

.category-item.active .category-text {
  color: #fff;
}

.food-grid {
  padding: 24rpx 32rpx;
  display: flex;
  flex-wrap: wrap;
  gap: 20rpx;
  box-sizing: border-box;
}

.food-card {
  width: calc(50% - 10rpx);
  background: #fff;
  border-radius: 16rpx;
  overflow: hidden;
  box-shadow: 0 4rpx 16rpx rgba(0, 122, 255, 0.08);
}

.food-cover {
  width: 100%;
  aspect-ratio: 1;
  background: #F0F4F8;
  position: relative;
}

.food-img {
  width: 100%;
  height: 100%;
}

.food-info {
  padding: 16rpx;
}

.food-name {
  font-size: 28rpx;
  font-weight: 600;
  color: #333;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  display: block;
}

.food-meta-row {
  display: flex;
  align-items: center;
  gap: 12rpx;
  margin-top: 8rpx;
}

.food-rating {
  font-size: 22rpx;
  color: #FF9500;
}

.food-price {
  font-size: 22rpx;
  color: #666;
}

.food-tag-row {
  display: flex;
  align-items: center;
  gap: 12rpx;
  margin-top: 6rpx;
}

.food-distance {
  font-size: 20rpx;
  color: #007AFF;
  font-weight: 500;
}

.food-area {
  font-size: 20rpx;
  color: #999;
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


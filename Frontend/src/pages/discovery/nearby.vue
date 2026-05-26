<template>
  <view class="page">
    <view class="page-glow page-glow-left"></view>
    <view class="page-glow page-glow-right"></view>
    <view class="page-grid"></view>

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
        <view class="avatar" @click="goProfile">
          <AppAvatarBadge text="旅" :size="75" :font-size="34" :core-inset="6" />
        </view>
      </view>
    </view>

    <scroll-view show-scrollbar="false" scroll-y class="content-scroll">
      <view class="scroll-inner">
          <view class="category-panel">
            <view class="category-panel-head">
              <text class="category-panel-title">附近分类</text>
            </view>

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
          </view>

          <view class="list-head">
            <view>
              <text class="list-eyebrow">NEARBY PICKS</text>
              <text class="list-title">{{ currentCategory === 'all' ? '附近推荐' : `${categoryLabel(currentCategory)}推荐` }}</text>
            </view>
            <text class="list-count">{{ filteredItems.length }} 项</text>
          </view>

          <view class="nearby-list">
            <view class="nearby-card" v-for="item in filteredItems" :key="item.id" @click="goDetail(item)">
              <view class="nearby-accent"></view>
              <view class="nearby-cover">
                <image v-if="item.image" class="nearby-img" :src="item.image" mode="aspectFill" />
                <view v-else class="nearby-fallback">
                  <text class="nearby-fallback-tag">{{ categoryLabel(item.category) }}</text>
                </view>
                <view class="nearby-cover-chip">
                  <text class="nearby-cover-chip-text">{{ item.distance }}</text>
                </view>
              </view>
              <view class="nearby-info">
                <text class="nearby-name">{{ item.name }}</text>
                <view class="nearby-meta">
                  <text class="nearby-rating">★ {{ item.rating }}</text>
                  <text class="nearby-dot">·</text>
                  <text class="nearby-category">{{ categoryLabel(item.category) }}</text>
                </view>
                <text class="nearby-address">{{ item.address }}</text>
              </view>
            </view>
          </view>

          <view class="content-bottom-space"></view>
        </view>
    </scroll-view>

    <AppBottomTabBar
      active-key="discovery"
      :items="tabs.map(tab => ({ key: tab.key, label: tab.text, icon: tab.icon, activeIcon: tab.iconActive }))"
      @select="handleTabSelect"
    />
  </view>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'

import AppAvatarBadge from '../../components/common/AppAvatarBadge.vue'
import AppBottomTabBar from '../../components/common/AppBottomTabBar.vue'
import { buildApiUrl } from '../../utils/api-base'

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
  key: string
  text: string
  icon: string
  iconActive: string
  active: boolean
  url: string
  tabBar: boolean
}

const currentCategory = ref('all')

function getNearbyImageUrl(fileName: string): string {
  return buildApiUrl(`/img/nearby/${fileName}`)
}

const tabs: TabItem[] = [
  { key: 'home', text: '首页', icon: '/static/icons/home.svg', iconActive: '/static/icons/home-active.svg', active: false, url: '/pages/index/index', tabBar: true },
  { key: 'nav', text: '导航', icon: '/static/icons/nav.svg', iconActive: '/static/icons/nav-active.svg', active: false, url: '/pages/navigation/outdoor', tabBar: true },
  { key: 'trip', text: '行程', icon: '/static/icons/trip.svg', iconActive: '/static/icons/trip-active.svg', active: false, url: '/pages/trip/index', tabBar: true },
  { key: 'discovery', text: '发现', icon: '/static/icons/location.svg', iconActive: '/static/icons/location-active.svg', active: true, url: '/pages/diary/index', tabBar: true },
]

const items: NearbyItem[] = [
  { id: '1', name: '如家酒店', rating: '4.5', distance: '500m', address: '北京市海淀区中关村东路106号', category: 'hotel', image: getNearbyImageUrl('nearby-homeinn-zhongguancun-1.jpg') },
  { id: '2', name: '北京新光天地', rating: '4.6', distance: '800m', address: '朝阳区建国路89号', category: 'shop', image: getNearbyImageUrl('nearby-beijing-xinguangtiandi-jianguo-89.jpg') },
  { id: '3', name: '路侧停车场', rating: '4.1', distance: '200m', address: '中关村大街辅路', category: 'parking', image: getNearbyImageUrl('nearby-zhongguancun-roadside-parking.jpg') },
  { id: '4', name: '招商银行ATM', rating: '4.4', distance: '300m', address: '海淀区中关村大街5号', category: 'bank', image: getNearbyImageUrl('nearby-cmb-atm-zhongguancun-5.jpg') },
  { id: '5', name: '北京大学医院', rating: '4.3', distance: '1.2km', address: '海淀区颐和园路5号', category: 'hospital', image: getNearbyImageUrl('nearby-pku-hospital-yiheyuan-5.jpg') },
  { id: '6', name: '7天酒店', rating: '4.2', distance: '600m', address: '北京市海淀区高粱桥斜街19号2号', category: 'hotel', image: getNearbyImageUrl('nearby-7days-zhongguancun-6.jpg') },
]

const filteredItems = computed(() => {
  if (currentCategory.value === 'all') return items
  return items.filter(i => i.category === currentCategory.value)
})

function categoryLabel(category: string) {
  switch (category) {
    case 'hotel':
      return '酒店'
    case 'shop':
      return '购物'
    case 'parking':
      return '停车场'
    case 'bank':
      return '银行'
    case 'hospital':
      return '医院'
    default:
      return '全部'
  }
}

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

function goTab(tab: TabItem) {
  if (tab.active) {
    return
  }
  if (tab.tabBar) {
    uni.switchTab({ url: tab.url })
    return
  }
  uni.navigateTo({ url: tab.url })
}

function handleTabSelect(key: string) {
  const target = tabs.find((tab) => tab.key === key)
  if (!target) {
    return
  }
  goTab(target)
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

.header-main {
  position: fixed;
  left: 0;
  top: 0;
  z-index: 100;
  width: 750rpx;
  height: calc(46px + var(--status-bar-height));
  box-sizing: border-box;
  background: var(--app-surface-overlay);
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
  background: var(--app-surface-strong);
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

.content-scroll {
  position: relative;
  z-index: 1;
  height: 100%;
  padding-top: calc(46px + var(--status-bar-height));
  box-sizing: border-box;
}

.scroll-inner {
  min-height: 100vh;
  box-sizing: border-box;
}

.switch-text {
  font-size: 30rpx;
  line-height: 42rpx;
  white-space: nowrap;
}

.switch-text.muted {
  color: var(--app-text-muted);
  font-weight: 400;
}

.switch-text.active {
  color: var(--app-text);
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
  background: var(--app-primary);
}

.avatar {
  position: absolute;
  right: 45rpx;
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  align-items: center;
  justify-content: center;
}

.category-panel {
  margin: 22rpx 30rpx 0;
  padding: 6rpx 0 0;
}

.category-panel-head {
  padding: 0 0 10rpx;
}

.category-panel-title {
  display: block;
  font-size: 30rpx;
  font-weight: 700;
  color: var(--app-text);
}

.category-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8rpx;
  padding: 10rpx 0 4rpx;
}

.category-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
  width: 96rpx;
  flex: 0 0 96rpx;
}

.category-icon-wrap {
  width: 72rpx;
  height: 72rpx;
  border-radius: 20rpx;
  background: var(--app-surface-elevated);
  border: 1rpx solid var(--app-border);
  display: flex;
  align-items: center;
  justify-content: center;
}

.category-item.active .category-icon-wrap {
  background: linear-gradient(180deg, var(--app-primary-soft), var(--app-surface-elevated));
  border-color: rgba(191, 220, 255, 0.98);
  box-shadow: 0 10rpx 18rpx var(--app-shadow-color);
}

.category-icon {
  width: 36rpx;
  height: 36rpx;
}

.category-name {
  font-size: 22rpx;
  color: var(--app-text-muted);
}

.category-item.active .category-name {
  color: var(--app-primary);
  font-weight: 700;
}

.list-head {
  margin: 28rpx 30rpx 0;
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 18rpx;
}

.list-eyebrow {
  display: block;
  font-size: 20rpx;
  letter-spacing: 5rpx;
  color: var(--app-text-soft);
}

.list-title {
  display: block;
  margin-top: 10rpx;
  font-size: 42rpx;
  font-weight: 700;
  color: var(--app-text);
}

.list-count {
  font-size: 24rpx;
  color: var(--app-text-muted);
}

.nearby-list {
  padding: 22rpx 24rpx 0;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 22rpx;
}

.nearby-card {
  position: relative;
  overflow: hidden;
  min-width: 0;
  min-height: 360rpx;
  border-radius: 28rpx;
  background: linear-gradient(180deg, var(--app-surface-elevated), var(--app-surface-soft));
  padding: 18rpx 18rpx 22rpx;
  box-shadow:
    0 14rpx 28rpx var(--app-shadow-color),
    inset 0 1rpx 0 rgba(255, 255, 255, 0.14);
  box-sizing: border-box;
}

.nearby-accent {
  position: absolute;
  left: 18rpx;
  right: 18rpx;
  top: 0;
  height: 8rpx;
  border-radius: 0 0 999rpx 999rpx;
  background: linear-gradient(90deg, #89c7ff, rgba(255, 255, 255, 0));
}

.nearby-cover {
  position: relative;
  width: 88%;
  aspect-ratio: 1 / 1;
  margin: 8rpx auto 0;
  border-radius: 20rpx;
  background: linear-gradient(135deg, #d0e4f5 0%, #b8daf5 50%, #9ed0f5 100%);
  flex-shrink: 0;
}

.nearby-img {
  width: 100%;
  height: 100%;
  border-radius: 20rpx;
  object-fit: cover;
  object-position: left top;
}

.nearby-fallback {
  width: 100%;
  height: 100%;
  border-radius: 20rpx;
  display: flex;
  align-items: flex-start;
  justify-content: flex-start;
  padding: 16rpx;
  box-sizing: border-box;
  background:
    linear-gradient(160deg, rgba(255, 255, 255, 0.16), rgba(255, 255, 255, 0)),
    linear-gradient(135deg, #d0e4f5 0%, #b8daf5 50%, #9ed0f5 100%);
}

.nearby-fallback-tag {
  min-height: 40rpx;
  padding: 0 12rpx;
  border-radius: 999rpx;
  background: rgba(255, 250, 240, 0.92);
  color: var(--app-warning);
  font-size: 18rpx;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.nearby-cover-chip {
  position: absolute;
  right: 12rpx;
  bottom: 12rpx;
  min-height: 40rpx;
  padding: 0 12rpx;
  border-radius: 999rpx;
  background: var(--app-surface-elevated);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 8rpx 14rpx var(--app-shadow-color);
}

.nearby-cover-chip-text {
  font-size: 18rpx;
  font-weight: 700;
  color: var(--app-primary);
}

.nearby-info {
  width: 100%;
  min-width: 0;
  display: flex;
  flex-direction: column;
  justify-content: center;
  margin-top: 18rpx;
}

.nearby-name {
  font-size: 28rpx;
  font-weight: 700;
  color: var(--app-text);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.nearby-meta {
  margin-top: 10rpx;
  display: flex;
  align-items: center;
  gap: 10rpx;
  flex-wrap: wrap;
}

.nearby-rating {
  font-size: 21rpx;
  color: #f0a33a;
  font-weight: 700;
}

.nearby-dot {
  font-size: 18rpx;
  color: #9aa8ba;
}

.nearby-category {
  font-size: 21rpx;
  color: var(--app-text-muted);
  font-weight: 600;
}

.nearby-address {
  margin-top: 12rpx;
  font-size: 22rpx;
  color: var(--app-text-soft);
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

.content-bottom-space { height: calc(180rpx + env(safe-area-inset-bottom)); }

</style>

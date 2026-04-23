<template>
  <view class="page">
    <!-- 顶部导航栏 -->
    <view class="nav-bar">
      <view class="nav-back" @click="goBack">
        <text class="back-icon">←</text>
      </view>
      <text class="nav-title">选择地点</text>
      <view class="nav-placeholder"></view>
    </view>

    <!-- 搜索框 -->
    <view class="search-container">
      <view class="search-box">
        <text class="search-icon">🔍</text>
        <input
          class="search-input"
          placeholder="搜索设施/景点"
          v-model="searchText"
        />
      </view>
    </view>

    <!-- 列表内容 -->
    <scroll-view scroll-y class="list-container">
      <view v-if="loading" class="loading">
        <text class="loading-text">加载中...</text>
      </view>
      
      <view v-else-if="filteredSpots.length === 0" class="empty">
        <text class="empty-text">暂无搜索结果</text>
      </view>
      
      <view v-else class="spot-list">
        <view
          class="spot-item"
          v-for="spot in filteredSpots"
          :key="spot.id"
          @click="selectSpot(spot)"
        >
          <text class="spot-name">{{ spot.name }}</text>
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { getInternalSpots, getMockOsmData, type SpotItem, type OverpassJson } from '../../utils/internal-spot-mock'

// 页面参数
const role = ref<'origin' | 'destination' | 'waypoint'>('origin')
const index = ref(0)

// 数据状态
const spots = ref<SpotItem[]>([])
const searchText = ref('')
const loading = ref(true)
const selectedSpotName = ref('')

// 过滤后的景点列表
const filteredSpots = computed(() => {
  if (!searchText.value.trim()) {
    return spots.value
  }
  return spots.value.filter(spot =>
    spot.name.toLowerCase().includes(searchText.value.toLowerCase())
  )
})

// 获取景点数据
async function loadSpots() {
  try {
    loading.value = true

    // 优先从缓存获取 OSM JSON，否则使用 mock 数据
    let osmData = uni.getStorageSync('currentOsmData') as OverpassJson | undefined
    if (!osmData || !osmData.elements) {
      console.warn('未找到 OSM 数据，使用 mock 数据')
      osmData = getMockOsmData()
      // 缓存 mock 数据供后续使用
      uni.setStorageSync('currentOsmData', osmData)
    }

    // 从 OSM JSON 中提取有 name 的 node/way
    spots.value = getInternalSpots(osmData)
  } catch (error) {
    console.error('加载景点数据失败:', error)
  } finally {
    loading.value = false
  }
}

// 选择景点
function selectSpot(spot: SpotItem) {
  // 发送事件给 outdoor.vue
  uni.$emit('spotSelected', {
    id: spot.id,
    name: spot.name,
    role: role.value,
    index: index.value
  })

  // 返回上一页
  uni.navigateBack()
}

// 返回上一页
function goBack() {
  uni.navigateBack()
}

// 页面卸载时注销事件监听
onBeforeUnmount(() => {
  uni.$off('spotSelected')
})

// 页面加载
onLoad((options) => {
  if (options.role) {
    role.value = options.role as 'origin' | 'destination' | 'waypoint'
  }
  if (options.index) {
    index.value = parseInt(options.index)
  }
  
  // 获取当前选中的景点名称
  selectedSpotName.value = uni.getStorageSync('selectedSpot') || ''
  
  // 加载景点数据
  loadSpots()
})
</script>

<style scoped>
.page {
  height: 100vh;
  background: #f5f5f5;
  display: flex;
  flex-direction: column;
}

.nav-bar {
  height: 88rpx;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 30rpx;
  border-bottom: 1rpx solid #eee;
}

.nav-back {
  width: 60rpx;
  height: 60rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.back-icon {
  font-size: 36rpx;
  color: #333;
  font-weight: bold;
}

.nav-title {
  font-size: 32rpx;
  font-weight: 600;
  color: #333;
}

.nav-placeholder {
  width: 60rpx;
}

.search-container {
  padding: 20rpx 30rpx;
  background: #fff;
  border-bottom: 1rpx solid #eee;
}

.search-box {
  height: 72rpx;
  background: #f8f8f8;
  border-radius: 36rpx;
  display: flex;
  align-items: center;
  padding: 0 30rpx;
}

.search-icon {
  font-size: 28rpx;
  color: #999;
  margin-right: 20rpx;
}

.search-input {
  flex: 1;
  font-size: 28rpx;
  color: #333;
  background: transparent;
  border: none;
}

.list-container {
  flex: 1;
  background: #fff;
}

.loading, .empty {
  height: 200rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.loading-text, .empty-text {
  font-size: 28rpx;
  color: #999;
}

.spot-list {
  padding: 0 30rpx;
}

.spot-item {
  height: 100rpx;
  display: flex;
  align-items: center;
  border-bottom: 1rpx solid #f0f0f0;
}

.spot-item:last-child {
  border-bottom: none;
}

.spot-name {
  font-size: 30rpx;
  color: #333;
  flex: 1;
}
</style>

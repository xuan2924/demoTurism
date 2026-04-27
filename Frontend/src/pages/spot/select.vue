<template>
  <view class="page">
    <view class="nav-bar">
      <text class="nav-title">选择景点</text>
      <view class="nav-close" @click="closePage">
        <text class="nav-close-icon">×</text>
      </view>
    </view>

    <view class="search-wrap">
      <view class="search-box">
        <text class="search-icon">⌕</text>
        <input
          class="search-input"
          v-model="keyword"
          placeholder="搜索景点"
          placeholder-class="search-placeholder"
          confirm-type="search"
        />
      </view>
    </view>

    <scroll-view scroll-y class="scroll-area" id="main-scroll" :scroll-into-view="scrollIntoViewId" scroll-with-animation>
      <view class="section" v-if="filteredHistory.length">
        <view class="section-head">
          <text class="section-title">历史选择</text>
          <view class="clear-btn" @click="clearHistory">
            <text class="clear-icon">🗑</text>
            <text class="clear-text">清除</text>
          </view>
        </view>
        <view class="spot-grid">
          <view
            class="spot-chip"
            v-for="item in filteredHistory"
            :key="'h-' + item"
            @click="pickSpot(item)"
          >
            <text class="spot-chip-text">{{ item }}</text>
          </view>
        </view>
      </view>

      <view class="section">
        <view class="section-head">
          <text class="section-title hot-title">🔥 热门景点</text>
        </view>
        <view class="spot-grid">
          <view
            class="spot-chip"
            v-for="item in filteredHot"
            :key="'p-' + item"
            @click="pickSpot(item)"
          >
            <text class="spot-chip-text">{{ item }}</text>
          </view>
        </view>
      </view>

      <view class="section">
        <view class="section-head">
          <text class="section-title">字母索引</text>
        </view>
        <view class="letter-grid">
          <view
            class="letter-chip"
            v-for="ch in letters"
            :key="ch"
            @click="pickLetter(ch)"
          >
            <text class="letter-text">{{ ch }}</text>
          </view>
        </view>
      </view>

      <!-- 全量景点列表（按字母分组） -->
      <view v-if="!keyword">
        <view v-for="section in groupedSpotSections" :key="section.initial" class="section" :id="`section-${section.initial}`">
          <view class="section-head">
            <text class="section-title">{{ section.initial }}</text>
          </view>
          <view class="spot-grid">
            <view
              class="spot-chip"
              v-for="spot in section.spots"
              :key="spot.name"
              @click="pickSpot(spot.name)"
            >
              <text class="spot-chip-text">{{ spot.name }}</text>
            </view>
          </view>
        </view>
      </view>

      <!-- 搜索结果 -->
      <view v-if="keyword && filteredAllSpots.length" class="section">
        <view class="section-head">
          <text class="section-title">搜索结果</text>
        </view>
        <view class="spot-grid">
          <view
            class="spot-chip"
            v-for="spot in filteredAllSpots"
            :key="spot.name"
            @click="pickSpot(spot.name)"
          >
            <text class="spot-chip-text">{{ spot.name }}</text>
          </view>
        </view>
      </view>

      <!-- 无搜索结果 -->
      <view v-if="keyword && !filteredAllSpots.length" class="section">
        <view class="empty-result">
          <text class="empty-text">未找到匹配的景点</text>
        </view>
      </view>

      <!-- 加载状态 -->
      <view v-if="loading" class="loading-section">
        <text class="loading-text">加载中...</text>
      </view>
    </scroll-view>

    <view class="side-index">
      <text class="side-tag">历史</text>
      <text class="side-tag">热门</text>
      <text
        class="side-letter"
        v-for="ch in letters"
        :key="'s-' + ch"
        @click="pickLetter(ch)"
      >{{ ch }}</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { getHotSpots, getAllSpots, getSpotHistory, clearSpotHistory, saveSpotToHistory, type SpotItem } from '../../utils/spot-api'

const keyword = ref('')
const loading = ref(true)
const scrollIntoViewId = ref('')

// 数据源
const history = ref<string[]>([])
const hotSpots = ref<string[]>([])
const allSpots = ref<SpotItem[]>([])

const letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('')

// 过滤后的数据
const filteredHistory = computed(() =>
  keyword.value ? history.value.filter(s => s.includes(keyword.value)) : history.value
)

const filteredHot = computed(() =>
  keyword.value ? hotSpots.value.filter(s => s.includes(keyword.value)) : hotSpots.value
)

// 按字母分组的景点
const spotsByInitial = computed(() => {
  const groups: Record<string, SpotItem[]> = {}
  
  allSpots.value.forEach(spot => {
    if (!groups[spot.initial]) {
      groups[spot.initial] = []
    }
    groups[spot.initial].push(spot)
  })
  
  return groups
})

const groupedSpotSections = computed(() =>
  Object.keys(spotsByInitial.value)
    .sort()
    .map(initial => ({
      initial,
      spots: spotsByInitial.value[initial],
    }))
)

// 搜索过滤后的全量景点
const filteredAllSpots = computed(() => {
  if (!keyword.value) return allSpots.value
  
  return allSpots.value.filter(spot => 
    spot.name.toLowerCase().includes(keyword.value.toLowerCase())
  )
})

// 加载数据
async function loadData() {
  try {
    loading.value = true
    
    // 并行加载所有数据
    const [historyData, hotData, allData] = await Promise.all([
      Promise.resolve(getSpotHistory()),
      getHotSpots(20),
      getAllSpots()
    ])
    
    history.value = historyData
    hotSpots.value = hotData
    allSpots.value = allData
    
  } catch (error) {
    console.error('加载数据失败:', error)
    uni.showToast({ 
      title: error instanceof Error ? error.message : '加载数据失败', 
      icon: 'none' 
    })
  } finally {
    loading.value = false
  }
}

function closePage() {
  uni.navigateBack()
}

function clearHistory() {
  clearSpotHistory()
  history.value = []
}

function pickSpot(name: string) {
  // 保存到历史记录
  saveSpotToHistory(name)
  
  // 保存选中的景点
  uni.setStorageSync('selectedSpot', name)
  uni.navigateBack()
}

function pickLetter(ch: string) {
  // 滚动到对应字母分组
  scrollIntoViewId.value = `section-${ch}`
  // 重置以便下次相同字母仍能触发滚动
  setTimeout(() => {
    scrollIntoViewId.value = ''
  }, 100)
}

// 页面加载时获取数据
onMounted(() => {
  loadData()
})
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #ffffff;
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
  position: relative;
}

.nav-bar {
  position: relative;
  height: 88rpx;
  padding-top: var(--status-bar-height);
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: content-box;
}

.nav-title {
  font-size: 34rpx;
  font-weight: 600;
  color: #111;
  line-height: 1;
}

.nav-close {
  position: absolute;
  right: 28rpx;
  top: calc(var(--status-bar-height) + 18rpx);
  width: 52rpx;
  height: 52rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.nav-close-icon {
  font-size: 44rpx;
  line-height: 1;
  color: #333;
}

.search-wrap {
  padding: 16rpx 32rpx 24rpx;
}

.search-box {
  height: 76rpx;
  border-radius: 999rpx;
  background: #f2f3f5;
  display: flex;
  align-items: center;
  padding: 0 28rpx;
  gap: 16rpx;
}

.search-icon {
  font-size: 32rpx;
  color: #9a9a9a;
  line-height: 1;
}

.search-input {
  flex: 1;
  font-size: 28rpx;
  color: #222;
  height: 100%;
}

.search-placeholder {
  color: #b4b4b4;
}

.scroll-area {
  flex: 1;
  min-height: 0;
  padding: 0 72rpx 48rpx 32rpx;
  box-sizing: border-box;
}

.section {
  margin-top: 28rpx;
}

.section-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20rpx;
}

.section-title {
  font-size: 30rpx;
  font-weight: 700;
  color: #111;
  line-height: 1;
}

.hot-title {
  color: #111;
}

.clear-btn {
  display: flex;
  align-items: center;
  gap: 8rpx;
}

.clear-icon,
.clear-text {
  font-size: 26rpx;
  color: #9a9a9a;
  line-height: 1;
}

.spot-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}

.spot-chip {
  width: calc((100% - 48rpx) / 4);
  height: 72rpx;
  border-radius: 14rpx;
  background: #f5f6f8;
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
  padding: 0 8rpx;
}

.spot-chip-text {
  font-size: 26rpx;
  color: #222;
  line-height: 1;
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.letter-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}

.letter-chip {
  width: calc((100% - 112rpx) / 8);
  height: 72rpx;
  border-radius: 14rpx;
  background: #f5f6f8;
  display: flex;
  align-items: center;
  justify-content: center;
}

.letter-text {
  font-size: 28rpx;
  font-weight: 600;
  color: #222;
  line-height: 1;
}

.side-index {
  position: fixed;
  right: 16rpx;
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2rpx;
  padding: 8rpx 6rpx;
}

.side-tag {
  font-size: 20rpx;
  color: #5ac8fa;
  line-height: 1.2;
  writing-mode: vertical-rl;
  letter-spacing: 2rpx;
  margin-bottom: 6rpx;
}

.side-letter {
  font-size: 22rpx;
  color: #5ac8fa;
  line-height: 1.2;
  font-weight: 500;
}

.empty-result {
  padding: 60rpx 0;
  text-align: center;
}

.empty-text {
  font-size: 28rpx;
  color: #999;
}

.loading-section {
  padding: 60rpx 0;
  text-align: center;
}

.loading-text {
  font-size: 28rpx;
  color: #999;
}
</style>

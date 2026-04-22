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

    <scroll-view scroll-y class="scroll-area">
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
import { ref, computed } from 'vue'

const keyword = ref('')

// TODO: 接入真实景点数据源（后端接口 / Database/id2name.csv）
const history = ref<string[]>([
  '故宫', '天安门广场', '颐和园', '八达岭长城',
  '天坛公园', '西湖', '外滩', '更多',
])

const hotSpots = ref<string[]>([
  '故宫', '长城', '天坛公园', '颐和园',
  '西湖', '外滩', '黄山风景区', '九寨沟',
  '张家界', '大雁塔', '西安城墙', '华山',
  '宏村', '鼓浪屿', '庐山', '壶口瀑布',
])

const letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('')

const filteredHistory = computed(() =>
  keyword.value ? history.value.filter(s => s.includes(keyword.value)) : history.value
)

const filteredHot = computed(() =>
  keyword.value ? hotSpots.value.filter(s => s.includes(keyword.value)) : hotSpots.value
)

function closePage() {
  uni.navigateBack()
}

function clearHistory() {
  history.value = []
}

function pickSpot(name: string) {
  uni.setStorageSync('selectedSpot', name)
  uni.navigateBack()
}

function pickLetter(ch: string) {
  // TODO: 滚动到对应字母分组
  console.log('letter', ch)
}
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
</style>

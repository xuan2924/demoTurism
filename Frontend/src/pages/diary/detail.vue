<template>
  <view class="page">
    <view class="header-main">
      <view class="nav-content">
        <view class="back-btn" @click="goBack">
          <image class="back-icon" src="/static/icons/chevron-down.svg" mode="aspectFit" style="transform: rotate(90deg);" />
        </view>
        <text class="nav-title">日记详情</text>
        <view class="nav-right"></view>
      </view>
    </view>

    <scroll-view scroll-y class="content-scroll">
      <!-- 封面图 -->
      <view class="cover-area">
        <view class="cover-gradient" style="background: linear-gradient(to bottom, rgba(255,248,240,0) 0%, rgba(255,248,240,1) 100%);"></view>
      </view>

      <!-- 作者信息 -->
      <view class="author-card">
        <view class="author-avatar"></view>
        <view class="author-info">
          <text class="author-name">{{ diaryData.author }}</text>
          <text class="publish-time">2024年1月15日</text>
        </view>
      </view>

      <!-- 标题 -->
      <view class="title-section">
        <text class="diary-title">{{ diaryData.title }}</text>
      </view>

      <!-- 分隔线 -->
      <view class="divider"></view>

      <!-- 内容 -->
      <view class="content-section">
        <text class="diary-content">这是一篇关于旅行的日记内容。用户可以在这里分享他们的旅行经历、感受和见闻。每一次旅行都是一段美好的回忆，值得被记录和分享。</text>
        <text class="diary-content">旅行不仅仅是看风景，更是一种生活态度。在旅途中，我们遇到不同的人，尝试不同的美食，体验不同的文化，这些都让我们的生活变得更加丰富多彩。</text>
        <text class="diary-content">回想起那次去北京的旅行，天安门的雄伟、故宫的深邃、长城的长远，每一个景点都给我留下了深刻的印象。旅行让我看到了更大的世界，也让我更加珍惜生活中的每一个美好瞬间。</text>
      </view>

      <!-- 互动栏 -->
      <view class="interaction-bar">
        <view class="interaction-item">
          <image class="interaction-icon" src="/static/icons/heart.svg" mode="aspectFit" />
          <text class="interaction-count">{{ diaryData.likes }}</text>
        </view>
      </view>

      <view class="content-bottom-space"></view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'

interface DiaryItem {
  id: string
  title: string
  author: string
  likes: string
}

const diaryData = ref<DiaryItem>({
  id: '',
  title: '',
  author: '',
  likes: '0'
})

function goBack() {
  uni.navigateBack()
}

onLoad((options) => {
  if (options.data) {
    try {
      const parsed = JSON.parse(decodeURIComponent(options.data))
      diaryData.value = parsed
    } catch (e) {
      console.error('解析日记数据失败', e)
    }
  }
})
</script>

<style scoped>
.page {
  position: relative;
  height: 100vh;
  overflow: hidden;
  background: #FFFFFF;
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
  color: #5D4E37;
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
  height: 320rpx;
  background: #E7EDF1;
  position: relative;
}

.cover-gradient {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 120rpx;
}

.author-card {
  display: flex;
  align-items: center;
  gap: 20rpx;
  padding: 24rpx 32rpx;
  background: #fff;
  margin: -60rpx 32rpx 0;
  border-radius: 16rpx;
  position: relative;
  z-index: 1;
  box-shadow: 0 4rpx 16rpx rgba(0, 122, 255, 0.08);
}

.author-avatar {
  width: 80rpx;
  height: 80rpx;
  border-radius: 50%;
  border: 3rpx solid #a7d6ff;
  background: radial-gradient(circle at 35% 30%, #d9f4ff 0%, #89d7ff 68%, #5ab7f5 100%);
}

.author-info {
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}

.author-name {
  font-size: 30rpx;
  font-weight: 600;
  color: #333;
}

.publish-time {
  font-size: 24rpx;
  color: #666;
}

.title-section {
  padding: 40rpx 32rpx 24rpx;
}

.diary-title {
  font-size: 36rpx;
  font-weight: 700;
  color: #333;
  line-height: 1.5;
  letter-spacing: 1rpx;
}

.divider {
  margin: 0 32rpx 32rpx;
  height: 2rpx;
  background: linear-gradient(to right, #E7EDF1, #D0E4F5, #E7EDF1);
}

.content-section {
  padding: 0 32rpx;
}

.diary-content {
  font-size: 30rpx;
  color: #333;
  line-height: 1.8;
  display: block;
  margin-bottom: 32rpx;
  text-align: justify;
}

.interaction-bar {
  display: flex;
  gap: 32rpx;
  padding: 48rpx 32rpx;
  margin-top: 24rpx;
  border-top: 1rpx solid #E7EDF1;
}

.interaction-item {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.interaction-icon {
  width: 48rpx;
  height: 48rpx;
}

.interaction-count {
  font-size: 30rpx;
  color: #007AFF;
  font-weight: 500;
}

.content-bottom-space { height: calc(100rpx + env(safe-area-inset-bottom)); }
</style>

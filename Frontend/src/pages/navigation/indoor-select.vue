<script setup lang="ts">
import { computed, onMounted, ref, shallowRef } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { requestIndoorMap, type IndoorMap, type IndoorNode } from '../../utils/indoor-api'

type PointRole = 'origin' | 'destination' | 'waypoint'

interface FloorSection {
  floor: string
  nodes: IndoorNode[]
}

const role = shallowRef<PointRole>('origin')
const index = shallowRef(0)
const buildingId = shallowRef('default')
const keyword = shallowRef('')
const loading = shallowRef(true)
const currentFloor = shallowRef('')

const indoorMap = ref<IndoorMap | null>(null)

const floorSections = computed<FloorSection[]>(() => {
  const map = indoorMap.value
  if (!map) return []

  return map.floors.map((floor) => ({
    floor,
    nodes: map.nodes.filter((node) => node.floor === floor),
  }))
})

const filteredSections = computed<FloorSection[]>(() => {
  const normalizedKeyword = keyword.value.trim().toLowerCase()
  if (!normalizedKeyword) {
    return floorSections.value
  }

  return floorSections.value
    .map((section) => ({
      floor: section.floor,
      nodes: section.nodes.filter((node) => {
        const name = node.name.toLowerCase()
        const type = node.type.toLowerCase()
        return (
          name.includes(normalizedKeyword) ||
          type.includes(normalizedKeyword) ||
          node.floor.toLowerCase().includes(normalizedKeyword)
        )
      }),
    }))
    .filter((section) => section.nodes.length > 0)
})

const visibleSections = computed(() => {
  if (keyword.value.trim()) {
    return filteredSections.value
  }

  if (!currentFloor.value) {
    return floorSections.value
  }

  const activeSection = floorSections.value.find((section) => section.floor === currentFloor.value)
  const remainingSections = floorSections.value.filter((section) => section.floor !== currentFloor.value)
  return activeSection ? [activeSection, ...remainingSections] : floorSections.value
})

async function loadIndoorNodes() {
  try {
    loading.value = true
    indoorMap.value = await requestIndoorMap(buildingId.value)
    currentFloor.value = indoorMap.value.floors[0] || ''
  } catch (error) {
    console.error('加载室内点位失败:', error)
    uni.showToast({
      title: error instanceof Error ? error.message : '加载室内点位失败',
      icon: 'none',
    })
  } finally {
    loading.value = false
  }
}

function closePage() {
  uni.navigateBack()
}

function selectFloor(floor: string) {
  currentFloor.value = floor
}

function selectNode(node: IndoorNode) {
  const eventData = {
    id: node.id,
    name: node.name,
    floor: node.floor,
    type: node.type,
    role: role.value,
    index: index.value,
    buildingId: buildingId.value,
  }

  uni.$emit('indoorNodeSelected', eventData)
  uni.setStorageSync('pendingIndoorNodeSelection', eventData)
  uni.navigateBack()
}

onLoad((options) => {
  if (options.role === 'origin' || options.role === 'destination' || options.role === 'waypoint') {
    role.value = options.role
  }
  if (options.index) {
    index.value = Number.parseInt(options.index, 10) || 0
  }
  if (typeof options.buildingId === 'string' && options.buildingId.trim()) {
    buildingId.value = options.buildingId.trim()
  }
  if (typeof options.floor === 'string' && options.floor.trim()) {
    currentFloor.value = options.floor.trim()
  }
})

onMounted(() => {
  loadIndoorNodes()
})
</script>

<template>
  <view class="page">
    <view class="nav-bar">
      <text class="nav-title">选择室内点位</text>
      <view class="nav-close" @click="closePage">
        <text class="nav-close-icon">×</text>
      </view>
    </view>

    <view class="search-wrap">
      <view class="search-box">
        <text class="search-icon">⌕</text>
        <input
          v-model="keyword"
          class="search-input"
          placeholder="搜索店铺 / 设施 / 楼层"
          placeholder-class="search-placeholder"
          confirm-type="search"
        />
      </view>
    </view>

    <view v-if="indoorMap?.floors.length" class="floor-tabs">
      <view
        v-for="floor in indoorMap.floors"
        :key="floor"
        class="floor-chip"
        :class="{ active: currentFloor === floor }"
        @click="selectFloor(floor)"
      >
        <text class="floor-chip-text">{{ floor }}</text>
      </view>
    </view>

    <scroll-view show-scrollbar="false" scroll-y class="scroll-area">
      <view v-if="loading" class="state-box">
        <text class="state-text">加载中...</text>
      </view>

      <view v-else-if="!visibleSections.length" class="state-box">
        <text class="state-text">未找到匹配的室内点位</text>
      </view>

      <template v-else>
        <view
          v-for="section in visibleSections"
          :key="section.floor"
          class="section"
        >
          <view class="section-head">
            <text class="section-title">{{ section.floor }}</text>
            <text class="section-sub">{{ section.nodes.length }} 个点位</text>
          </view>

          <view class="node-list">
            <view
              v-for="node in section.nodes"
              :key="node.id"
              class="node-card"
              @click="selectNode(node)"
            >
              <view class="node-main">
                <text class="node-name">{{ node.name }}</text>
                <text class="node-meta">{{ node.type }}</text>
              </view>
              <text class="node-action">选择</text>
            </view>
          </view>
        </view>
      </template>
    </scroll-view>
  </view>
</template>

<style scoped>
.page {
  height: 100vh;
  overflow: hidden;
  background: var(--app-page-bg);
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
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
  font-weight: 700;
  color: var(--app-text);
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
  color: var(--app-text-muted);
}

.search-wrap {
  padding: 16rpx 32rpx 20rpx;
}

.search-box {
  height: 76rpx;
  border-radius: 999rpx;
  background: var(--app-surface-panel);
  border: 1rpx solid var(--app-border);
  display: flex;
  align-items: center;
  padding: 0 28rpx;
  gap: 16rpx;
}

.search-icon {
  font-size: 30rpx;
  color: var(--app-text-soft);
  line-height: 1;
}

.search-input {
  flex: 1;
  height: 100%;
  font-size: 28rpx;
  color: var(--app-text);
}

.search-placeholder {
  color: var(--app-text-soft);
}

.floor-tabs {
  display: flex;
  gap: 14rpx;
  padding: 0 32rpx 12rpx;
  overflow-x: auto;
}

.floor-chip {
  flex-shrink: 0;
  min-width: 96rpx;
  height: 60rpx;
  border-radius: 999rpx;
  background: var(--app-surface-panel);
  border: 1rpx solid var(--app-border);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 20rpx;
  box-sizing: border-box;
}

.floor-chip.active {
  background: var(--app-primary-soft);
  border-color: transparent;
}

.floor-chip-text {
  font-size: 24rpx;
  color: var(--app-text-muted);
  font-weight: 700;
}

.floor-chip.active .floor-chip-text {
  color: var(--app-primary);
}

.scroll-area {
  flex: 1;
  min-height: 0;
  padding: 0 32rpx 40rpx;
  box-sizing: border-box;
}

.state-box {
  min-height: 280rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.state-text {
  font-size: 28rpx;
  color: var(--app-text-soft);
}

.section {
  margin-top: 20rpx;
}

.section-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 18rpx;
}

.section-title {
  font-size: 30rpx;
  font-weight: 700;
  color: var(--app-text);
}

.section-sub {
  font-size: 22rpx;
  color: var(--app-text-soft);
}

.node-list {
  display: flex;
  flex-direction: column;
  gap: 14rpx;
}

.node-card {
  min-height: 104rpx;
  padding: 20rpx 22rpx;
  border-radius: 22rpx;
  background: var(--app-surface-panel);
  border: 1rpx solid var(--app-border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
  box-sizing: border-box;
}

.node-main {
  min-width: 0;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.node-name {
  font-size: 28rpx;
  color: var(--app-text);
  font-weight: 700;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.node-meta {
  font-size: 22rpx;
  color: var(--app-text-muted);
}

.node-action {
  flex-shrink: 0;
  font-size: 24rpx;
  color: var(--app-primary);
  font-weight: 700;
}
</style>

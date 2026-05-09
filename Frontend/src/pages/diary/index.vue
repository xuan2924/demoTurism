<script setup lang="ts">
import { computed, ref, shallowRef } from 'vue'
import { onShow } from '@dcloudio/uni-app'

import { ensureAuthenticated, getAuthToken, getCurrentUserFromStorage } from '../../utils/auth-api'
import {
  fetchPublicTravelNotesPage,
  likeTravelNote,
  PUBLIC_TRAVEL_NOTES_PAGE_SIZE,
  unlikeTravelNote,
  type TravelNoteSummary,
} from '../../utils/diary-note'

type DiaryCategory = 'all' | 'campus' | 'citywalk' | 'mountain' | 'culture'

interface DiaryCard {
  id: string
  noteId?: string
  title: string
  author: string
  authorInitial: string
  likeCount: number
  likedByMe: boolean
  coverImage: string
  coverHeight: number
  category: DiaryCategory
}

interface TabItem {
  text: string
  icon: string
  iconActive: string
  active: boolean
  path: string
}

const publishedCards = ref<DiaryCard[]>([])
const loadingPublishedCards = shallowRef(false)
const loadingMorePublishedCards = shallowRef(false)
const refreshingPublishedCards = shallowRef(false)
const emptyMessage = shallowRef('还没有公开游记')
const currentPage = shallowRef(0)
const totalPublishedCount = shallowRef(0)
const hasMorePublishedCards = shallowRef(true)
const initialFeedLoaded = shallowRef(false)
const lastFeedToken = shallowRef(getAuthToken())

const searchQuery = ref('')
const searchActive = ref(false)

const tabs: TabItem[] = [
  { text: '首页', icon: '/static/icons/home.svg', iconActive: '/static/icons/home-active.svg', active: false, path: '/pages/index/index' },
  { text: '导航', icon: '/static/icons/nav.svg', iconActive: '/static/icons/nav-active.svg', active: false, path: '/pages/navigation/outdoor' },
  { text: '我的行程', icon: '/static/icons/trip.svg', iconActive: '/static/icons/trip-active.svg', active: false, path: '/pages/trip/index' },
  { text: '发现', icon: '/static/icons/location.svg', iconActive: '/static/icons/location-active.svg', active: true, path: '/pages/diary/index' },
]

const profileInitial = computed(() => {
  const nickname = getCurrentUserFromStorage()?.nickname?.trim()
  return (nickname && nickname.slice(0, 1)) || '旅'
})

const allCards = computed(() => {
  if (!searchQuery.value) {
    return [...publishedCards.value]
  }
  const q = searchQuery.value.toLowerCase()
  return publishedCards.value.filter(
    (card) =>
      card.title.toLowerCase().includes(q) ||
      card.author.toLowerCase().includes(q)
  )
})

function toggleSearch() {
  searchActive.value = !searchActive.value
  if (!searchActive.value) {
    searchQuery.value = ''
  }
}

const waterfallColumns = computed(() => {
  const columns: [DiaryCard[], DiaryCard[]] = [[], []]
  const heights = [0, 0]

  allCards.value.forEach((card) => {
    const targetIndex = heights[0] <= heights[1] ? 0 : 1
    columns[targetIndex].push(card)
    heights[targetIndex] += estimateCardHeight(card)
  })

  return columns
})

const leftCards = computed(() => waterfallColumns.value[0])
const rightCards = computed(() => waterfallColumns.value[1])

function estimateCardHeight(card: DiaryCard): number {
  const titleHeight = card.title.length > 18 ? 90 : 54
  return card.coverHeight + titleHeight + 130
}

function formatLikeCount(value: number): string {
  if (value >= 10000) {
    return `${(value / 10000).toFixed(1)}w`
  }

  if (value >= 1000) {
    return `${(value / 1000).toFixed(1)}k`
  }

  return `${value}`
}

function buildPublishedCard(note: TravelNoteSummary, index: number): DiaryCard {
  const seedHeights = [408, 362, 438, 386]
  const fallbackCovers = [
    '/static/mock-diary/bupt-gate.jpg',
    '/static/mock-diary/great-wall.jpg',
    '/static/mock-diary/palace-courtyard.jpg',
    '/static/mock-diary/canyon-river.jpg',
  ]
  const fallbackCover = fallbackCovers[index % fallbackCovers.length]
  const author = note.authorName.trim() || '旅行用户'

  return {
    id: note.id,
    noteId: note.id,
    title: note.title.trim() || '未命名日记',
    author,
    authorInitial: author.slice(0, 1) || '旅',
    likeCount: note.likeCount,
    likedByMe: note.likedByMe,
    coverImage: note.coverImage || fallbackCover,
    coverHeight: seedHeights[index % seedHeights.length],
    category: 'all',
  }
}

const likeSubmittingMap = ref<Record<string, boolean>>({})

function isLikeSubmitting(noteId?: string): boolean {
  if (!noteId) {
    return false
  }
  return Boolean(likeSubmittingMap.value[noteId])
}

function patchCardLikeState(noteId: string, payload: { likeCount: number, likedByMe: boolean }) {
  publishedCards.value = publishedCards.value.map((item) => {
    if (item.noteId !== noteId) {
      return item
    }
    return {
      ...item,
      likeCount: payload.likeCount,
      likedByMe: payload.likedByMe,
    }
  })
}

function getLoadedNoteIds(): Set<string> {
  const ids = new Set<string>()
  publishedCards.value.forEach((card) => {
    if (card.noteId) {
      ids.add(card.noteId)
    }
  })
  return ids
}

function patchExistingCards(notes: TravelNoteSummary[]): void {
  if (!notes.length || !publishedCards.value.length) {
    return
  }

  const updateMap = new Map<string, TravelNoteSummary>()
  notes.forEach((note) => {
    updateMap.set(note.id, note)
  })

  publishedCards.value = publishedCards.value.map((card, index) => {
    if (!card.noteId) {
      return card
    }
    const next = updateMap.get(card.noteId)
    if (!next) {
      return card
    }

    const rebuilt = buildPublishedCard(next, index)
    return {
      ...card,
      title: rebuilt.title,
      author: rebuilt.author,
      authorInitial: rebuilt.authorInitial,
      likeCount: rebuilt.likeCount,
      likedByMe: rebuilt.likedByMe,
      coverImage: rebuilt.coverImage,
    }
  })
}

function syncTopPageCards(notes: TravelNoteSummary[]): void {
  if (!notes.length) {
    return
  }

  const currentCardsByNoteId = new Map<string, DiaryCard>()
  publishedCards.value.forEach((card) => {
    if (card.noteId) {
      currentCardsByNoteId.set(card.noteId, card)
    }
  })

  const topNoteIds = new Set(notes.map((note) => note.id))
  const nextTopCards = notes.map((note, index) => {
    const rebuilt = buildPublishedCard(note, index)
    const currentCard = currentCardsByNoteId.get(note.id)
    if (!currentCard) {
      return rebuilt
    }

    return {
      ...currentCard,
      title: rebuilt.title,
      author: rebuilt.author,
      authorInitial: rebuilt.authorInitial,
      likeCount: rebuilt.likeCount,
      likedByMe: rebuilt.likedByMe,
      coverImage: rebuilt.coverImage,
      coverHeight: rebuilt.coverHeight,
    }
  })

  const remainingCards = publishedCards.value.filter((card) => !card.noteId || !topNoteIds.has(card.noteId))
  publishedCards.value = [...nextTopCards, ...remainingCards]
}

function appendUniqueCards(notes: TravelNoteSummary[], startIndex: number): void {
  const loadedIds = getLoadedNoteIds()
  const nextCards = notes
    .filter((note) => !loadedIds.has(note.id))
    .map((note, index) => buildPublishedCard(note, startIndex + index))
  if (!nextCards.length) {
    return
  }
  publishedCards.value = [...publishedCards.value, ...nextCards]
}

async function loadInitialPublishedCards() {
  if (loadingPublishedCards.value) {
    return
  }

  loadingPublishedCards.value = true

  try {
    const page = await fetchPublicTravelNotesPage(1, PUBLIC_TRAVEL_NOTES_PAGE_SIZE)
    publishedCards.value = page.items.map((note, index) => buildPublishedCard(note, index))
    currentPage.value = page.page
    totalPublishedCount.value = page.total
    hasMorePublishedCards.value = publishedCards.value.length < page.total
    emptyMessage.value = page.items.length ? '' : '还没有公开游记'
    initialFeedLoaded.value = true
    lastFeedToken.value = getAuthToken()
  } catch (error) {
    publishedCards.value = []
    currentPage.value = 0
    totalPublishedCount.value = 0
    hasMorePublishedCards.value = false
    const message = error instanceof Error ? error.message : '游记列表加载失败'
    emptyMessage.value = '游记列表加载失败'
    uni.showToast({
      title: message,
      icon: 'none',
    })
  } finally {
    loadingPublishedCards.value = false
  }
}

async function loadMorePublishedCards() {
  if (
    loadingPublishedCards.value
    || loadingMorePublishedCards.value
    || refreshingPublishedCards.value
    || !hasMorePublishedCards.value
  ) {
    return
  }

  loadingMorePublishedCards.value = true
  try {
    const nextPage = currentPage.value + 1
    const page = await fetchPublicTravelNotesPage(nextPage, PUBLIC_TRAVEL_NOTES_PAGE_SIZE)
    patchExistingCards(page.items)
    appendUniqueCards(page.items, publishedCards.value.length)
    currentPage.value = Math.max(currentPage.value, page.page)
    totalPublishedCount.value = page.total
    hasMorePublishedCards.value = publishedCards.value.length < page.total && page.items.length > 0
  } catch (error) {
    const message = error instanceof Error ? error.message : '更多游记加载失败'
    uni.showToast({
      title: message,
      icon: 'none',
    })
  } finally {
    loadingMorePublishedCards.value = false
  }
}

async function handlePullRefresh() {
  if (refreshingPublishedCards.value) {
    return
  }

  refreshingPublishedCards.value = true
  try {
    const page = await fetchPublicTravelNotesPage(1, PUBLIC_TRAVEL_NOTES_PAGE_SIZE)
    syncTopPageCards(page.items)
    totalPublishedCount.value = page.total
    currentPage.value = Math.max(currentPage.value, page.page)
    hasMorePublishedCards.value = publishedCards.value.length < page.total
    emptyMessage.value = publishedCards.value.length ? '' : '还没有公开游记'
    lastFeedToken.value = getAuthToken()
  } catch (error) {
    const message = error instanceof Error ? error.message : '刷新游记失败'
    uni.showToast({
      title: message,
      icon: 'none',
    })
  } finally {
    refreshingPublishedCards.value = false
    uni.stopPullDownRefresh()
  }
}

async function handleToggleLike(item: DiaryCard) {
  if (!item.noteId || isLikeSubmitting(item.noteId)) {
    return
  }
  if (!getAuthToken()) {
    uni.showToast({
      title: '未登录无法点赞',
      icon: 'none',
    })
    return
  }

  const previousLikedByMe = item.likedByMe
  const previousLikeCount = item.likeCount
  const nextLikedByMe = !previousLikedByMe
  const nextLikeCount = Math.max(previousLikeCount + (nextLikedByMe ? 1 : -1), 0)

  likeSubmittingMap.value = {
    ...likeSubmittingMap.value,
    [item.noteId]: true,
  }
  patchCardLikeState(item.noteId, {
    likeCount: nextLikeCount,
    likedByMe: nextLikedByMe,
  })

  try {
    const nextState = nextLikedByMe
      ? await likeTravelNote(item.noteId)
      : await unlikeTravelNote(item.noteId)

    patchCardLikeState(item.noteId, {
      likeCount: nextState.likeCount,
      likedByMe: nextState.likedByMe,
    })
  } catch (error) {
    patchCardLikeState(item.noteId, {
      likeCount: previousLikeCount,
      likedByMe: previousLikedByMe,
    })

    const message = error instanceof Error ? error.message : '点赞操作失败'
    uni.showToast({
      title: message,
      icon: 'none',
    })
  } finally {
    const nextMap = { ...likeSubmittingMap.value }
    delete nextMap[item.noteId]
    likeSubmittingMap.value = nextMap
  }
}

function goDetail(item: DiaryCard) {
  if (!item.noteId) {
    return
  }

  uni.navigateTo({
    url: `/pages/diary/detail?noteId=${encodeURIComponent(item.noteId)}`,
  })
}

function switchTab(tab: 'nearby' | 'food') {
  if (tab === 'nearby') {
    uni.navigateTo({ url: '/pages/discovery/nearby' })
    return
  }

  uni.navigateTo({ url: '/pages/discovery/food' })
}

async function goEditor() {
  try {
    await ensureAuthenticated()
  } catch {
    uni.showToast({
      title: '请先登录',
      icon: 'none',
    })
    setTimeout(() => {
      uni.reLaunch({ url: '/pages/login/index' })
    }, 180)
    return
  }

  uni.navigateTo({ url: '/pages/diary/editor' })
}

function goMainTab(tab: TabItem) {
  if (tab.active) {
    return
  }

  uni.switchTab({ url: tab.path })
}

onShow(() => {
  const currentToken = getAuthToken()
  if (!initialFeedLoaded.value || currentToken !== lastFeedToken.value) {
    void loadInitialPublishedCards()
  }
})
</script>

<template>
  <view class="page">
    <view class="page-glow page-glow-top"></view>
    <view class="page-glow page-glow-bottom"></view>

    <view class="header-main">
      <view class="nav-content">
        <view class="avatar" @click="uni.navigateTo({ url: '/pages/profile/index' })">
          <text class="avatar-text">{{ profileInitial }}</text>
        </view>

        <!-- Navbar 原有文字，会在搜索框展开时淡出 -->
        <view class="switch-row" :class="{ 'nav-hidden': searchActive }">
          <view class="switch-tab" @click="switchTab('nearby')">
            <text class="switch-text muted">附近</text>
            <view class="switch-line placeholder"></view>
          </view>
          <view class="switch-tab active">
            <text class="switch-text active">日记</text>
            <view class="switch-line"></view>
          </view>
          <view class="switch-tab" @click="switchTab('food')">
            <text class="switch-text muted">美食</text>
            <view class="switch-line placeholder"></view>
          </view>
        </view>

        <!-- 替换原有的 avatar 为右上角动作组和向左展开的搜索框 -->
        <view class="header-actions">
          <!-- 展开式输入框 -->
          <view class="search-expansion" :class="{ 'is-expanded': searchActive }">
            <input 
              class="search-input" 
              v-model="searchQuery" 
              placeholder="搜索游记/用户" 
              confirm-type="search" 
            />
          </view>

          <!-- 搜索与折叠按钮 -->
          <view class="action-btn" @click="toggleSearch">
            <view class="search-icon-small" :class="{ 'search-close': searchActive }"></view>
          </view>
          
          <!-- 加号按钮（当搜索激活时隐藏避免遮挡） -->
          <view class="action-btn" @click="goEditor" v-if="!searchActive">
             <view class="plus-icon-small"></view>
          </view>
        </view>
      </view>
    </view>

    <scroll-view
      scroll-y
      class="content-scroll"
      :show-scrollbar="false"
      lower-threshold="260"
      refresher-enabled
      :refresher-triggered="refreshingPublishedCards"
      @refresherrefresh="handlePullRefresh"
      @scrolltolower="loadMorePublishedCards"
    >
      <view class="feed-shell">
        <view v-if="allCards.length" class="waterfall">
          <view class="waterfall-col">
            <view class="diary-card" v-for="item in leftCards" :key="item.id" @click="goDetail(item)">
              <view class="card-cover-wrap" :style="{ height: `${item.coverHeight}rpx` }">
                <image class="card-cover" :src="item.coverImage" mode="aspectFill" />
                <view class="card-cover-mask"></view>
              </view>

              <view class="card-main">
                <view class="card-title">{{ item.title }}</view>

                <view class="card-meta">
                  <view class="author-wrap">
                    <view class="author-avatar">
                      <text class="author-avatar-text">{{ item.authorInitial }}</text>
                    </view>
                    <text class="author-name">{{ item.author }}</text>
                  </view>

                  <view
                    class="like-wrap"
                    :class="{ active: item.likedByMe, pending: isLikeSubmitting(item.noteId) }"
                    @click.stop="handleToggleLike(item)"
                  >
                    <image
                      class="like-icon"
                      :src="item.likedByMe ? '/static/icons/heart-filled.svg' : '/static/icons/heart.svg'"
                      mode="aspectFit"
                    />
                    <text class="like-count">{{ formatLikeCount(item.likeCount) }}</text>
                  </view>
                </view>
              </view>
            </view>
          </view>

          <view class="waterfall-col">
            <view class="diary-card" v-for="item in rightCards" :key="item.id" @click="goDetail(item)">
              <view class="card-cover-wrap" :style="{ height: `${item.coverHeight}rpx` }">
                <image class="card-cover" :src="item.coverImage" mode="aspectFill" />
                <view class="card-cover-mask"></view>
              </view>

              <view class="card-main">
                <view class="card-title">{{ item.title }}</view>

                <view class="card-meta">
                  <view class="author-wrap">
                    <view class="author-avatar">
                      <text class="author-avatar-text">{{ item.authorInitial }}</text>
                    </view>
                    <text class="author-name">{{ item.author }}</text>
                  </view>

                  <view
                    class="like-wrap"
                    :class="{ active: item.likedByMe, pending: isLikeSubmitting(item.noteId) }"
                    @click.stop="handleToggleLike(item)"
                  >
                    <image
                      class="like-icon"
                      :src="item.likedByMe ? '/static/icons/heart-filled.svg' : '/static/icons/heart.svg'"
                      mode="aspectFit"
                    />
                    <text class="like-count">{{ formatLikeCount(item.likeCount) }}</text>
                  </view>
                </view>
              </view>
            </view>
          </view>
        </view>

        <view v-else class="empty-state">
          <view class="empty-state-plate">
            <text class="empty-state-title">{{ loadingPublishedCards ? '正在加载游记' : '这里还没有内容' }}</text>
            <text class="empty-state-subtitle">{{ loadingPublishedCards ? '稍等片刻，正在同步公开游记列表' : emptyMessage }}</text>
            <view v-if="!loadingPublishedCards" class="empty-state-action" @click="goEditor">
              <text class="empty-state-action-text">去写第一篇游记</text>
            </view>
          </view>
        </view>

        <view v-if="allCards.length" class="feed-more-state">
          <text class="feed-more-text">
            {{ loadingMorePublishedCards ? '正在加载更多游记' : hasMorePublishedCards ? `继续下滑加载更多（共${totalPublishedCount}条）` : '已经到底了' }}
          </text>
        </view>

        <view class="content-bottom-space"></view>
      </view>
    </scroll-view>

    <view class="tabbar">
      <view class="tabbar-bg"></view>
      <view class="tab-item" :class="{ active: tab.active }" v-for="tab in tabs" :key="tab.text" @click="goMainTab(tab)">
        <image class="tab-icon" :src="tab.active ? tab.iconActive : tab.icon" mode="aspectFit" />
        <text class="tab-text" :class="{ active: tab.active }">{{ tab.text }}</text>
      </view>
    </view>
  </view>
</template>

<style scoped>
:global(html),
:global(body),
:global(#app),
:global(.uni-page-body) {
  height: 100%;
  overflow: hidden;
}

:global(body) {
  margin: 0;
}

.page {
  --accent-color: #5aaee2;
  --accent-strong: #007aff;
  --accent-soft: rgba(90, 174, 226, 0.12);
  --page-surface: #f3f5f7;
  --page-bg: #edf1f4;
  --page-border: rgba(17, 24, 39, 0.06);
  position: relative;
  height: 100vh;
  overflow: hidden;
  background:
    radial-gradient(circle at top left, rgba(255, 255, 255, 0.85) 0%, rgba(255, 255, 255, 0) 28%),
    linear-gradient(180deg, #f3f5f7 0%, #edf1f4 24%, #e9edf0 100%);
}

.page-glow {
  position: absolute;
  z-index: 0;
  border-radius: 999rpx;
  filter: blur(18rpx);
  pointer-events: none;
}

.page-glow-top {
  top: 110rpx;
  right: -130rpx;
  width: 320rpx;
  height: 320rpx;
  background: radial-gradient(circle, rgba(164, 212, 246, 0.3) 0%, rgba(164, 212, 246, 0) 72%);
}

.page-glow-bottom {
  left: -140rpx;
  bottom: 220rpx;
  width: 320rpx;
  height: 320rpx;
  background: radial-gradient(circle, rgba(168, 213, 255, 0.22) 0%, rgba(168, 213, 255, 0) 72%);
}

.header-main {
  position: fixed;
  left: 0;
  top: 0;
  z-index: 30;
  width: 750rpx;
  height: calc(54px + var(--status-bar-height));
  box-sizing: border-box;
  padding-top: calc(var(--status-bar-height) + 6rpx);
  background: var(--page-surface);
}

.nav-content {
  position: relative;
  height: 46px;
  width: 100%;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--page-surface);
}

.avatar {
  position: absolute;
  left: 20rpx;
  top: 50%;
  width: 74rpx;
  height: 74rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  transform: translateY(-50%);
  background: var(--page-surface);
  border: 2rpx solid rgba(90, 174, 226, 0.26);
  box-shadow: 0 12rpx 24rpx rgba(75, 122, 170, 0.18);
  z-index: 10;
}

.avatar-text {
  font-size: 24rpx;
  font-weight: 700;
  color: var(--accent-strong);
}

.switch-row {
  display: flex;
  align-items: center;
  gap: 54rpx;
  white-space: nowrap;
  transition: opacity 0.3s ease;
}

.switch-row.nav-hidden {
  opacity: 0;
  pointer-events: none;
}

.switch-text {
  font-family: "PingFang SC", sans-serif;
  font-size: 30rpx;
  line-height: 42rpx;
  white-space: nowrap;
}

.switch-text.muted {
  color: #7f8790;
  font-weight: 500;
}

.switch-text.active {
  color: #111827;
  font-weight: 700;
}

.switch-tab {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-start;
  min-width: 56rpx;
}

.switch-line {
  margin-top: 6rpx;
  width: 40rpx;
  height: 6rpx;
  border-radius: 999rpx;
  background: var(--accent-strong);
  box-shadow: 0 8rpx 18rpx rgba(0, 122, 255, 0.22);
}

.switch-line.placeholder {
  opacity: 0;
  box-shadow: none;
}

.header-actions {
  position: absolute;
  right: 20rpx;
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.action-btn {
  width: 64rpx;
  height: 64rpx;
  border-radius: 50%;
  background: var(--page-surface);
  box-shadow: 0 4rpx 12rpx rgba(15, 23, 42, 0.05);
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1rpx solid rgba(90, 174, 226, 0.2);
  z-index: 2;
}

.search-expansion {
  position: absolute;
  right: 76rpx;
  height: 64rpx;
  width: 0;
  background: #ffffff;
  border-radius: 999rpx;
  overflow: hidden;
  transition: width 0.3s cubic-bezier(0.4, 0, 0.2, 1), padding 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  box-sizing: border-box;
  display: flex;
  align-items: center;
  z-index: 10;
}

.search-expansion.is-expanded {
  width: 480rpx;
  padding: 0 24rpx;
  box-shadow: 0 4rpx 16rpx rgba(15, 23, 42, 0.06);
  border: 1rpx solid rgba(0, 122, 255, 0.15);
}

.search-input {
  width: 100%;
  font-size: 26rpx;
  color: #333;
}

.search-icon-small {
  position: relative;
  width: 28rpx;
  height: 28rpx;
  border: 4rpx solid #334155;
  border-radius: 50%;
  box-sizing: border-box;
  transition: all 0.3s ease;
}

.search-icon-small::after {
  content: '';
  position: absolute;
  right: -6rpx;
  bottom: -6rpx;
  width: 10rpx;
  height: 4rpx;
  border-radius: 4rpx;
  background: #334155;
  transform: rotate(45deg);
  transition: all 0.3s ease;
}

.search-icon-small.search-close {
  border-color: transparent;
}
.search-icon-small.search-close::before,
.search-icon-small.search-close::after {
  content: '';
  position: absolute;
  left: 50%;
  top: 50%;
  width: 28rpx;
  height: 4rpx;
  background: #334155;
  border-radius: 4rpx;
}
.search-icon-small.search-close::before { transform: translate(-50%, -50%) rotate(45deg); }
.search-icon-small.search-close::after { transform: translate(-50%, -50%) rotate(-45deg); }

.plus-icon-small {
  position: relative;
  width: 24rpx;
  height: 24rpx;
}
.plus-icon-small::before,
.plus-icon-small::after {
  content: '';
  position: absolute;
  left: 50%;
  top: 50%;
  border-radius: 999rpx;
  background: #334155;
  transform: translate(-50%, -50%);
}
.plus-icon-small::before { width: 24rpx; height: 4rpx; }
.plus-icon-small::after { width: 4rpx; height: 24rpx; }

.content-scroll {
  position: relative;
  z-index: 1;
  height: 100%;
  scrollbar-width: none;
}

.content-scroll::-webkit-scrollbar {
  width: 0;
  height: 0;
  display: none;
}

.feed-shell {
  padding: calc(var(--status-bar-height) + 60px) 20rpx calc(220rpx + env(safe-area-inset-bottom));
  box-sizing: border-box;
}

.waterfall {
  display: flex;
  align-items: flex-start;
  gap: 16rpx;
}

.waterfall-col {
  width: 347rpx;
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.diary-card {
  width: 347rpx;
  border-radius: 28rpx;
  overflow: hidden;
  background: rgba(255, 255, 255, 0.9);
  box-shadow: 0 20rpx 40rpx rgba(15, 23, 42, 0.07);
}

.card-cover-wrap {
  position: relative;
  width: 100%;
  overflow: hidden;
}

.card-cover {
  width: 100%;
  height: 100%;
}

.card-cover-mask {
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(15, 23, 42, 0) 42%, rgba(15, 23, 42, 0.24) 100%);
}

.card-main {
  padding: 18rpx 18rpx 20rpx;
}

.card-title {
  height: 82rpx;
  overflow: hidden;
  font-size: 28rpx;
  line-height: 1.45;
  font-weight: 400;
  color: #000000;
}

.card-meta {
  margin-top: 14rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12rpx;
}

.author-wrap,
.like-wrap {
  display: flex;
  align-items: center;
}

.author-wrap {
  min-width: 0;
  gap: 10rpx;
}

.author-avatar {
  width: 34rpx;
  height: 34rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #b8dfff 0%, #6caee6 100%);
}

.author-avatar-text {
  font-size: 18rpx;
  font-weight: 700;
  color: #ffffff;
}

.author-name {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 21rpx;
  color: #374151;
}

.like-wrap {
  gap: 6rpx;
  flex-shrink: 0;
  display: flex;
  align-items: center;
}

.like-wrap.active {
}

.like-wrap.pending {
  opacity: 0.72;
}

.like-icon {
  width: 24rpx;
  height: 24rpx;
}

.like-count {
  font-size: 20rpx;
  color: #4b5563;
}

.empty-state {
  padding: 120rpx 12rpx 0;
}

.empty-state-plate {
  padding: 48rpx 34rpx;
  border-radius: 32rpx;
  text-align: center;
  background: rgba(255, 255, 255, 0.86);
  box-shadow: 0 20rpx 40rpx rgba(15, 23, 42, 0.07);
}

.empty-state-title {
  display: block;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 34rpx;
  color: #203754;
}

.empty-state-subtitle {
  display: block;
  margin-top: 14rpx;
  font-size: 24rpx;
  line-height: 1.6;
  color: #70859e;
}

.empty-state-action {
  margin: 28rpx auto 0;
  width: 260rpx;
  height: 78rpx;
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #4b8bcd 0%, #2d5f8f 100%);
}

.empty-state-action-text {
  font-size: 24rpx;
  color: #ffffff;
}

.feed-more-state {
  padding: 28rpx 0 12rpx;
  text-align: center;
}

.feed-more-text {
  font-size: 22rpx;
  color: #7f8790;
}

.content-bottom-space {
  height: 12rpx;
}

.tabbar {
  position: fixed;
  left: 24rpx;
  right: 24rpx;
  bottom: calc(28rpx + env(safe-area-inset-bottom));
  height: 108rpx;
  z-index: 100;
  display: flex;
  align-items: center;
  justify-content: space-around;
}

.tabbar-bg {
  position: absolute;
  inset: 0;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.82);
  backdrop-filter: blur(28rpx);
  box-shadow: 0 20rpx 50rpx rgba(15, 23, 42, 0.1);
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
  gap: 6rpx;
}

.tab-item.active::before {
  content: '';
  position: absolute;
  left: 10rpx;
  right: 10rpx;
  top: 8rpx;
  bottom: 8rpx;
  border-radius: 999rpx;
  background: rgba(0, 122, 255, 0.1);
}

.tab-icon {
  position: relative;
  z-index: 1;
  width: 42rpx;
  height: 42rpx;
}

.tab-text {
  position: relative;
  z-index: 1;
  font-family: "SF Pro", "PingFang SC", sans-serif;
  font-size: 20rpx;
  line-height: 1;
  font-weight: 500;
  color: #8a8f96;
  white-space: nowrap;
}

.tab-text.active {
  color: #007aff;
}
</style>

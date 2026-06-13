<script setup lang="ts">
import { computed, ref, shallowRef } from 'vue'
import { onShow } from '@dcloudio/uni-app'

import AppAvatarBadge from '../../components/common/AppAvatarBadge.vue'
import AppBottomTabBar from '../../components/common/AppBottomTabBar.vue'
import { ensureAuthenticated, getAuthToken, getCurrentUserFromStorage } from '../../utils/auth-api'
import { getCurrentPageUrl, openLoginPage } from '../../utils/auth-navigation'
import {
  fetchPublicTravelNotesPage,
  likeTravelNote,
  PUBLIC_TRAVEL_NOTES_PAGE_SIZE,
  searchTravelNotes,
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
  key: string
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
const searchResultCards = ref<DiaryCard[]>([])
const searching = shallowRef(false)
const fulltextMode = shallowRef(false)

const tabs: TabItem[] = [
  { key: 'home', text: '首页', icon: '/static/icons/home.svg', iconActive: '/static/icons/home-active.svg', active: false, path: '/pages/index/index' },
  { key: 'nav', text: '导航', icon: '/static/icons/nav.svg', iconActive: '/static/icons/nav-active.svg', active: false, path: '/pages/navigation/outdoor' },
  { key: 'trip', text: '行程', icon: '/static/icons/trip.svg', iconActive: '/static/icons/trip-active.svg', active: false, path: '/pages/trip/index' },
  { key: 'discovery', text: '发现', icon: '/static/icons/location.svg', iconActive: '/static/icons/location-active.svg', active: true, path: '/pages/diary/index' },
]

const profileInitial = computed(() => {
  const nickname = getCurrentUserFromStorage()?.nickname?.trim()
  return (nickname && nickname.slice(0, 1)) || '旅'
})

const allCards = computed(() => {
  if (searchActive.value && searchQuery.value.trim()) {
    return [...searchResultCards.value]
  }
  return [...publishedCards.value]
})

let searchTimer: ReturnType<typeof setTimeout> | null = null

async function doSearch(keyword: string) {
  if (!keyword.trim()) {
    searchResultCards.value = []
    return
  }

  searching.value = true

  try {
    const result = await searchTravelNotes(keyword, 1, 50)
    searchResultCards.value = result.items.map((note, index) => buildPublishedCard(note, index))
  } catch (error) {
    searchResultCards.value = []
    const message = error instanceof Error ? error.message : '搜索失败'
    uni.showToast({ title: message, icon: 'none' })
  } finally {
    searching.value = false
  }
}

function onSearchInput() {
  if (searchTimer) {
    clearTimeout(searchTimer)
  }
  searchTimer = setTimeout(() => {
    void doSearch(searchQuery.value)
  }, 300)
}

function toggleSearch() {
  searchActive.value = !searchActive.value
  if (!searchActive.value) {
    searchQuery.value = ''
    searchResultCards.value = []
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
      openLoginPage({
        redirectUrl: getCurrentPageUrl(),
        mode: 'reLaunch',
      })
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

function handleMainTabSelect(key: string) {
  const target = tabs.find((tab) => tab.key === key)
  if (!target) {
    return
  }
  goMainTab(target)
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
    <view class="header-main">
      <view class="nav-content">
        <view class="avatar" @click="uni.navigateTo({ url: '/pages/profile/index' })">
          <AppAvatarBadge :text="profileInitial" :size="74" :font-size="30" :core-inset="6" />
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
              placeholder="搜索游记"
              confirm-type="search"
              @input="onSearchInput"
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
      :refresher-enabled="!(searchActive && searchQuery.trim())"
      :refresher-triggered="refreshingPublishedCards"
      @refresherrefresh="handlePullRefresh"
      @scrolltolower="(searchActive && searchQuery.trim()) ? undefined : loadMorePublishedCards"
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
                    <AppAvatarBadge class="author-avatar" :text="item.authorInitial" :size="34" :font-size="18" :core-inset="3" :ring-rotation="10" />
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
                    <AppAvatarBadge class="author-avatar" :text="item.authorInitial" :size="34" :font-size="18" :core-inset="3" :ring-rotation="10" />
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
            {{ searching ? '正在搜索...' : searchActive && searchQuery.trim() ? `搜索到 ${searchResultCards.length} 条结果` : loadingMorePublishedCards ? '正在加载更多游记' : hasMorePublishedCards ? `继续下滑加载更多（共${totalPublishedCount}条）` : '已经到底了' }}
          </text>
        </view>

        <view class="content-bottom-space"></view>
      </view>
    </scroll-view>

    <AppBottomTabBar
      active-key="discovery"
      :items="tabs.map((tab) => ({ key: tab.key, label: tab.text, icon: tab.icon, activeIcon: tab.iconActive }))"
      @select="handleMainTabSelect"
    />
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
  --accent-color: var(--app-primary);
  --accent-strong: var(--app-primary);
  --accent-soft: var(--app-primary-soft);
  --page-surface: var(--app-surface);
  --page-bg: var(--app-page-bg);
  --page-border: var(--app-border);
  position: relative;
  height: 100vh;
  overflow: hidden;
  background: linear-gradient(180deg, var(--app-page-grad-top) 0%, var(--app-page-bg) 20%, var(--app-page-grad-bottom) 100%);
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
  display: flex;
  align-items: center;
  justify-content: center;
  transform: translateY(-50%);
  z-index: 10;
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
  color: var(--app-text-muted);
  font-weight: 500;
}

.switch-text.active {
  color: var(--app-text);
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
  box-shadow: 0 4rpx 12rpx var(--app-shadow-color);
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1rpx solid var(--page-border);
  z-index: 2;
}

.search-expansion {
  position: absolute;
  right: 76rpx;
  height: 64rpx;
  width: 0;
  background: var(--app-surface-strong);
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
  box-shadow: 0 4rpx 16rpx var(--app-shadow-color);
  border: 1rpx solid var(--app-input-border);
}

.search-input {
  width: 100%;
  font-size: 26rpx;
  color: var(--app-text);
}

.search-icon-small {
  position: relative;
  width: 28rpx;
  height: 28rpx;
  border: 4rpx solid var(--app-text-soft);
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
  background: var(--app-text-soft);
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
  background: var(--app-text-soft);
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
  background: var(--app-text-soft);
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
  background: var(--app-surface-strong);
  box-shadow: 0 12rpx 28rpx var(--app-shadow-color);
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
  color: var(--app-text);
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
  flex-shrink: 0;
}

.author-name {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 21rpx;
  color: var(--app-text-muted);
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
  color: var(--app-text-soft);
}

.empty-state {
  padding: 120rpx 12rpx 0;
}

.empty-state-plate {
  padding: 48rpx 34rpx;
  border-radius: 32rpx;
  text-align: center;
  background: var(--app-surface-strong);
  box-shadow: 0 12rpx 28rpx var(--app-shadow-color);
}

.empty-state-title {
  display: block;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 34rpx;
  color: var(--app-text);
}

.empty-state-subtitle {
  display: block;
  margin-top: 14rpx;
  font-size: 24rpx;
  line-height: 1.6;
  color: var(--app-text-muted);
}

.empty-state-action {
  margin: 28rpx auto 0;
  width: 260rpx;
  height: 78rpx;
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--app-primary);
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
</style>

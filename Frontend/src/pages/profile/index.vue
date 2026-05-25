<script setup lang="ts">
import { computed, onMounted, ref, shallowRef } from 'vue'
import { onShow } from '@dcloudio/uni-app'

import AppAvatarBadge from '../../components/common/AppAvatarBadge.vue'
import {
  addCheckIn,
  clearAuthSession,
  fetchCurrentUser,
  getCurrentUserFromStorage,
  removeCheckIn,
  type AuthUserInfo,
} from '../../utils/auth-api'
import { getCurrentPageUrl, openLoginPage } from '../../utils/auth-navigation'
import {
  fetchLikedTravelNotes,
  fetchMyTravelNotes,
  likeTravelNote,
  unlikeTravelNote,
  type TravelNoteSummary,
} from '../../utils/diary-note'
import { getAllSpots, resolveCurrentSpotByLocation, type SpotItem } from '../../utils/spot-api'

type DetailSheetKind = 'interest' | 'checkin' | null
type ProfileDiaryTab = 'published' | 'liked'

interface CheckInItem {
  id: number
  name: string
}

interface ProfileDiaryCard {
  id: string
  noteId?: string
  title: string
  author: string
  authorInitial: string
  likeCount: number
  likedByMe: boolean
  coverImage: string
  coverHeight: number
}

const PROFILE_DIARY_PAGE_SIZE = 20
const PROFILE_DIARY_COVER_HEIGHTS = [408, 362, 438, 386]
const PROFILE_DIARY_FALLBACK_COVERS = [
  '/static/mock-diary/bupt-gate.jpg',
  '/static/mock-diary/great-wall.jpg',
  '/static/mock-diary/palace-courtyard.jpg',
  '/static/mock-diary/canyon-river.jpg',
]

const canGoBack = computed(() => {
  const pages = getCurrentPages()
  return pages.length > 1
})

const currentUser = ref<AuthUserInfo | null>(getCurrentUserFromStorage())
const allSpots = ref<SpotItem[]>([])
const isCheckInSubmitting = ref(false)
const deletingSpotId = ref<number | null>(null)
const activeDetailSheet = ref<DetailSheetKind>(null)
const activeDiaryTab = shallowRef<ProfileDiaryTab>('published')
const publishedDiaryCards = ref<ProfileDiaryCard[]>([])
const likedDiaryCards = ref<ProfileDiaryCard[]>([])
const loadingPublishedDiaryCards = shallowRef(false)
const loadingLikedDiaryCards = shallowRef(false)
const publishedDiaryLoaded = shallowRef(false)
const likedDiaryLoaded = shallowRef(false)
const diaryLikeSubmittingMap = ref<Record<string, boolean>>({})

const displayName = computed(() => currentUser.value?.nickname || '未登录用户')
const displayPhone = computed(() => {
  const phone = currentUser.value?.phone || ''
  const normalizedPhone = phone.trim()
  if (/^\d{11}$/.test(normalizedPhone)) {
    return normalizedPhone.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2')
  }
  return normalizedPhone || '-'
})
const userMonogram = computed(() => {
  const name = displayName.value.trim()
  if (!name || name === '未登录用户') {
    return '旅'
  }
  return name.slice(0, 1).toUpperCase()
})
const interestTags = computed(() => currentUser.value?.tag ?? [])
const spotNameMap = computed(() => new Map(allSpots.value.map((spot) => [spot.id, spot.name])))
const checkinItems = computed<CheckInItem[]>(() =>
  (currentUser.value?.visitedSpots ?? []).map((id) => ({
    id,
    name: spotNameMap.value.get(id) ?? `景点 #${id}`,
  })),
)
const interestCountText = computed(() => String(interestTags.value.length).padStart(2, '0'))
const visitedCountText = computed(() => String(checkinItems.value.length).padStart(2, '0'))
const isDetailSheetVisible = computed(() => activeDetailSheet.value !== null)
const activeDiaryCards = computed(() =>
  activeDiaryTab.value === 'published' ? publishedDiaryCards.value : likedDiaryCards.value,
)
const isDiarySectionLoading = computed(() =>
  activeDiaryTab.value === 'published' ? loadingPublishedDiaryCards.value : loadingLikedDiaryCards.value,
)
const activeDiaryEmptyTitle = computed(() => {
  if (isDiarySectionLoading.value) {
    return '正在加载日记'
  }
  return activeDiaryTab.value === 'published' ? '还没有发布日记' : '还没有点赞日记'
})
const activeDiaryEmptySubtitle = computed(() => {
  if (isDiarySectionLoading.value) {
    return '稍等片刻，正在同步当前日记列表。'
  }
  return activeDiaryTab.value === 'published'
    ? '写下第一篇游记后，会在这里展示。'
    : '给喜欢的游记点个赞后，会在这里展示。'
})
const diaryColumns = computed<[ProfileDiaryCard[], ProfileDiaryCard[]]>(() => {
  const columns: [ProfileDiaryCard[], ProfileDiaryCard[]] = [[], []]
  const heights = [0, 0]

  activeDiaryCards.value.forEach((card) => {
    const targetIndex = heights[0] <= heights[1] ? 0 : 1
    columns[targetIndex].push(card)
    heights[targetIndex] += estimateDiaryCardHeight(card)
  })

  return columns
})
const leftDiaryCards = computed(() => diaryColumns.value[0])
const rightDiaryCards = computed(() => diaryColumns.value[1])
const sheetTitle = computed(() => {
  if (activeDetailSheet.value === 'interest') {
    return '我的兴趣'
  }
  if (activeDetailSheet.value === 'checkin') {
    return '打卡足迹'
  }
  return ''
})
const sheetSubtitle = computed(() => {
  if (activeDetailSheet.value === 'interest') {
    return '把偏好留给系统，让路线更懂你。'
  }
  if (activeDetailSheet.value === 'checkin') {
    return '展示最近打卡过的景点，更多记录已归档。'
  }
  return ''
})
const lastLoginText = computed(() => {
  const lastLoginAt = currentUser.value?.lastLoginAt
  if (!lastLoginAt) {
    return '首次'
  }

  const lastLoginTime = Date.parse(lastLoginAt)
  if (Number.isNaN(lastLoginTime)) {
    return '近期'
  }

  const diffHours = Math.floor((Date.now() - lastLoginTime) / (1000 * 60 * 60))
  if (diffHours < 1) {
    return '刚刚'
  }
  if (diffHours < 24) {
    return `${diffHours}h`
  }

  const diffDays = Math.floor(diffHours / 24)
  if (diffDays < 30) {
    return `${diffDays}天`
  }
  return '常驻'
})

function estimateDiaryCardHeight(card: ProfileDiaryCard): number {
  const titleHeight = card.title.length > 18 ? 90 : 54
  return card.coverHeight + titleHeight + 130
}

function buildProfileDiaryCard(
  note: TravelNoteSummary,
  index: number,
  authorOverride?: string,
): ProfileDiaryCard {
  const author = (authorOverride ?? note.authorName).trim() || '旅行用户'

  return {
    id: note.id,
    noteId: note.id,
    title: note.title.trim() || '未命名日记',
    author,
    authorInitial: author.slice(0, 1) || '旅',
    likeCount: note.likeCount,
    likedByMe: note.likedByMe,
    coverImage: note.coverImage || PROFILE_DIARY_FALLBACK_COVERS[index % PROFILE_DIARY_FALLBACK_COVERS.length],
    coverHeight: PROFILE_DIARY_COVER_HEIGHTS[index % PROFILE_DIARY_COVER_HEIGHTS.length],
  }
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

function isDiaryLikeSubmitting(noteId?: string): boolean {
  if (!noteId) {
    return false
  }

  return Boolean(diaryLikeSubmittingMap.value[noteId])
}

function patchDiaryCardLikeState(
  cards: ProfileDiaryCard[],
  noteId: string,
  payload: { likeCount: number, likedByMe: boolean },
): ProfileDiaryCard[] {
  return cards.map((card) => {
    if (card.noteId !== noteId) {
      return card
    }

    return {
      ...card,
      likeCount: payload.likeCount,
      likedByMe: payload.likedByMe,
    }
  })
}

function patchAllDiaryCardLikeState(noteId: string, payload: { likeCount: number, likedByMe: boolean }) {
  publishedDiaryCards.value = patchDiaryCardLikeState(publishedDiaryCards.value, noteId, payload)
  likedDiaryCards.value = patchDiaryCardLikeState(likedDiaryCards.value, noteId, payload)
}

function findDiaryCard(noteId: string): ProfileDiaryCard | null {
  const publishedCard = publishedDiaryCards.value.find((card) => card.noteId === noteId)
  if (publishedCard) {
    return { ...publishedCard }
  }

  const likedCard = likedDiaryCards.value.find((card) => card.noteId === noteId)
  return likedCard ? { ...likedCard } : null
}

function removeLikedDiaryCard(noteId: string) {
  likedDiaryCards.value = likedDiaryCards.value.filter((card) => card.noteId !== noteId)
}

function ensureLikedDiaryCard(card: ProfileDiaryCard) {
  if (likedDiaryCards.value.some((item) => item.noteId === card.noteId)) {
    return
  }

  likedDiaryCards.value = [{ ...card }, ...likedDiaryCards.value]
}

function goBack() {
  if (canGoBack.value) {
    uni.navigateBack()
    return
  }

  uni.switchTab({ url: '/pages/index/index' })
}

function goToSettings() {
  uni.navigateTo({ url: '/pages/settings/index' })
}

function goToInterestTags() {
  uni.navigateTo({ url: '/pages/profile/interest-tags' })
}

function goToHome() {
  uni.switchTab({ url: '/pages/index/index' })
}

function openInterestSheet() {
  activeDetailSheet.value = 'interest'
}

function openCheckinSheet() {
  activeDetailSheet.value = 'checkin'
}

function closeDetailSheet() {
  activeDetailSheet.value = null
}

function goDiaryDetail(item: ProfileDiaryCard) {
  if (!item.noteId) {
    return
  }

  uni.navigateTo({ url: `/pages/diary/detail?noteId=${encodeURIComponent(item.noteId)}` })
}

async function loadPublishedDiaryCards(force: boolean = false) {
  if (loadingPublishedDiaryCards.value || (publishedDiaryLoaded.value && !force)) {
    return
  }

  loadingPublishedDiaryCards.value = true
  try {
    const notes = await fetchMyTravelNotes(1, PROFILE_DIARY_PAGE_SIZE)
    publishedDiaryCards.value = notes.map((note, index) => buildProfileDiaryCard(note, index, '我'))
    publishedDiaryLoaded.value = true
  } catch (error) {
    const message = error instanceof Error ? error.message : '游记列表加载失败'
    if (message === '请先登录') {
      clearAuthSession()
      openLoginPage({
        redirectUrl: getCurrentPageUrl(),
        mode: 'reLaunch',
      })
      return
    }
    uni.showToast({ title: message, icon: 'none' })
  } finally {
    loadingPublishedDiaryCards.value = false
  }
}

async function loadLikedDiaryCards(force: boolean = false) {
  if (loadingLikedDiaryCards.value || (likedDiaryLoaded.value && !force)) {
    return
  }

  loadingLikedDiaryCards.value = true
  try {
    const notes = await fetchLikedTravelNotes(1, PROFILE_DIARY_PAGE_SIZE)
    likedDiaryCards.value = notes.map((note, index) => buildProfileDiaryCard(note, index))
    likedDiaryLoaded.value = true
  } catch (error) {
    const message = error instanceof Error ? error.message : '点赞日记列表加载失败'
    if (message === '请先登录') {
      clearAuthSession()
      openLoginPage({
        redirectUrl: getCurrentPageUrl(),
        mode: 'reLaunch',
      })
      return
    }
    uni.showToast({ title: message, icon: 'none' })
  } finally {
    loadingLikedDiaryCards.value = false
  }
}

function switchDiaryTab(tab: ProfileDiaryTab) {
  if (activeDiaryTab.value === tab) {
    return
  }

  activeDiaryTab.value = tab
  if (tab === 'liked') {
    loadLikedDiaryCards()
    return
  }

  loadPublishedDiaryCards()
}

async function handleToggleDiaryLike(item: ProfileDiaryCard) {
  if (!item.noteId || isDiaryLikeSubmitting(item.noteId)) {
    return
  }

  const noteId = item.noteId
  const snapshot = findDiaryCard(noteId) ?? { ...item }
  const previousLikedByMe = item.likedByMe
  const previousLikeCount = item.likeCount
  const nextLikedByMe = !previousLikedByMe
  const nextLikeCount = Math.max(0, previousLikeCount + (nextLikedByMe ? 1 : -1))

  diaryLikeSubmittingMap.value = {
    ...diaryLikeSubmittingMap.value,
    [noteId]: true,
  }
  patchAllDiaryCardLikeState(noteId, {
    likeCount: nextLikeCount,
    likedByMe: nextLikedByMe,
  })

  try {
    const nextState = nextLikedByMe
      ? await likeTravelNote(noteId)
      : await unlikeTravelNote(noteId)
    patchAllDiaryCardLikeState(noteId, {
      likeCount: nextState.likeCount,
      likedByMe: nextState.likedByMe,
    })

    if (!nextState.likedByMe) {
      removeLikedDiaryCard(noteId)
    } else if (likedDiaryLoaded.value) {
      ensureLikedDiaryCard({
        ...snapshot,
        likeCount: nextState.likeCount,
        likedByMe: true,
      })
    }
  } catch (error) {
    patchAllDiaryCardLikeState(noteId, {
      likeCount: previousLikeCount,
      likedByMe: previousLikedByMe,
    })
    if (previousLikedByMe && likedDiaryLoaded.value) {
      ensureLikedDiaryCard({
        ...snapshot,
        likeCount: previousLikeCount,
        likedByMe: true,
      })
    }

    const message = error instanceof Error ? error.message : '点赞操作失败'
    if (message === '请先登录' || message === '未登录无法点赞') {
      clearAuthSession()
      openLoginPage({
        redirectUrl: getCurrentPageUrl(),
        mode: 'reLaunch',
      })
      return
    }
    uni.showToast({ title: message, icon: 'none' })
  } finally {
    const nextMap = { ...diaryLikeSubmittingMap.value }
    delete nextMap[noteId]
    diaryLikeSubmittingMap.value = nextMap
  }
}

function confirmDeleteCheckIn(item: CheckInItem): Promise<boolean> {
  return new Promise((resolve) => {
    uni.showModal({
      title: '删除打卡',
      content: `确认删除 ${item.name} 的打卡记录吗？`,
      confirmText: '删除',
      success: (res) => resolve(Boolean(res.confirm)),
      fail: () => resolve(false),
    })
  })
}

async function handleCheckIn() {
  if (isCheckInSubmitting.value) {
    return
  }

  isCheckInSubmitting.value = true
  uni.showLoading({ title: '打卡中' })

  try {
    const { latitude, longitude } = await resolveCurrentSpotByLocation()
    const result = await addCheckIn(latitude, longitude)
    currentUser.value = result.userInfo
    uni.hideLoading()
    uni.showToast({
      title: result.alreadyCheckedIn ? `已打卡 ${result.spotName}` : `打卡成功 ${result.spotName}`,
      icon: 'none',
    })
  } catch (error) {
    uni.hideLoading()
    const message = error instanceof Error ? error.message : '打卡失败'
    if (message === '请先登录') {
      clearAuthSession()
      openLoginPage({
        redirectUrl: getCurrentPageUrl(),
        mode: 'reLaunch',
      })
      return
    }
    uni.showToast({ title: message, icon: 'none' })
  } finally {
    isCheckInSubmitting.value = false
  }
}

async function handleDeleteCheckIn(item: CheckInItem) {
  if (deletingSpotId.value !== null) {
    return
  }

  const confirmed = await confirmDeleteCheckIn(item)
  if (!confirmed) {
    return
  }

  deletingSpotId.value = item.id
  uni.showLoading({ title: '删除中' })

  try {
    const result = await removeCheckIn(item.id)
    currentUser.value = result.userInfo
    uni.hideLoading()
    uni.showToast({
      title: result.removed ? `已删除 ${item.name}` : `${item.name} 已不在列表中`,
      icon: 'none',
    })
  } catch (error) {
    uni.hideLoading()
    const message = error instanceof Error ? error.message : '删除打卡记录失败'
    if (message === '请先登录') {
      clearAuthSession()
      openLoginPage({
        redirectUrl: getCurrentPageUrl(),
        mode: 'reLaunch',
      })
      return
    }
    uni.showToast({ title: message, icon: 'none' })
  } finally {
    deletingSpotId.value = null
  }
}

async function loadSpotNames() {
  try {
    allSpots.value = await getAllSpots()
  } catch {
    allSpots.value = []
  }
}

onMounted(() => {
  loadSpotNames()
})

onShow(async () => {
  if (!currentUser.value) {
    openLoginPage({
      redirectUrl: getCurrentPageUrl(),
      mode: 'reLaunch',
    })
    return
  }

  try {
    currentUser.value = await fetchCurrentUser()
    await loadPublishedDiaryCards(true)
    if (likedDiaryLoaded.value) {
      await loadLikedDiaryCards(true)
    }
  } catch {
    clearAuthSession()
    openLoginPage({
      redirectUrl: getCurrentPageUrl(),
      mode: 'reLaunch',
    })
  }
})
</script>

<template>
  <view class="page">
    <view class="page-glow page-glow-left"></view>
    <view class="page-glow page-glow-right"></view>
    <view class="page-grid"></view>

    <view class="page-header">
      <view class="header-icon-btn" @click="goBack">
        <view class="back-arrow"></view>
      </view>

      <view class="header-title-wrap">
        <text class="header-eyebrow">Traveler Profile</text>
        <text class="page-title">我的</text>
      </view>

      <view class="header-icon-btn settings-btn" @click="goToSettings">
        <image class="settings-icon" src="/static/icons/settings.svg" mode="aspectFit" />
      </view>
    </view>

    <scroll-view scroll-y class="content-scroll" :show-scrollbar="false">
      <view class="content-body">
        <view class="hero-card card-enter">
          <view class="hero-main">
            <AppAvatarBadge class="profile-avatar" :text="userMonogram" :size="124" :font-size="54" :core-inset="10" />

            <view class="hero-copy">
              <text class="hero-badge">旅途档案</text>
              <text class="hero-name">{{ displayName }}</text>
              <text class="hero-account">账号 {{ displayPhone }}</text>
            </view>
          </view>

          <view class="hero-meta hero-meta-action" @click="goToHome">
            <text class="hero-meta-label">今日状态</text>
            <text class="hero-meta-value">准备出发</text>
          </view>
        </view>

        <view class="summary-grid card-enter delay-1">
          <view class="summary-item summary-item-action" @click="openInterestSheet">
            <text class="summary-value">{{ interestCountText }}</text>
            <text class="summary-label">兴趣标签</text>
          </view>
          <view class="summary-divider"></view>
          <view class="summary-item summary-item-action" @click="openCheckinSheet">
            <text class="summary-value">{{ visitedCountText }}</text>
            <text class="summary-label">打卡足迹</text>
          </view>
          <view class="summary-divider"></view>
          <view class="summary-item">
            <text class="summary-value">{{ lastLoginText }}</text>
            <text class="summary-label">最近登录</text>
          </view>
        </view>

        <view class="panel diary-panel card-enter delay-2">
          <view class="diary-panel-header">
            <view class="diary-panel-copy">
              <text class="panel-title">我的日记</text>
              <text class="panel-subtitle">
                {{ activeDiaryTab === 'published' ? '展示我发布的游记。' : '展示我点赞过的游记。' }}
              </text>
            </view>

            <view class="diary-switch">
              <view
                class="diary-switch-btn"
                :class="{ active: activeDiaryTab === 'published' }"
                @click="switchDiaryTab('published')"
              >
                <text class="diary-switch-text" :class="{ active: activeDiaryTab === 'published' }">我发布</text>
              </view>
              <view
                class="diary-switch-btn"
                :class="{ active: activeDiaryTab === 'liked' }"
                @click="switchDiaryTab('liked')"
              >
                <text class="diary-switch-text" :class="{ active: activeDiaryTab === 'liked' }">我点赞</text>
              </view>
            </view>
          </view>

          <view v-if="activeDiaryCards.length" class="diary-waterfall">
            <view class="diary-waterfall-col">
              <view class="diary-card" v-for="item in leftDiaryCards" :key="item.id" @click="goDiaryDetail(item)">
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
                      :class="{ active: item.likedByMe, pending: isDiaryLikeSubmitting(item.noteId) }"
                      @click.stop="handleToggleDiaryLike(item)"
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

            <view class="diary-waterfall-col">
              <view class="diary-card" v-for="item in rightDiaryCards" :key="item.id" @click="goDiaryDetail(item)">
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
                      :class="{ active: item.likedByMe, pending: isDiaryLikeSubmitting(item.noteId) }"
                      @click.stop="handleToggleDiaryLike(item)"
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
              <text class="empty-state-title">{{ activeDiaryEmptyTitle }}</text>
              <text class="empty-state-subtitle">{{ activeDiaryEmptySubtitle }}</text>
            </view>
          </view>
        </view>

        <view class="content-bottom-space"></view>
      </view>
    </scroll-view>

    <view v-if="isDetailSheetVisible" class="detail-sheet-mask" @click="closeDetailSheet"></view>
    <view v-if="isDetailSheetVisible" class="detail-sheet">
      <view class="detail-sheet-handle"></view>
      <view class="detail-sheet-header">
        <view>
          <text class="detail-sheet-title">{{ sheetTitle }}</text>
          <text class="detail-sheet-subtitle">{{ sheetSubtitle }}</text>
        </view>
        <view v-if="activeDetailSheet === 'interest'" class="panel-action" @click="goToInterestTags">
          <text class="panel-action-text">管理</text>
        </view>
        <view
          v-else-if="activeDetailSheet === 'checkin'"
          class="count-badge checkin-button"
          :class="{ 'checkin-button-disabled': isCheckInSubmitting }"
          @click="handleCheckIn"
        >
          <text class="count-badge-text">{{ isCheckInSubmitting ? '打卡中...' : '打卡' }}</text>
        </view>
      </view>

      <scroll-view show-scrollbar="false" scroll-y class="detail-sheet-scroll">
        <view v-if="activeDetailSheet === 'interest'" class="detail-sheet-content">
          <view v-if="interestTags.length" class="sheet-chip-group">
            <view v-for="(item, index) in interestTags" :key="`sheet-interest-${index}`" class="tag-chip interest-chip">
              <text class="tag-text">{{ item }}</text>
            </view>
          </view>
          <text v-else class="empty-text">暂未设置兴趣标签</text>
        </view>

        <view v-else-if="activeDetailSheet === 'checkin'" class="detail-sheet-content">
          <view v-if="checkinItems.length" class="sheet-checkin-grid">
            <view v-for="item in checkinItems" :key="`sheet-checkin-${item.id}`" class="checkin-tile">
              <text class="checkin-name">{{ item.name }}</text>
              <view
                class="checkin-delete"
                :class="{ 'checkin-delete-disabled': deletingSpotId === item.id }"
                @click.stop="handleDeleteCheckIn(item)"
              >
                <text class="checkin-delete-text">×</text>
              </view>
            </view>
          </view>
          <text v-else class="empty-text">还没有打卡记录</text>
        </view>
        <view class="detail-sheet-bottom-space"></view>
      </scroll-view>
    </view>
  </view>
</template>

<style scoped>
.page {
  --page-bg-top: #eef6fb;
  --page-bg-bottom: #dbe8f6;
  --panel-bg: rgba(255, 255, 255, 0.7);
  --panel-border: rgba(255, 255, 255, 0.82);
  --panel-shadow: 0 18rpx 48rpx rgba(58, 94, 135, 0.12);
  --ink-strong: #0f2239;
  --ink-muted: #6e7f96;
  --brand: #3f7db4;
  --brand-soft: #d9edff;
  --accent: #f4b960;
  position: relative;
  height: 100vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  background:
    linear-gradient(180deg, var(--page-bg-top) 0%, #e9f3fb 30%, var(--page-bg-bottom) 100%);
  color: var(--ink-strong);
}

.page-glow {
  position: absolute;
  border-radius: 999rpx;
  filter: blur(18rpx);
  opacity: 0.7;
  pointer-events: none;
}

.page-glow-left {
  top: 110rpx;
  left: -110rpx;
  width: 300rpx;
  height: 300rpx;
  background: radial-gradient(circle, rgba(129, 194, 255, 0.45) 0%, rgba(129, 194, 255, 0) 72%);
}

.page-glow-right {
  top: 260rpx;
  right: -120rpx;
  width: 320rpx;
  height: 320rpx;
  background: radial-gradient(circle, rgba(255, 204, 135, 0.34) 0%, rgba(255, 204, 135, 0) 72%);
}

.page-grid {
  position: absolute;
  inset: 0;
  opacity: 0.23;
  background-image:
    linear-gradient(rgba(104, 146, 187, 0.08) 2rpx, transparent 2rpx),
    linear-gradient(90deg, rgba(104, 146, 187, 0.08) 2rpx, transparent 2rpx);
  background-size: 44rpx 44rpx;
  mask-image: linear-gradient(180deg, rgba(0, 0, 0, 0.2) 0%, rgba(0, 0, 0, 0) 100%);
  pointer-events: none;
}

.page-header {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: calc(16rpx + env(safe-area-inset-top)) 32rpx 8rpx;
  background: transparent;
}

.header-title-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4rpx;
}

.header-eyebrow {
  font-size: 18rpx;
  letter-spacing: 6rpx;
  text-transform: uppercase;
  color: rgba(63, 125, 180, 0.72);
}

.page-title {
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 36rpx;
  line-height: 1;
  color: var(--ink-strong);
}

.header-icon-btn {
  width: 68rpx;
  height: 68rpx;
  border-radius: 22rpx;
}

.header-icon-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.58);
  border: 2rpx solid rgba(255, 255, 255, 0.82);
  box-shadow: 0 10rpx 28rpx rgba(88, 127, 170, 0.1);
}

.settings-btn {
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.82) 0%, rgba(226, 240, 251, 0.82) 100%);
}

.back-arrow {
  width: 18rpx;
  height: 18rpx;
  border-left: 4rpx solid var(--ink-strong);
  border-bottom: 4rpx solid var(--ink-strong);
  transform: rotate(45deg);
}

.settings-icon {
  width: 34rpx;
  height: 34rpx;
  opacity: 0.72;
}

.content-scroll {
  position: relative;
  z-index: 1;
  flex: 1;
  min-height: 0;
}

.content-body {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
  min-height: 100%;
  box-sizing: border-box;
  padding: 12rpx 28rpx 0;
}

.hero-card,
.summary-grid,
.panel {
  position: relative;
  overflow: hidden;
  border: 2rpx solid var(--panel-border);
  background: var(--panel-bg);
  box-shadow: var(--panel-shadow);
}

.hero-card::after,
.panel::after {
  content: '';
  position: absolute;
  top: -60rpx;
  right: -40rpx;
  width: 220rpx;
  height: 220rpx;
  border-radius: 999rpx;
  background: radial-gradient(circle, rgba(255, 255, 255, 0.42) 0%, rgba(255, 255, 255, 0) 72%);
  pointer-events: none;
}

.hero-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 208rpx;
  padding: 28rpx;
  border-radius: 36rpx;
  background:
    linear-gradient(135deg, rgba(255, 255, 255, 0.92) 0%, rgba(223, 239, 252, 0.78) 100%);
}

.hero-main {
  display: flex;
  align-items: center;
  gap: 24rpx;
}

.profile-avatar {
  flex-shrink: 0;
}

.hero-copy {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.hero-badge {
  align-self: flex-start;
  padding: 8rpx 16rpx;
  border-radius: 999rpx;
  font-size: 18rpx;
  color: #81551a;
  background: rgba(244, 185, 96, 0.2);
}

.hero-name {
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 44rpx;
  line-height: 1.15;
  color: var(--ink-strong);
}

.hero-account {
  font-size: 24rpx;
  line-height: 1.2;
  letter-spacing: 2rpx;
  color: var(--ink-muted);
}

.hero-meta {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  justify-content: flex-end;
  gap: 8rpx;
  margin-left: 16rpx;
}

.hero-meta-action:active {
  opacity: 0.88;
}

.hero-meta-label {
  font-size: 20rpx;
  color: rgba(110, 127, 150, 0.92);
}

.hero-meta-value {
  padding: 14rpx 22rpx;
  border-radius: 24rpx 24rpx 8rpx 24rpx;
  background: linear-gradient(135deg, #3c78ae 0%, #244b73 100%);
  font-size: 24rpx;
  color: #ffffff;
}

.summary-grid {
  display: grid;
  grid-template-columns: 1fr 2rpx 1fr 2rpx 1fr;
  align-items: center;
  min-height: 126rpx;
  padding: 0 12rpx;
  border-radius: 30rpx;
}

.summary-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
}

.summary-item-action:active {
  opacity: 0.82;
}

.summary-value {
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 34rpx;
  color: var(--ink-strong);
}

.summary-label {
  font-size: 22rpx;
  color: var(--ink-muted);
}

.summary-divider {
  width: 2rpx;
  height: 58rpx;
  background: linear-gradient(180deg, rgba(63, 125, 180, 0) 0%, rgba(63, 125, 180, 0.3) 50%, rgba(63, 125, 180, 0) 100%);
}

.panel {
  border-radius: 32rpx;
  padding: 28rpx;
}

.diary-panel {
  padding: 28rpx 20rpx 24rpx;
}

.diary-panel-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20rpx;
  padding: 0 8rpx;
}

.diary-panel-copy {
  min-width: 0;
  flex: 1;
}

.diary-switch {
  flex-shrink: 0;
  display: inline-flex;
  align-items: center;
  gap: 10rpx;
  padding: 8rpx;
  border-radius: 999rpx;
  background: rgba(63, 125, 180, 0.08);
}

.diary-switch-btn {
  min-width: 108rpx;
  height: 56rpx;
  padding: 0 20rpx;
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.diary-switch-btn.active {
  background: linear-gradient(135deg, rgba(75, 139, 205, 0.96) 0%, rgba(45, 95, 143, 0.96) 100%);
  box-shadow: 0 10rpx 24rpx rgba(51, 102, 156, 0.18);
}

.diary-switch-text {
  font-size: 22rpx;
  color: rgba(63, 125, 180, 0.88);
}

.diary-switch-text.active {
  color: #ffffff;
}

.panel-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20rpx;
}

.panel-title {
  display: block;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 32rpx;
  line-height: 1.15;
  color: var(--ink-strong);
}

.panel-subtitle {
  display: block;
  margin-top: 10rpx;
  font-size: 22rpx;
  line-height: 1.45;
  color: rgba(110, 127, 150, 0.92);
}

.panel-action {
  padding: 10rpx 18rpx;
  border-radius: 999rpx;
  background: rgba(63, 125, 180, 0.1);
}

.panel-action-text,
.count-badge-text {
  font-size: 22rpx;
  color: var(--brand);
}

.count-badge {
  padding: 10rpx 16rpx;
  border-radius: 999rpx;
  background: rgba(63, 125, 180, 0.1);
}

.checkin-button {
  min-width: 132rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2rpx solid rgba(63, 125, 180, 0.18);
}

.checkin-button-disabled {
  opacity: 0.7;
}

.chip-group {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14rpx;
  margin-top: 22rpx;
}

.tag-chip {
  min-width: 0;
  width: 100%;
  padding: 14rpx 12rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.86);
  border: 2rpx solid rgba(122, 181, 235, 0.52);
  box-sizing: border-box;
}

.interest-chip {
  box-shadow: inset 0 0 0 2rpx rgba(255, 255, 255, 0.45);
}

.more-chip {
  background: rgba(63, 125, 180, 0.12);
  border-color: rgba(63, 125, 180, 0.18);
}

.tag-text {
  display: block;
  font-size: 24rpx;
  line-height: 1.2;
  text-align: center;
  color: #5c7695;
}

.checkin-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16rpx;
  margin-top: 22rpx;
}

.checkin-tile {
  width: fit-content;
  max-width: 100%;
  min-height: 0;
  padding: 12rpx 20rpx 12rpx 24rpx;
  border-radius: 24rpx;
  display: inline-flex;
  flex-direction: row;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16rpx;
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.94) 0%, rgba(234, 244, 252, 0.92) 100%);
  border: 2rpx solid rgba(132, 187, 238, 0.38);
}

.checkin-tile .checkin-delete {
  align-self: center;
}

.checkin-tile-more {
  padding: 12rpx 20rpx;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, rgba(63, 125, 180, 0.14) 0%, rgba(255, 255, 255, 0.86) 100%);
}

.checkin-tile-more .checkin-name {
  text-align: center;
}

.checkin-name {
  flex: 0 1 auto;
  font-size: 24rpx;
  line-height: 1.35;
  text-align: left;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  color: #536f90;
}

.checkin-delete {
  width: 40rpx;
  height: 40rpx;
  flex-shrink: 0;
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(63, 125, 180, 0.1);
  border: 2rpx solid rgba(63, 125, 180, 0.14);
}

.checkin-delete-disabled {
  opacity: 0.45;
}

.checkin-delete-text {
  font-size: 24rpx;
  line-height: 1;
  color: var(--brand);
}

.diary-waterfall {
  margin-top: 24rpx;
  display: flex;
  align-items: flex-start;
  gap: 16rpx;
}

.diary-waterfall-col {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.diary-card {
  width: 100%;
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
  flex-shrink: 0;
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
  padding: 28rpx 8rpx 0;
}

.empty-state-plate {
  padding: 44rpx 34rpx;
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

.empty-text {
  display: block;
  margin-top: 22rpx;
  font-size: 24rpx;
  line-height: 1.4;
  color: rgba(110, 127, 150, 0.92);
}

.detail-sheet-mask {
  position: absolute;
  inset: 0;
  z-index: 15;
  background: rgba(20, 34, 52, 0.22);
}

.detail-sheet {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 16;
  min-height: 48vh;
  max-height: 72vh;
  border-radius: 36rpx 36rpx 0 0;
  background: linear-gradient(180deg, rgba(248, 252, 255, 0.98) 0%, rgba(232, 242, 250, 0.98) 100%);
  box-shadow: 0 -18rpx 48rpx rgba(58, 94, 135, 0.18);
  border-top: 2rpx solid rgba(255, 255, 255, 0.9);
  display: flex;
  flex-direction: column;
}

.detail-sheet-handle {
  width: 88rpx;
  height: 8rpx;
  border-radius: 999rpx;
  background: rgba(110, 127, 150, 0.34);
  margin: 16rpx auto 0;
}

.detail-sheet-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20rpx;
  padding: 24rpx 28rpx 0;
}

.detail-sheet-title {
  display: block;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 32rpx;
  color: var(--ink-strong);
}

.detail-sheet-subtitle {
  display: block;
  margin-top: 10rpx;
  font-size: 22rpx;
  line-height: 1.45;
  color: rgba(110, 127, 150, 0.92);
}

.detail-sheet-scroll {
  flex: 1;
  min-height: 0;
}

.detail-sheet-content {
  padding: 22rpx 28rpx 0;
}

.sheet-chip-group {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14rpx;
}

.sheet-checkin-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}

.detail-sheet-bottom-space {
  height: calc(28rpx + env(safe-area-inset-bottom));
}

.content-bottom-space {
  height: calc(24rpx + env(safe-area-inset-bottom));
}

.card-enter {
  animation: card-rise 0.68s cubic-bezier(0.2, 0.8, 0.2, 1) both;
}

.delay-1 {
  animation-delay: 0.05s;
}

.delay-2 {
  animation-delay: 0.1s;
}

.delay-3 {
  animation-delay: 0.15s;
}

@keyframes card-rise {
  0% {
    opacity: 0;
    transform: translateY(24rpx) scale(0.98);
  }

  100% {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}
</style>

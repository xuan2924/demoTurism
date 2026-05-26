<script setup lang="ts">
import { computed, ref, shallowRef } from 'vue'
import { onShow } from '@dcloudio/uni-app'

import HomeActionMosaic from '../../components/home/HomeActionMosaic.vue'
import HomeAiDock from '../../components/home/HomeAiDock.vue'
import HomeHeroPanel from '../../components/home/HomeHeroPanel.vue'
import HomeHotRankingPreview from '../../components/home/HomeHotRankingPreview.vue'
import HomeRecommendationPreview from '../../components/home/HomeRecommendationPreview.vue'
import HomeTabBar from '../../components/home/HomeTabBar.vue'
import type {
  HomeActionMosaicItem,
  HomeHotPreviewItem,
  HomeRecommendationPreviewItem,
  RecommendationTagChip,
  HomeTabItem,
} from '../../components/home/home.types'
import { useHomeHotRanking } from '../../composables/useHomeHotRanking'
import { useHomeRecommendationRanking } from '../../composables/useHomeRecommendationRanking'
import { getCurrentUserFromStorage, type AuthUserInfo } from '../../utils/auth-api'
import { getCurrentPageUrl, openLoginPage } from '../../utils/auth-navigation'
import { getSpotImageUrl } from '../../utils/spot-api'

type NavigationMode = 'navigateTo' | 'switchTab'

interface RoutedActionItem extends HomeActionMosaicItem {
  pagePath: string
  mode: NavigationMode
}

interface RoutedTabItem extends HomeTabItem {
  pagePath: string
  mode: NavigationMode
}

const currentUser = ref<AuthUserInfo | null>(getCurrentUserFromStorage())
const currentHour = shallowRef(new Date().getHours())
const isRankingDragging = shallowRef(false)
const rankingDragStartX = shallowRef(0)
const rankingDragStartScrollLeft = shallowRef(0)

const actionItems: RoutedActionItem[] = [
  {
    key: 'nearby',
    eyebrow: 'NEARBY NOW',
    title: '附近',
    subtitle: '就近找点',
    badge: '实时',
    icon: '/static/icons/chip-nearby.svg',
    variant: 'ocean',
    pagePath: '/pages/discovery/nearby',
    mode: 'navigateTo',
  },
  {
    key: 'diary',
    eyebrow: 'DIARY SQUARE',
    title: '日记',
    subtitle: '找灵感',
    badge: '社区',
    icon: '/static/icons/chip-diary.svg',
    variant: 'forest',
    pagePath: '/pages/diary/index',
    mode: 'switchTab',
  },
  {
    key: 'food',
    eyebrow: 'FOOD RADAR',
    title: '美食',
    subtitle: '顺路开吃',
    badge: '热门',
    icon: '/static/icons/chip-food.svg',
    variant: 'sand',
    pagePath: '/pages/discovery/food',
    mode: 'navigateTo',
  },
]

const tabItems: RoutedTabItem[] = [
  {
    key: 'home',
    label: '首页',
    icon: '/static/icons/home.svg',
    activeIcon: '/static/icons/home-active.svg',
    pagePath: '/pages/index/index',
    mode: 'switchTab',
  },
  {
    key: 'nav',
    label: '导航',
    icon: '/static/icons/nav.svg',
    activeIcon: '/static/icons/nav-active.svg',
    pagePath: '/pages/navigation/outdoor',
    mode: 'switchTab',
  },
  {
    key: 'trip',
    label: '行程',
    icon: '/static/icons/trip.svg',
    activeIcon: '/static/icons/trip-active.svg',
    pagePath: '/pages/trip/index',
    mode: 'switchTab',
  },
  {
    key: 'diary',
    label: '发现',
    icon: '/static/icons/location.svg',
    activeIcon: '/static/icons/location-active.svg',
    pagePath: '/pages/diary/index',
    mode: 'switchTab',
  },
]

const {
  hotRankingItems,
  isLoading,
  errorMessage,
  formatRatingSummary,
  loadHotRanking,
} = useHomeHotRanking(4)

const {
  recommendationRankingItems,
  isLoading: recommendationLoading,
  errorMessage: recommendationErrorMessage,
  loadRecommendationRanking,
  resetRecommendationRanking,
} = useHomeRecommendationRanking(4, {
  autoLoad: false,
  onUnauthorized: () => {
    currentUser.value = getCurrentUserFromStorage()
  },
})

const displayName = computed(() => {
  const nickname = currentUser.value?.nickname?.trim()
  return nickname || '旅行者'
})

const greetingText = computed(() => `${displayName.value}，你好`)

const headlineText = computed(() => {
  if (currentHour.value < 12) {
    return '今天走条顺路好路线'
  }
  if (currentHour.value < 18) {
    return '下午去热闹又出片的地方'
  }
  return '今晚走条有氛围的路线'
})

const avatarText = computed(() => displayName.value.slice(0, 1).toUpperCase())
const currentUserTags = computed(() => new Set(currentUser.value?.tag ?? []))

const hotPreviewItems = computed<HomeHotPreviewItem[]>(() =>
  hotRankingItems.value.map((item, index) => ({
    id: item.id,
    rank: index + 1,
    name: item.name,
    description: item.description,
    metaText: formatRatingSummary(item),
    imageUrl: getSpotImageUrl(item.id),
  })),
)

const recommendationItems = computed<HomeRecommendationPreviewItem[]>(() =>
  recommendationRankingItems.value.map((item, index) => ({
    id: item.id,
    name: item.name,
    description: item.description,
    tags: item.tags.map<RecommendationTagChip>((tag) => ({
      label: tag,
      matched: currentUserTags.value.has(tag),
    })),
    initial: item.initial,
    imageUrl: getSpotImageUrl(item.id),
    badgeText: item.matchingTagCount > 0 ? `${item.matchingTagCount}项` : '热推',
    accent: index % 2 === 0 ? 'warm' : 'cool',
  })),
)

function refreshSessionState() {
  currentUser.value = getCurrentUserFromStorage()
  currentHour.value = new Date().getHours()
}

async function refreshRecommendationSection() {
  refreshSessionState()
  if (!currentUser.value) {
    resetRecommendationRanking()
    return
  }

  await loadRecommendationRanking()
  currentUser.value = getCurrentUserFromStorage()
}

function openRoute(pagePath: string, mode: NavigationMode) {
  if (mode === 'switchTab') {
    uni.switchTab({ url: pagePath })
    return
  }

  uni.navigateTo({ url: pagePath })
}

function handleAvatarClick() {
  if (currentUser.value) {
    uni.navigateTo({ url: '/pages/profile/index' })
    return
  }

  openLoginPage({
    redirectUrl: getCurrentPageUrl(),
    mode: 'navigateTo',
  })
}

function handleSearchClick() {
  uni.navigateTo({ url: '/pages/index/hot-ranking' })
}

function handleSecondaryAction() {
  uni.navigateTo({ url: '/pages/index/hot-ranking' })
}

function handleRecommendationViewMore() {
  uni.navigateTo({ url: '/pages/index/recommendation-ranking' })
}

function openSpotDetail(spotId: number) {
  uni.navigateTo({ url: `/pages/spot/detail?spotId=${spotId}` })
}

function retryRecommendationRanking() {
  void refreshRecommendationSection()
}

function handleActionSelect(key: string) {
  const target = actionItems.find((item) => item.key === key)
  if (!target) {
    return
  }

  openRoute(target.pagePath, target.mode)
}

function handleMainTabSelect(key: string) {
  const target = tabItems.find((item) => item.key === key)
  if (!target) {
    return
  }

  openRoute(target.pagePath, target.mode)
}

function handleSendClick() {
  uni.switchTab({ url: '/pages/navigation/outdoor' })
}

function getRankingScroller(event: MouseEvent | WheelEvent): HTMLElement | null {
  return event.currentTarget instanceof HTMLElement ? event.currentTarget : null
}

function handleRankingMouseDown(event: MouseEvent) {
  if (event.button !== 0) {
    return
  }

  const scroller = getRankingScroller(event)
  if (!scroller) {
    return
  }

  isRankingDragging.value = true
  rankingDragStartX.value = event.pageX
  rankingDragStartScrollLeft.value = scroller.scrollLeft
  event.preventDefault()
}

function handleRankingMouseMove(event: MouseEvent) {
  if (!isRankingDragging.value) {
    return
  }

  const scroller = getRankingScroller(event)
  if (!scroller) {
    return
  }

  const deltaX = event.pageX - rankingDragStartX.value
  scroller.scrollLeft = Math.max(0, rankingDragStartScrollLeft.value - deltaX)
  event.preventDefault()
}

function handleRankingWheel(event: WheelEvent) {
  const scroller = getRankingScroller(event)
  if (!scroller) {
    return
  }

  const delta = Math.abs(event.deltaX) > Math.abs(event.deltaY) ? event.deltaX : event.deltaY
  if (delta === 0) {
    return
  }

  scroller.scrollLeft += delta
  event.preventDefault()
}

function stopRankingMouseDrag() {
  isRankingDragging.value = false
}

onShow(() => {
  refreshSessionState()
  void refreshRecommendationSection()
})
</script>

<template>
  <view class="dashboard">
    <view class="dashboard-orb dashboard-orb-left"></view>
    <view class="dashboard-orb dashboard-orb-right"></view>

    <view class="dashboard-shell">
      <HomeHeroPanel
        :greeting="greetingText"
        :title="headlineText"
        :avatar-text="avatarText"
        @avatar-click="handleAvatarClick"
        @search-click="handleSearchClick"
      />

      <HomeActionMosaic
        :items="actionItems"
        @select="handleActionSelect"
      />

      <view class="dashboard-lower">
        <view
          class="ranking-carousel"
          :class="{ 'is-dragging': isRankingDragging }"
          @mousedown="handleRankingMouseDown"
          @mousemove="handleRankingMouseMove"
          @mouseup="stopRankingMouseDrag"
          @mouseleave="stopRankingMouseDrag"
          @wheel="handleRankingWheel"
        >
          <view class="ranking-track">
            <view class="ranking-slide">
              <HomeHotRankingPreview
                :items="hotPreviewItems"
                :loading="isLoading"
                :error-message="errorMessage"
                @retry="loadHotRanking"
                @view-more="handleSecondaryAction"
                @open-detail="openSpotDetail"
              />
            </view>

            <view v-if="currentUser" class="ranking-slide">
              <HomeRecommendationPreview
                :items="recommendationItems"
                :loading="recommendationLoading"
                :error-message="recommendationErrorMessage"
                @retry="retryRecommendationRanking"
                @view-more="handleRecommendationViewMore"
                @open-detail="openSpotDetail"
              />
            </view>
          </view>
        </view>

        <HomeAiDock
          @send-click="handleSendClick"
        />
      </view>
    </view>

    <HomeTabBar
      active-key="home"
      :items="tabItems"
      @select="handleMainTabSelect"
    />
  </view>
</template>

<style scoped>
:global(html),
:global(body),
:global(#app) {
  height: 100%;
  overflow: hidden;
}

:global(body) {
  margin: 0;
}

.dashboard {
  --home-ink: var(--app-text);
  --home-paper: var(--app-surface-strong);
  --home-muted: var(--app-text-muted);
  position: relative;
  height: 100vh;
  background: linear-gradient(180deg, var(--app-page-grad-top) 0%, var(--app-page-bg) 58%, var(--app-page-grad-bottom) 100%);
  overflow: hidden;
}

.dashboard-orb {
  display: none;
}

.dashboard-orb-left {
  top: 60rpx;
  left: -90rpx;
  width: 260rpx;
  height: 260rpx;
  background: rgba(116, 188, 255, 0.16);
}

.dashboard-orb-right {
  right: -90rpx;
  bottom: 180rpx;
  width: 320rpx;
  height: 320rpx;
  background: rgba(170, 222, 255, 0.18);
  animation-delay: -4s;
}

.dashboard-shell {
  position: relative;
  z-index: 1;
  height: 100vh;
  padding:
    calc(var(--status-bar-height) + 16rpx)
    22rpx
    calc(154rpx + env(safe-area-inset-bottom));
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  gap: 12rpx;
  box-sizing: border-box;
}

.dashboard-lower {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  gap: 10rpx;
}

.ranking-carousel {
  width: 100%;
  height: 800rpx;
  flex: 0 0 800rpx;
  white-space: nowrap;
  overflow-x: auto;
  overflow-y: hidden;
  -webkit-overflow-scrolling: touch;
  cursor: grab;
  user-select: none;
  touch-action: pan-x;
  scrollbar-width: none;
}

.ranking-carousel::-webkit-scrollbar {
  display: none;
}

.ranking-carousel.is-dragging {
  cursor: grabbing;
}

.ranking-track {
  display: inline-flex;
  align-items: flex-start;
  gap: 18rpx;
  height: 100%;
  padding-right: 96rpx;
  box-sizing: border-box;
}

.ranking-slide {
  width: 608rpx;
  height: 100%;
  flex: 0 0 608rpx;
  display: flex;
  align-items: flex-start;
  white-space: normal;
}

</style>

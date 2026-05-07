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
    label: '探索',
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
} = useHomeHotRanking(3)

const {
  recommendationRankingItems,
  isLoading: recommendationLoading,
  errorMessage: recommendationErrorMessage,
  loadRecommendationRanking,
  resetRecommendationRanking,
} = useHomeRecommendationRanking(3, {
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

  uni.navigateTo({ url: '/pages/login/index' })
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

function handleSendClick() {
  uni.switchTab({ url: '/pages/navigation/outdoor' })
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
        <HomeHotRankingPreview
          :items="hotPreviewItems"
          :loading="isLoading"
          :error-message="errorMessage"
          @retry="loadHotRanking"
          @view-more="handleSecondaryAction"
        />

        <HomeRecommendationPreview
          v-if="currentUser"
          :items="recommendationItems"
          :loading="recommendationLoading"
          :error-message="recommendationErrorMessage"
          @retry="retryRecommendationRanking"
          @view-more="handleRecommendationViewMore"
        />

        <HomeAiDock
          @send-click="handleSendClick"
        />
      </view>
    </view>

    <HomeTabBar
      active-key="home"
      :items="tabItems"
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
  --home-ink: #17365f;
  --home-paper: #ffffff;
  --home-muted: #7a8eaf;
  position: relative;
  height: 100vh;
  background: #f5f8fd;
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
  background: rgba(170, 222, 255, 0.24);
  animation-delay: -4s;
}

.dashboard-shell {
  position: relative;
  z-index: 1;
  height: 100vh;
  padding:
    calc(var(--status-bar-height) + 14rpx)
    18rpx
    calc(148rpx + env(safe-area-inset-bottom));
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  gap: 10rpx;
  box-sizing: border-box;
}

.dashboard-lower {
  display: flex;
  flex-direction: column;
  gap: 10rpx;
}

</style>

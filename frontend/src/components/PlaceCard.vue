<template>
  <div class="place-card group" @click="handleClick">
    <!-- 图片直接展示，无容器感 -->
    <div class="place-image relative aspect-[4/5] overflow-hidden rounded-sm">
      <img 
        v-if="place.image_url" 
        :src="place.image_url" 
        :alt="place.name"
        class="w-full h-full object-cover transition-transform duration-300 group-hover:scale-105"
        @error="handleImageError"
      />
      <div v-else class="placeholder-image absolute inset-0 bg-gray-100 flex items-center justify-center">
        <el-icon class="text-gray-400 text-4xl"><Picture /></el-icon>
      </div>
      
      <!-- 邮票样式的类型标签 -->
      <div class="absolute top-2 left-2">
        <span 
          class="px-2 py-0.5 border border-gray-300 text-xs text-gray-500"
        >
          {{ getTypeText(place.type) }}
        </span>
      </div>
      
      <!-- Hover时显示的操作按钮 -->
      <div class="absolute top-2 right-2 flex gap-1 opacity-0 group-hover:opacity-100 transition-all duration-200 translate-y-2 group-hover:translate-y-0">
        <button 
          class="p-1.5 bg-white/80 backdrop-blur-sm border border-gray-200 rounded text-gray-600 hover:text-accent-sage hover:border-accent-sage transition-colors" 
          @click.stop="toggleFavorite"
        >
          <el-icon :size="14" :class="{ 'text-yellow-500': isFavorite }">
            <Star />
          </el-icon>
        </button>
        <button 
          class="p-1.5 bg-white/80 backdrop-blur-sm border border-gray-200 rounded text-gray-600 hover:text-accent-sage hover:border-accent-sage transition-colors" 
          @click.stop="sharePlace"
        >
          <el-icon :size="14"><Share /></el-icon>
        </button>
      </div>
    </div>

    <!-- 内容区域紧贴图片 -->
    <div class="place-content mt-3">
      <div class="flex justify-between items-start mb-2">
        <h4 class="place-title text-lg font-semibold text-text-primary leading-tight flex-1 mr-2">{{ place.name }}</h4>
      </div>

      <div class="place-category mb-2">
        <span class="px-2 py-0.5 border border-gray-300 text-xs text-gray-500">{{ place.category }}</span>
      </div>

      <div class="place-rating flex items-center gap-2 mb-3">
        <div class="flex items-center">
          <el-rate 
            v-model="displayRating" 
            disabled 
            show-score 
            text-color="#ff9900"
            score-template="{value}"
            size="small"
          />
        </div>
        <span class="text-xs text-text-tertiary">({{ place.rating_count || 0 }})</span>
      </div>

      <div class="place-description mb-3">
        <p v-if="place.description" class="text-text-secondary leading-relaxed line-clamp-2 text-sm">{{ place.description }}</p>
        <p v-else class="text-text-tertiary italic text-sm">暂无描述</p>
      </div>

      <div class="place-tags mb-3" v-if="place.tags && place.tags.length > 0">
        <span 
          v-for="tag in place.tags.slice(0, 3)" 
          :key="tag"
          class="inline-block px-2 py-0.5 border border-gray-300 text-xs text-gray-500 mr-1 mb-1"
        >
          {{ tag }}
        </span>
        <span v-if="place.tags.length > 3" class="text-xs text-text-tertiary">
          +{{ place.tags.length - 3 }}
        </span>
      </div>

      <div class="place-stats flex gap-4 mb-3">
        <div class="stat-item flex items-center gap-1 text-xs text-text-tertiary">
          <el-icon class="text-sm"><View /></el-icon>
          <span>{{ formatNumber(place.heat || 0) }}</span>
        </div>
        <div class="stat-item flex items-center gap-1 text-xs text-text-tertiary" v-if="place.distance">
          <el-icon class="text-sm"><Location /></el-icon>
          <span>{{ formatDistance(place.distance) }}</span>
        </div>
      </div>

      <!-- Hover时显示的底部操作按钮 -->
      <div class="place-footer flex gap-2 opacity-0 group-hover:opacity-100 transition-all duration-200 translate-y-2 group-hover:translate-y-0">
        <button 
          class="flex-1 px-3 py-1.5 text-xs border border-gray-300 text-gray-600 hover:border-accent-sage hover:text-accent-sage transition-colors" 
          @click.stop="selectAsStart"
        >
          设为起点
        </button>
        <button 
          class="flex-1 px-3 py-1.5 text-xs border border-gray-300 text-gray-600 hover:border-accent-sage hover:text-accent-sage transition-colors" 
          @click.stop="selectAsEnd"
        >
          设为终点
        </button>
        <button 
          class="flex-1 px-3 py-1.5 text-xs bg-accent-sage text-white hover:bg-accent-sage/90 transition-colors" 
          @click.stop="viewDetails"
        >
          详情
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { Picture, Star, Share, View, Location } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const props = defineProps({
  place: {
    type: Object,
    required: true
  },
  showActions: {
    type: Boolean,
    default: true
  },
  compact: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['click', 'selectStart', 'selectEnd', 'favorite', 'share'])

const router = useRouter()
const isFavorite = ref(false)

const displayRating = computed(() => {
  return props.place.rating || 0
})

const handleClick = () => {
  emit('click', props.place)
}

const handleImageError = (e) => {
  e.target.style.display = 'none'
  e.target.nextElementSibling.style.display = 'flex'
}

const toggleFavorite = () => {
  isFavorite.value = !isFavorite.value
  emit('favorite', props.place, isFavorite.value)
  
  const message = isFavorite.value ? '已添加到收藏' : '已取消收藏'
  ElMessage.success(message)
}

const sharePlace = async () => {
  try {
    const shareUrl = `${window.location.origin}/place/${props.place.id}`
    await navigator.clipboard.writeText(shareUrl)
    ElMessage.success('分享链接已复制到剪贴板')
    emit('share', props.place)
  } catch (error) {
    ElMessage.error('分享失败')
  }
}

const selectAsStart = () => {
  emit('selectStart', props.place)
  ElMessage.success(`已设置 ${props.place.name} 为起点`)
}

const selectAsEnd = () => {
  emit('selectEnd', props.place)
  ElMessage.success(`已设置 ${props.place.name} 为终点`)
}

const viewDetails = () => {
  router.push(`/place/${props.place.id}`)
}

const getTypeTagType = (type) => {
  const typeMap = {
    scenic: 'primary',
    building: 'success',
    facility: 'warning',
    junction: 'info'
  }
  return typeMap[type] || 'info'
}

const getTypeText = (type) => {
  const typeMap = {
    scenic: '景点',
    building: '建筑',
    facility: '设施',
    junction: '路口'
  }
  return typeMap[type] || type
}

const formatNumber = (num) => {
  if (num >= 10000) {
    return `${(num / 10000).toFixed(1)}w`
  } else if (num >= 1000) {
    return `${(num / 1000).toFixed(1)}k`
  }
  return num.toString()
}

const formatDistance = (distance) => {
  if (distance < 1000) {
    return `${Math.round(distance)}m`
  } else {
    return `${(distance / 1000).toFixed(1)}km`
  }
}
</script>

<style lang="scss" scoped>
// 直接在这里定义需要的变量，避免路径问题
:root {
  --bg-editorial-primary: #F9F7F2;
  --bg-editorial-card: #FFFFFF;
  --text-primary: #222222;
  --text-secondary: #666666;
  --text-tertiary: #999999;
  --accent-sage: #8E9775;
  --border-light: #E0E0E0;
}

// 移除所有容器样式，图片直接展示
.place-card {
  /* 无背景色、无阴影、无圆角容器 */
  /* 图片直接展示，内容紧贴 */
  
  .place-image {
    .placeholder-image {
      position: absolute;
      inset: 0;
      background-color: rgb(243 244 246);
      display: flex;
      align-items: center;
      justify-content: center;
    }
  }

  .place-content {
    /* 移除padding，内容紧贴图片 */
  }
}

// 特色卡片样式（第一个卡片）
.place-card.featured {
  .place-image {
    border-radius: 0.5rem;
  }
  
  .place-title {
    font-size: 1.25rem;
  }
  
  .place-description {
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }
}

// 紧凑模式的覆盖
.place-card.compact {
  .place-image {
    height: 7.5rem; /* 120px = 7.5rem (16px base) */
  }

  .place-content {
    padding: 1rem;
  }

  .place-title {
    font-size: 0.875rem; /* 14px = 0.875rem (16px base) */
  }

  .place-description {
    display: none;
  }

  .place-footer {
    .btn {
      font-size: 0.75rem; /* 12px = 0.75rem (16px base) */
      padding: 0.5rem; /* 8px = 0.5rem (16px base) */
    }
  }
}
</style>

<template>
  <div class="place-card" @click="handleClick">
    <div class="place-image">
      <img 
        v-if="place.image_url" 
        :src="place.image_url" 
        :alt="place.name"
        @error="handleImageError"
      />
      <div v-else class="placeholder-image">
        <el-icon><Picture /></el-icon>
      </div>
      
      <!-- 景点类型标签 -->
      <el-tag 
        :type="getTypeTagType(place.type)" 
        size="small" 
        class="place-type-tag"
      >
        {{ getTypeText(place.type) }}
      </el-tag>
    </div>

    <div class="place-content">
      <div class="place-header">
        <h4 class="place-title">{{ place.name }}</h4>
        <div class="place-actions">
          <el-button 
            size="small" 
            text 
            @click.stop="toggleFavorite"
          >
            <el-icon :class="{ 'is-favorite': isFavorite }">
              <Star />
            </el-icon>
          </el-button>
          <el-button 
            size="small" 
            text 
            @click.stop="sharePlace"
          >
            <el-icon><Share /></el-icon>
          </el-button>
        </div>
      </div>

      <div class="place-category">
        <el-tag size="small" type="info">{{ place.category }}</el-tag>
      </div>

      <div class="place-rating">
        <el-rate 
          v-model="displayRating" 
          disabled 
          show-score 
          text-color="#ff9900"
          score-template="{value}"
          size="small"
        />
        <span class="rating-count">({{ place.rating_count || 0 }})</span>
      </div>

      <div class="place-description">
        <p v-if="place.description">{{ place.description }}</p>
        <p v-else class="no-description">暂无描述</p>
      </div>

      <div class="place-tags" v-if="place.tags && place.tags.length > 0">
        <el-tag 
          v-for="tag in place.tags.slice(0, 3)" 
          :key="tag"
          size="small"
          class="place-tag"
        >
          {{ tag }}
        </el-tag>
        <span v-if="place.tags.length > 3" class="more-tags">
          +{{ place.tags.length - 3 }}
        </span>
      </div>

      <div class="place-stats">
        <div class="stat-item">
          <el-icon><View /></el-icon>
          <span>{{ formatNumber(place.heat || 0) }}</span>
        </div>
        <div class="stat-item" v-if="place.distance">
          <el-icon><Location /></el-icon>
          <span>{{ formatDistance(place.distance) }}</span>
        </div>
      </div>

      <div class="place-footer">
        <el-button 
          size="small" 
          type="primary" 
          @click.stop="selectAsStart"
        >
          设为起点
        </el-button>
        <el-button 
          size="small" 
          @click.stop="selectAsEnd"
        >
          设为终点
        </el-button>
        <el-button 
          size="small" 
          @click.stop="viewDetails"
        >
          详情
        </el-button>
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
.place-card {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  overflow: hidden;
  background: white;
  transition: all 0.3s ease;
  cursor: pointer;

  &:hover {
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    transform: translateY(-2px);
  }

  .place-image {
    position: relative;
    height: 200px;
    overflow: hidden;

    img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      transition: transform 0.3s ease;
    }

    .placeholder-image {
      width: 100%;
      height: 100%;
      background: #f5f7fa;
      display: none;
      align-items: center;
      justify-content: center;
      color: #c0c4cc;
      font-size: 48px;
    }

    .place-type-tag {
      position: absolute;
      top: 8px;
      left: 8px;
    }

    &:hover img {
      transform: scale(1.05);
    }
  }

  .place-content {
    padding: 16px;
  }

  .place-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 8px;

    .place-title {
      margin: 0;
      font-size: 16px;
      font-weight: 600;
      color: #303133;
      line-height: 1.4;
      flex: 1;
      margin-right: 8px;
    }

    .place-actions {
      display: flex;
      gap: 4px;

      .el-icon {
        font-size: 16px;
        color: #909399;
        transition: color 0.3s ease;

        &:hover {
          color: #409EFF;
        }

        &.is-favorite {
          color: #F7BA2A;
        }
      }
    }
  }

  .place-category {
    margin-bottom: 8px;
  }

  .place-rating {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 12px;

    .rating-count {
      font-size: 12px;
      color: #909399;
    }
  }

  .place-description {
    margin-bottom: 12px;

    p {
      margin: 0;
      color: #606266;
      font-size: 14px;
      line-height: 1.5;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }

    .no-description {
      color: #c0c4cc;
      font-style: italic;
    }
  }

  .place-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
    margin-bottom: 12px;

    .place-tag {
      font-size: 11px;
    }

    .more-tags {
      font-size: 12px;
      color: #909399;
      align-self: center;
    }
  }

  .place-stats {
    display: flex;
    gap: 16px;
    margin-bottom: 12px;

    .stat-item {
      display: flex;
      align-items: center;
      gap: 4px;
      font-size: 12px;
      color: #909399;

      .el-icon {
        font-size: 14px;
      }
    }
  }

  .place-footer {
    display: flex;
    gap: 8px;
    justify-content: space-between;

    .el-button {
      flex: 1;
      font-size: 12px;
    }
  }
}

// 紧凑模式
.place-card.compact {
  .place-image {
    height: 120px;
  }

  .place-content {
    padding: 12px;
  }

  .place-title {
    font-size: 14px;
  }

  .place-description {
    display: none;
  }

  .place-footer {
    .el-button {
      font-size: 11px;
      padding: 4px 8px;
    }
  }
}
</style>

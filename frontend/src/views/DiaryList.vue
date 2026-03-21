<template>
  <div class="diary-list-page">
    <div class="page-header">
      <div class="header-content">
        <h1>日记广场</h1>
        <p>分享旅行故事，记录美好时光</p>
      </div>
      
      <div class="header-actions">
        <el-button type="primary" @click="createDiary">
          <el-icon><Plus /></el-icon>
          写日记
        </el-button>
      </div>
    </div>

    <div class="diary-content">
      <!-- 搜索和筛选 -->
      <div class="diary-filters">
        <div class="search-bar">
          <el-input
            v-model="searchQuery"
            placeholder="搜索日记标题、内容..."
            @input="handleSearch"
            clearable
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </div>

        <div class="filter-options">
          <el-select
            v-model="sortBy"
            placeholder="排序方式"
            @change="loadDiaries"
          >
            <el-option label="最新发布" value="latest" />
            <el-option label="最多浏览" value="views" />
            <el-option label="评分最高" value="rating" />
          </el-select>

          <el-select
            v-model="timeFilter"
            placeholder="时间范围"
            @change="loadDiaries"
          >
            <el-option label="全部" value="all" />
            <el-option label="今天" value="today" />
            <el-option label="本周" value="week" />
            <el-option label="本月" value="month" />
          </el-select>

          <el-button @click="showAdvancedSearch = !showAdvancedSearch">
            高级筛选
            <el-icon><Filter /></el-icon>
          </el-button>
        </div>

        <!-- 高级筛选 -->
        <div v-if="showAdvancedSearch" class="advanced-filters">
          <el-row :gutter="16">
            <el-col :span="8">
              <el-select
                v-model="filterPlace"
                placeholder="筛选地点"
                clearable
                @change="loadDiaries"
              >
                <el-option
                  v-for="place in places"
                  :key="place.id"
                  :label="place.name"
                  :value="place.id"
                />
              </el-select>
            </el-col>
            <el-col :span="8">
              <el-select
                v-model="filterTags"
                placeholder="筛选标签"
                multiple
                collapse-tags
                @change="loadDiaries"
              >
                <el-option
                  v-for="tag in popularTags"
                  :key="tag"
                  :label="tag"
                  :value="tag"
                />
              </el-select>
            </el-col>
            <el-col :span="8">
              <el-button @click="resetFilters">重置筛选</el-button>
            </el-col>
          </el-row>
        </div>
      </div>

      <!-- 日记列表 -->
      <div class="diary-list" v-loading="loading">
        <div
          v-for="diary in diaries"
          :key="diary.id"
          class="diary-item"
          @click="viewDiary(diary)"
        >
          <div class="diary-cover">
            <img
              v-if="diary.media_urls?.[0]"
              :src="diary.media_urls[0]"
              :alt="diary.title"
              @error="handleImageError"
            />
            <div v-else class="no-cover">
              <el-icon><Document /></el-icon>
            </div>
            
            <!-- 收藏按钮 -->
            <div class="diary-favorite" @click.stop="toggleFavorite(diary)">
              <el-icon :class="{ 'is-favorite': diary.is_favorite }">
                <Star />
              </el-icon>
            </div>
          </div>

          <div class="diary-info">
            <div class="diary-header">
              <h3 class="diary-title">{{ diary.title }}</h3>
              <div class="diary-meta">
                <span class="author">
                  <el-avatar :size="24" :src="diary.author?.avatar">
                    {{ diary.author?.username?.charAt(0) }}
                  </el-avatar>
                  {{ diary.author?.username }}
                </span>
                <span class="place" v-if="diary.place">
                  <el-icon><Location /></el-icon>
                  {{ diary.place.name }}
                </span>
                <span class="date">{{ formatDate(diary.created_at) }}</span>
              </div>
            </div>

            <div class="diary-excerpt">
              {{ diary.content?.replace(/<[^>]*>/g, '').substring(0, 200) }}...
            </div>

            <div class="diary-tags" v-if="diary.tags?.length">
              <el-tag
                v-for="tag in diary.tags.slice(0, 3)"
                :key="tag"
                size="small"
                @click.stop="searchByTag(tag)"
              >
                {{ tag }}
              </el-tag>
              <span v-if="diary.tags.length > 3" class="more-tags">
                +{{ diary.tags.length - 3 }}
              </span>
            </div>

            <div class="diary-stats">
              <div class="stat-item">
                <el-icon><View /></el-icon>
                <span>{{ formatNumber(diary.views) }}</span>
              </div>
              <div class="stat-item">
                <el-icon><Star /></el-icon>
                <span>{{ diary.rating?.toFixed(1) || '0.0' }}</span>
              </div>
              <div class="stat-item">
                <el-icon><ChatDotRound /></el-icon>
                <span>{{ diary.comment_count || 0 }}</span>
              </div>
              <div class="stat-item">
                <el-icon><LikeIcon /></el-icon>
                <span>{{ diary.like_count || 0 }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 空状态 -->
        <el-empty
          v-if="!loading && diaries.length === 0"
          description="暂无日记"
        >
          <el-button type="primary" @click="createDiary">
            写第一篇日记
          </el-button>
        </el-empty>
      </div>

      <!-- 分页 -->
      <div class="pagination-wrapper" v-if="total > 0">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import {
  Plus, Search, Filter, Document, Star, Location,
  View, ChatDotRound, Star as LikeIcon
} from '@element-plus/icons-vue'
import { diaryApi } from '@/api/diary'
import { placesApi } from '@/api/places'
import { ElMessage } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()

// 响应式数据
const loading = ref(false)
const diaries = ref([])
const places = ref([])
const popularTags = ref([])

// 搜索和筛选
const searchQuery = ref('')
const sortBy = ref('latest')
const timeFilter = ref('all')
const filterPlace = ref('')
const filterTags = ref([])
const showAdvancedSearch = ref(false)

// 分页
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)

// 计算属性
const isLoggedIn = computed(() => userStore.isLoggedIn)

// 方法
const createDiary = () => {
  if (!isLoggedIn.value) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }
  router.push('/diary/create')
}

const viewDiary = (diary) => {
  router.push(`/diary/${diary.id}`)
}

const handleSearch = () => {
  currentPage.value = 1
  loadDiaries()
}

const searchByTag = (tag) => {
  searchQuery.value = tag
  handleSearch()
}

const resetFilters = () => {
  searchQuery.value = ''
  sortBy.value = 'latest'
  timeFilter.value = 'all'
  filterPlace.value = ''
  filterTags.value = []
  currentPage.value = 1
  loadDiaries()
}

const handleSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
  loadDiaries()
}

const handleCurrentChange = (page) => {
  currentPage.value = page
  loadDiaries()
}

const toggleFavorite = async (diary) => {
  if (!isLoggedIn.value) {
    ElMessage.warning('请先登录')
    return
  }

  try {
    if (diary.is_favorite) {
      await diaryApi.unfavorite(diary.id)
      diary.is_favorite = false
      ElMessage.success('已取消收藏')
    } else {
      await diaryApi.favorite(diary.id)
      diary.is_favorite = true
      ElMessage.success('收藏成功')
    }
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const handleImageError = (e) => {
  e.target.style.display = 'none'
  e.target.nextElementSibling.style.display = 'flex'
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  const now = new Date()
  const diff = now - date
  
  if (diff < 24 * 60 * 60 * 1000) {
    return '今天'
  } else if (diff < 7 * 24 * 60 * 60 * 1000) {
    return `${Math.floor(diff / (24 * 60 * 60 * 1000))}天前`
  } else {
    return date.toLocaleDateString('zh-CN')
  }
}

const formatNumber = (num) => {
  if (num >= 10000) {
    return `${(num / 10000).toFixed(1)}w`
  } else if (num >= 1000) {
    return `${(num / 1000).toFixed(1)}k`
  }
  return num.toString()
}

// 数据加载
const loadDiaries = async () => {
  try {
    loading.value = true
    
    const params = {
      page: currentPage.value,
      page_size: pageSize.value,
      sort: sortBy.value,
      time_filter: timeFilter.value
    }

    if (searchQuery.value) {
      params.q = searchQuery.value
    }

    if (filterPlace.value) {
      params.place_id = filterPlace.value
    }

    if (filterTags.value.length > 0) {
      params.tags = filterTags.value.join(',')
    }

    const response = await diaryApi.getList(params)
    diaries.value = response.data?.list || []
    total.value = response.data?.total || 0
  } catch (error) {
    console.error('加载日记失败:', error)
    ElMessage.error('加载日记失败')
  } finally {
    loading.value = false
  }
}

const loadPlaces = async () => {
  try {
    const response = await placesApi.getList({ limit: 100 })
    places.value = response.data || []
  } catch (error) {
    console.error('加载地点失败:', error)
  }
}

const loadPopularTags = async () => {
  try {
    // 这里应该有获取热门标签的API
    // 暂时使用模拟数据
    popularTags.value = [
      '美食', '风景', '文化', '历史', '摄影', 
      '徒步', '亲子', '浪漫', '冒险', '休闲'
    ]
  } catch (error) {
    console.error('加载标签失败:', error)
  }
}

// 监听路由查询参数
watch(() => router.currentRoute.value.query, (query) => {
  if (query.mine === 'true') {
    // 显示我的日记
    loadMyDiaries()
  } else {
    loadDiaries()
  }
}, { immediate: true })

const loadMyDiaries = async () => {
  try {
    loading.value = true
    
    const params = {
      page: currentPage.value,
      page_size: pageSize.value,
      mine: true
    }

    const response = await diaryApi.getMyDiaries(params)
    diaries.value = response.data?.list || []
    total.value = response.data?.total || 0
  } catch (error) {
    console.error('加载我的日记失败:', error)
    ElMessage.error('加载日记失败')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadDiaries()
  loadPlaces()
  loadPopularTags()
})
</script>

<style lang="scss" scoped>
.diary-list-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 32px;

  .header-content {
    h1 {
      margin: 0 0 8px 0;
      font-size: 32px;
      color: #303133;
    }

    p {
      margin: 0;
      color: #606266;
      font-size: 16px;
    }
  }
}

.diary-content {
  .diary-filters {
    background: white;
    padding: 20px;
    border-radius: 8px;
    margin-bottom: 24px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);

    .search-bar {
      margin-bottom: 16px;

      .el-input {
        max-width: 400px;
      }
    }

    .filter-options {
      display: flex;
      gap: 12px;
      align-items: center;
      flex-wrap: wrap;

      .el-select {
        width: 150px;
      }
    }

    .advanced-filters {
      margin-top: 16px;
      padding-top: 16px;
      border-top: 1px solid #f0f0f0;
    }
  }

  .diary-list {
    .diary-item {
      display: flex;
      gap: 20px;
      background: white;
      border-radius: 8px;
      padding: 20px;
      margin-bottom: 16px;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
      cursor: pointer;
      transition: all 0.3s;

      &:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
      }

      .diary-cover {
        position: relative;
        width: 200px;
        height: 150px;
        border-radius: 6px;
        overflow: hidden;
        flex-shrink: 0;

        img {
          width: 100%;
          height: 100%;
          object-fit: cover;
          transition: transform 0.3s;

          &:hover {
            transform: scale(1.05);
          }
        }

        .no-cover {
          width: 100%;
          height: 100%;
          background: #f5f7fa;
          display: none;
          align-items: center;
          justify-content: center;
          color: #c0c4cc;
          font-size: 32px;
        }

        .diary-favorite {
          position: absolute;
          top: 8px;
          right: 8px;
          background: rgba(255, 255, 255, 0.9);
          border-radius: 50%;
          width: 32px;
          height: 32px;
          display: flex;
          align-items: center;
          justify-content: center;
          cursor: pointer;
          transition: all 0.3s;

          &:hover {
            background: white;
            transform: scale(1.1);
          }

          .el-icon {
            font-size: 16px;
            color: #909399;
            transition: color 0.3s;

            &.is-favorite {
              color: #F7BA2A;
            }
          }
        }
      }

      .diary-info {
        flex: 1;
        display: flex;
        flex-direction: column;
        min-width: 0;

        .diary-header {
          margin-bottom: 12px;

          .diary-title {
            margin: 0 0 8px 0;
            font-size: 20px;
            color: #303133;
            line-height: 1.4;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
          }

          .diary-meta {
            display: flex;
            gap: 16px;
            align-items: center;
            font-size: 14px;
            color: #909399;

            .author {
              display: flex;
              align-items: center;
              gap: 6px;
            }

            .place {
              display: flex;
              align-items: center;
              gap: 4px;
            }
          }
        }

        .diary-excerpt {
          color: #606266;
          line-height: 1.6;
          margin-bottom: 12px;
          flex: 1;
          display: -webkit-box;
          -webkit-line-clamp: 3;
          -webkit-box-orient: vertical;
          overflow: hidden;
        }

        .diary-tags {
          display: flex;
          gap: 8px;
          margin-bottom: 12px;
          flex-wrap: wrap;

          .el-tag {
            cursor: pointer;
          }

          .more-tags {
            font-size: 12px;
            color: #909399;
            align-self: center;
          }
        }

        .diary-stats {
          display: flex;
          gap: 20px;

          .stat-item {
            display: flex;
            align-items: center;
            gap: 4px;
            font-size: 14px;
            color: #909399;

            .el-icon {
              font-size: 16px;
            }
          }
        }
      }
    }
  }

  .pagination-wrapper {
    display: flex;
    justify-content: center;
    margin-top: 32px;
  }
}

// 响应式设计
@media (max-width: 768px) {
  .diary-list-page {
    padding: 16px;
  }

  .page-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;

    .header-content h1 {
      font-size: 24px;
    }
  }

  .diary-item {
    flex-direction: column;

    .diary-cover {
      width: 100%;
      height: 200px;
    }

    .diary-meta {
      flex-direction: column;
      align-items: flex-start;
      gap: 8px;
    }

    .diary-stats {
      gap: 16px;
    }
  }

  .filter-options {
    .el-select {
      width: 100%;
    }
  }
}
</style>

<template>
  <div class="diary-detail-page">
    <div class="detail-container">
      <!-- 返回按钮 -->
      <div class="back-nav">
        <el-button @click="goBack">
          <el-icon>
            <ArrowLeft/>
          </el-icon>
          返回
        </el-button>
      </div>

      <div class="detail-content" v-loading="loading">
        <!-- 日记头部 -->
        <header class="diary-header">
          <h1 class="diary-title">{{ diary.title }}</h1>

          <div class="diary-meta">
            <div class="author-info">
              <el-avatar :size="40" :src="diary.author?.avatar">
                {{ diary.author?.username?.charAt(0) }}
              </el-avatar>
              <div class="author-details">
                <span class="author-name">{{ diary.author?.username }}</span>
                <span class="publish-time">{{ formatDate(diary.created_at) }}</span>
              </div>
            </div>

            <div class="diary-actions">
              <el-button
                  v-if="isAuthor"
                  type="primary"
                  @click="editDiary"
              >
                <el-icon>
                  <Edit/>
                </el-icon>
                编辑
              </el-button>

              <el-dropdown @command="handleMoreAction">
                <el-button>
                  <el-icon>
                    <More/>
                  </el-icon>
                </el-button>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="share">分享</el-dropdown-item>
                    <el-dropdown-item command="report">举报</el-dropdown-item>
                    <el-dropdown-item
                        v-if="isAuthor"
                        command="delete"
                        divided
                    >
                      删除
                    </el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
          </div>

          <div class="diary-tags" v-if="diary.tags?.length">
            <el-tag
                v-for="tag in diary.tags"
                :key="tag"
                @click="searchByTag(tag)"
            >
              {{ tag }}
            </el-tag>
          </div>
        </header>

        <!-- 日记内容 -->
        <main class="diary-body">
          <div class="diary-content" v-html="diary.content"></div>

          <!-- 媒体内容 -->
          <div v-if="diary.media_urls?.length" class="diary-media">
            <el-image
                v-for="(url, index) in diary.media_urls"
                :key="index"
                :src="url"
                :preview-src-list="diary.media_urls"
                fit="cover"
                class="media-image"
            />
          </div>
          <!-- 关联地点 -->
          <div v-if="diary.place" class="diary-place">
            <h3>
              <el-icon>
                <Location/>
              </el-icon>
              关联地点
            </h3>
            <div class="place-card" @click="viewPlace">
              <img
                  :src="diary.place.image_url || '/placeholder-place.jpg'"
                  :alt="diary.place.name"
              />
              <div class="place-info">
                <h4>{{ diary.place.name }}</h4>
                <p>{{ diary.place.category }}</p>
                <div class="place-rating">
                  <el-rate
                      v-model="diary.place.rating"
                      disabled
                      size="small"
                  />
                </div>
              </div>
            </div>
          </div>
        </main>

        <!-- 互动区域 -->
        <section class="diary-interaction">
          <div class="interaction-stats">
            <div class="stat-item">
              <el-icon>
                <View/>
              </el-icon>
              <span>{{ formatNumber(diary.views || 0) }}</span>
            </div>
            <div class="stat-item">
              <el-icon>
                <LikeIcon/>
              </el-icon>
              <span>{{ diary.like_count || 0 }}</span>
            </div>
            <div class="stat-item">
              <el-icon>
                <ChatDotRound/>
              </el-icon>
              <span>{{ diary.comment_count || 0 }}</span>
            </div>
          </div>

          <div class="interaction-actions">
            <el-button
                :type="diary.is_liked ? 'primary' : 'default'"
                @click="toggleLike"
            >
              <el-icon>
                <LikeIcon/>
              </el-icon>
              {{ diary.is_liked ? '已点赞' : '点赞' }}
            </el-button>

            <el-button
                :type="diary.is_favorite ? 'warning' : 'default'"
                @click="toggleFavorite"
            >
              <el-icon>
                <Star/>
              </el-icon>
              {{ diary.is_favorite ? '已收藏' : '收藏' }}
            </el-button>

            <el-button @click="shareDiary">
              <el-icon>
                <Share/>
              </el-icon>
              分享
            </el-button>
          </div>
        </section>

        <!-- 评分区域 -->
        <section class="diary-rating" v-if="!isAuthor">
          <h3>为这篇日记评分</h3>
          <div class="rating-section">
            <el-rate
                v-model="userRating"
                :colors="['#F7BA2A', '#F7BA2A', '#F7BA2A']"
                @change="submitRating"
            />
            <span class="rating-text">{{ getRatingText(userRating) }}</span>
          </div>
        </section>

        <!-- 评论区 -->
        <section class="diary-comments">
          <h3>评论 ({{ diary.comment_count || 0 }})</h3>

          <!-- 发表评论 -->
          <div class="comment-form" v-if="isLoggedIn">
            <el-input
                v-model="commentContent"
                type="textarea"
                :rows="3"
                placeholder="写下你的评论..."
                maxlength="500"
                show-word-limit
            />
            <el-button
                type="primary"
                :loading="commentLoading"
                @click="submitComment"
            >
              发表评论
            </el-button>
          </div>

          <div v-else class="login-prompt">
            <p>登录后才能发表评论</p>
            <el-button @click="$router.push('/login')">立即登录</el-button>
          </div>

          <!-- 评论列表 -->
          <div class="comment-list" v-if="comments.length > 0">
            <div
                v-for="comment in comments"
                :key="comment.id"
                class="comment-item"
            >
              <el-avatar :size="32" :src="comment.author?.avatar">
                {{ comment.author?.username?.charAt(0) }}
              </el-avatar>
              <div class="comment-content">
                <div class="comment-header">
                  <span class="comment-author">{{ comment.author?.username }}</span>
                  <span class="comment-time">{{ formatDate(comment.created_at) }}</span>
                </div>
                <p class="comment-text">{{ comment.content }}</p>
                <div class="comment-actions">
                  <el-button
                      size="small"
                      text
                      @click="replyComment(comment)"
                  >
                    回复
                  </el-button>
                  <el-button
                      size="small"
                      text
                      @click="likeComment(comment)"
                  >
                    <el-icon>
                      <LikeIcon/>
                    </el-icon>
                    {{ comment.like_count || 0 }}
                  </el-button>
                </div>
              </div>
            </div>
          </div>

          <el-empty
              v-else-if="!loading"
              description="暂无评论"
              :image-size="100"
          />
        </section>
      </div>
    </div>
  </div>
</template>

<script setup>
import {ref, computed, onMounted} from 'vue'
import {useRoute, useRouter} from 'vue-router'
import {useUserStore} from '@/stores/user'
import {
  ArrowLeft, Edit, More, Location, View, Star as LikeIcon,
  ChatDotRound, Star, Share
} from '@element-plus/icons-vue'
import {diaryApi} from '@/api/diary'
import {ElMessage, ElMessageBox} from 'element-plus'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

// 响应式数据
const loading = ref(false)
const commentLoading = ref(false)
const diary = ref({})
const comments = ref([])
const commentContent = ref('')
const userRating = ref(0)

// 计算属性
const isLoggedIn = computed(() => userStore.isLoggedIn)
const isAuthor = computed(() => {
  return userStore.userInfo?.id === diary.value.author?.id
})

// 方法
const goBack = () => {
  router.go(-1)
}

const loadDiaryDetail = async () => {
  try {
    loading.value = true
    const response = await diaryApi.getDetail(route.params.id)
    diary.value = response.data

    // 加载评论
    await loadComments()
  } catch (error) {
    console.error('加载日记详情失败:', error)
    ElMessage.error('加载日记详情失败')
    router.push('/diary')
  } finally {
    loading.value = false
  }
}

const loadComments = async () => {
  try {
    const response = await diaryApi.getComments(route.params.id)
    comments.value = response.data || []
  } catch (error) {
    console.error('加载评论失败:', error)
  }
}

const editDiary = () => {
  router.push(`/diary/edit/${diary.value.id}`)
}

const handleMoreAction = async (command) => {
  switch (command) {
    case 'share':
      shareDiary()
      break
    case 'report':
      reportDiary()
      break
    case 'delete':
      await deleteDiary()
      break
  }
}

const shareDiary = async () => {
  try {
    const shareUrl = `${window.location.origin}/diary/${diary.value.id}`
    await navigator.clipboard.writeText(shareUrl)
    ElMessage.success('分享链接已复制到剪贴板')
  } catch (error) {
    ElMessage.error('分享失败')
  }
}

const reportDiary = () => {
  ElMessage.info('举报功能开发中...')
}

const deleteDiary = async () => {
  try {
    await ElMessageBox.confirm(
        '确定要删除这篇日记吗？删除后无法恢复。',
        '确认删除',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
    )

    await diaryApi.delete(diary.value.id)
    ElMessage.success('日记删除成功')
    router.push('/diary')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除日记失败:', error)
      ElMessage.error('删除日记失败')
    }
  }
}

const searchByTag = (tag) => {
  router.push({
    path: '/diary',
    query: {q: tag}
  })
}

const viewPlace = () => {
  if (diary.value.place) {
    router.push(`/place/${diary.value.place.id}`)
  }
}

const toggleLike = async () => {
  if (!isLoggedIn.value) {
    ElMessage.warning('请先登录')
    return
  }

  try {
    if (diary.value.is_liked) {
      await diaryApi.unlike(diary.value.id)
      diary.value.is_liked = false
      diary.value.like_count = (diary.value.like_count || 0) - 1
      ElMessage.success('已取消点赞')
    } else {
      await diaryApi.like(diary.value.id)
      diary.value.is_liked = true
      diary.value.like_count = (diary.value.like_count || 0) + 1
      ElMessage.success('点赞成功')
    }
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const toggleFavorite = async () => {
  if (!isLoggedIn.value) {
    ElMessage.warning('请先登录')
    return
  }

  try {
    if (diary.value.is_favorite) {
      await diaryApi.unfavorite(diary.value.id)
      diary.value.is_favorite = false
      ElMessage.success('已取消收藏')
    } else {
      await diaryApi.favorite(diary.value.id)
      diary.value.is_favorite = true
      ElMessage.success('收藏成功')
    }
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const submitRating = async (rating) => {
  if (!isLoggedIn.value) {
    ElMessage.warning('请先登录')
    return
  }

  try {
    await diaryApi.rate(diary.value.id, rating)
    ElMessage.success('评分成功')
  } catch (error) {
    ElMessage.error('评分失败')
  }
}

const getRatingText = (rating) => {
  const texts = ['', '很差', '较差', '一般', '推荐', '力荐']
  return texts[rating] || ''
}

const submitComment = async () => {
  if (!commentContent.value.trim()) {
    ElMessage.warning('请输入评论内容')
    return
  }

  try {
    commentLoading.value = true
    const response = await diaryApi.addComment(diary.value.id, {
      content: commentContent.value
    })

    comments.value.unshift(response.data)
    diary.value.comment_count = (diary.value.comment_count || 0) + 1
    commentContent.value = ''
    ElMessage.success('评论发表成功')
  } catch (error) {
    ElMessage.error('发表评论失败')
  } finally {
    commentLoading.value = false
  }
}

const replyComment = (comment) => {
  commentContent.value = `@${comment.author.username} `
  // 滚动到评论框
  document.querySelector('.comment-form textarea').focus()
}

const likeComment = async (comment) => {
  if (!isLoggedIn.value) {
    ElMessage.warning('请先登录')
    return
  }

  try {
    await diaryApi.likeComment(comment.id)
    comment.like_count = (comment.like_count || 0) + 1
    ElMessage.success('点赞成功')
  } catch (error) {
    ElMessage.error('点赞失败')
  }
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

const formatNumber = (num) => {
  if (num === undefined || num === null) {
    return '0'
  }
  if (num >= 10000) {
    return `${(num / 10000).toFixed(1)}w`
  } else if (num >= 1000) {
    return `${(num / 1000).toFixed(1)}k`
  }
  return num.toString()
}

onMounted(() => {
  loadDiaryDetail()
})
</script>

<style lang="scss" scoped>
.diary-detail-page {
  min-height: 100vh;
  background: #f8f9fa;
  padding: 20px;
}

.detail-container {
  max-width: 800px;
  margin: 0 auto;
}

.back-nav {
  margin-bottom: 20px;
}

.detail-content {
  background: white;
  border-radius: 12px;
  padding: 32px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.diary-header {
  margin-bottom: 32px;

  .diary-title {
    margin: 0 0 16px 0;
    font-size: 28px;
    color: #303133;
    line-height: 1.4;
  }

  .diary-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;

    .author-info {
      display: flex;
      align-items: center;
      gap: 12px;

      .author-details {
        display: flex;
        flex-direction: column;

        .author-name {
          font-weight: 500;
          color: #303133;
        }

        .publish-time {
          font-size: 12px;
          color: #909399;
        }
      }
    }
  }

  .diary-tags {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;

    .el-tag {
      cursor: pointer;
    }
  }
}

.diary-body {
  margin-bottom: 32px;

  .diary-content {
    font-size: 16px;
    line-height: 1.8;
    color: #303133;
    margin-bottom: 24px;

    :deep(img) {
      max-width: 100%;
      height: auto;
      border-radius: 8px;
      margin: 16px 0;
    }

    :deep(p) {
      margin-bottom: 16px;
    }

    :deep(h1, h2, h3, h4, h5, h6) {
      margin: 24px 0 16px 0;
      color: #303133;
    }
  }

  .diary-place {
    border: 1px solid #e4e7ed;
    border-radius: 8px;
    padding: 20px;
    background: #f8f9fa;

    h3 {
      margin: 0 0 16px 0;
      color: #303133;
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .place-card {
      display: flex;
      gap: 16px;
      cursor: pointer;
      transition: all 0.3s;

      &:hover {
        transform: translateY(-2px);
      }

      img {
        width: 80px;
        height: 80px;
        border-radius: 6px;
        object-fit: cover;
      }

      .place-info {
        h4 {
          margin: 0 0 4px 0;
          color: #303133;
        }

        p {
          margin: 0 0 8px 0;
          color: #606266;
          font-size: 14px;
        }
      }
    }
  }
}

.diary-interaction {
  padding: 20px 0;
  border-top: 1px solid #f0f0f0;
  border-bottom: 1px solid #f0f0f0;
  margin-bottom: 32px;

  .interaction-stats {
    display: flex;
    gap: 24px;
    margin-bottom: 16px;

    .stat-item {
      display: flex;
      align-items: center;
      gap: 6px;
      color: #909399;
      font-size: 14px;

      .el-icon {
        font-size: 16px;
      }
    }
  }

  .interaction-actions {
    display: flex;
    gap: 12px;

    .el-button {
      flex: 1;
    }
  }
}

.diary-rating {
  padding: 20px 0;
  border-bottom: 1px solid #f0f0f0;
  margin-bottom: 32px;

  h3 {
    margin: 0 0 16px 0;
    color: #303133;
  }

  .rating-section {
    display: flex;
    align-items: center;
    gap: 16px;

    .rating-text {
      color: #606266;
      font-size: 14px;
    }
  }
}

.diary-comments {
  h3 {
    margin: 0 0 24px 0;
    color: #303133;
  }

  .comment-form {
    margin-bottom: 32px;

    .el-textarea {
      margin-bottom: 12px;
    }
  }

  .login-prompt {
    text-align: center;
    padding: 32px;
    background: #f8f9fa;
    border-radius: 8px;
    margin-bottom: 32px;

    p {
      margin: 0 0 16px 0;
      color: #606266;
    }
  }

  .comment-list {
    .comment-item {
      display: flex;
      gap: 12px;
      padding: 16px 0;
      border-bottom: 1px solid #f0f0f0;

      &:last-child {
        border-bottom: none;
      }

      .comment-content {
        flex: 1;

        .comment-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 8px;

          .comment-author {
            font-weight: 500;
            color: #303133;
          }

          .comment-time {
            font-size: 12px;
            color: #909399;
          }
        }

        .comment-text {
          margin: 0 0 12px 0;
          color: #303133;
          line-height: 1.6;
        }

        .comment-actions {
          display: flex;
          gap: 16px;

          .el-button {
            font-size: 12px;
          }
        }
      }
    }
  }
}

// 响应式设计
@media (max-width: 768px) {
  .diary-detail-page {
    padding: 16px;
  }

  .detail-content {
    padding: 20px;
  }

  .diary-header {
    .diary-title {
      font-size: 24px;
    }

    .diary-meta {
      flex-direction: column;
      align-items: flex-start;
      gap: 12px;
    }
  }

  .diary-media {
    grid-template-columns: 1fr;
  }

  .diary-interaction {
    .interaction-stats {
      gap: 16px;
    }

    .interaction-actions {
      flex-direction: column;
    }
  }

  .diary-place .place-card {
    flex-direction: column;
    text-align: center;
  }
}
</style>

<template>
  <div class="profile-container">
    <el-card class="profile-card">
      <template #header>
        <div class="card-header">
          <h2>个人中心</h2>
          <el-button type="primary" @click="handleEdit">编辑资料</el-button>
        </div>
      </template>
      
      <div class="profile-content">
        <div class="profile-avatar">
          <el-avatar :size="100" :src="userInfo.avatar || '/default-avatar.png'" />
          <el-button type="text" @click="handleChangeAvatar">更换头像</el-button>
        </div>
        
        <div class="profile-info">
          <el-descriptions :column="1" border>
            <el-descriptions-item label="用户名">{{ userInfo.username }}</el-descriptions-item>
            <el-descriptions-item label="邮箱">{{ userInfo.email }}</el-descriptions-item>
            <el-descriptions-item label="手机号">{{ userInfo.phone || '未设置' }}</el-descriptions-item>
            <el-descriptions-item label="注册时间">{{ userInfo.createdAt }}</el-descriptions-item>
            <el-descriptions-item label="个人简介">{{ userInfo.bio || '暂无简介' }}</el-descriptions-item>
          </el-descriptions>
        </div>
      </div>
    </el-card>
    
    <el-card class="stats-card">
      <template #header>
        <div class="card-header">
          <h3>我的统计</h3>
        </div>
      </template>
      
      <div class="stats-content">
        <el-row :gutter="20">
          <el-col :span="8">
            <div class="stat-item">
              <div class="stat-number">{{ stats.diaryCount }}</div>
              <div class="stat-label">日记数量</div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="stat-item">
              <div class="stat-number">{{ stats.placeCount }}</div>
              <div class="stat-label">收藏景点</div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="stat-item">
              <div class="stat-number">{{ stats.routeCount }}</div>
              <div class="stat-label">规划路线</div>
            </div>
          </el-col>
        </el-row>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()

// 用户信息
const userInfo = reactive({
  username: '游客',
  email: '',
  phone: '',
  avatar: '',
  bio: '',
  createdAt: ''
})

// 统计信息
const stats = reactive({
  diaryCount: 0,
  placeCount: 0,
  routeCount: 0
})

// 获取用户信息
const fetchUserInfo = async () => {
  try {
    // 这里应该调用API获取用户信息
    // const response = await userStore.getUserInfo()
    // Object.assign(userInfo, response.data)
    
    // 模拟数据
    Object.assign(userInfo, {
      username: '旅游达人',
      email: 'user@example.com',
      phone: '13800138000',
      avatar: '',
      bio: '热爱旅游，喜欢记录生活中的美好瞬间',
      createdAt: '2024-01-01'
    })
    
    // 获取统计数据
    // const statsResponse = await userStore.getUserStats()
    // Object.assign(stats, statsResponse.data)
    
    // 模拟统计数据
    Object.assign(stats, {
      diaryCount: 12,
      placeCount: 28,
      routeCount: 5
    })
  } catch (error) {
    ElMessage.error('获取用户信息失败')
  }
}

// 编辑资料
const handleEdit = () => {
  // 这里应该打开编辑对话框或跳转到编辑页面
  ElMessage.info('编辑资料功能开发中')
}

// 更换头像
const handleChangeAvatar = () => {
  // 这里应该打开文件选择器
  ElMessage.info('更换头像功能开发中')
}

onMounted(() => {
  fetchUserInfo()
})
</script>

<style scoped>
.profile-container {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.profile-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h2,
.card-header h3 {
  margin: 0;
  color: #303133;
}

.profile-content {
  display: flex;
  gap: 30px;
}

.profile-avatar {
  text-align: center;
  flex-shrink: 0;
}

.profile-info {
  flex: 1;
}

.stats-content {
  text-align: center;
}

.stat-item {
  padding: 20px;
  border-radius: 8px;
  background-color: #f5f7fa;
}

.stat-number {
  font-size: 32px;
  font-weight: bold;
  color: #409EFF;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 14px;
  color: #606266;
}

@media (max-width: 768px) {
  .profile-content {
    flex-direction: column;
  }
  
  .stats-content .el-col {
    margin-bottom: 20px;
  }
}
</style>
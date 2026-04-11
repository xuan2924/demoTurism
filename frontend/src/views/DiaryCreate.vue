<template>
  <div class="diary-create-page">
    <div class="container">
      <div class="page-header">
        <el-button 
          type="text" 
          @click="goBack"
          class="back-button"
        >
          <el-icon><ArrowLeft /></el-icon>
          返回
        </el-button>
        <h1>创建日记</h1>
      </div>

      <div class="editor-container">
        <DiaryEditor
          @save="handleSave"
          @cancel="handleCancel"
          :places="scenicAreas"
          :is-edit="false"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Edit, View, Hide, Link, Picture, Loading,
  Plus, Delete, Check, Close, ArrowLeft } from '@element-plus/icons-vue'
import DiaryEditor from '@/components/DiaryEditor.vue'
import { placesApi } from '@/api/places'

const router = useRouter()
const scenicAreas = ref([])

const goBack = () => {
  router.go(-1)
}

const handleSave = (savedDiary) => {
  ElMessage.success('日记创建成功！')
  router.push(`/diary/${savedDiary.id}`)
}

const handleCancel = () => {
  router.go(-1)
}

const loadScenicAreas = async () => {
  try {
    const response = await placesApi.getList()
    scenicAreas.value = response.data || []
  } catch (error) {
    console.error('加载景区列表失败:', error)
    ElMessage.error('加载景区列表失败')
  }
}

onMounted(() => {
  loadScenicAreas()
})
</script>

<style lang="scss" scoped>
.diary-create-page {
  min-height: 100vh;
  background-color: #f5f7fa;
  
  .container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 20px;
  }
  
  .page-header {
    display: flex;
    align-items: center;
    margin-bottom: 30px;
    background: white;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    
    .back-button {
      margin-right: 20px;
      font-size: 16px;
      color: #606266;
      
      &:hover {
        color: #409eff;
      }
    }
    
    h1 {
      margin: 0;
      font-size: 24px;
      color: #303133;
      font-weight: 600;
    }
  }
  
  .editor-container {
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    overflow: hidden;
  }
}
</style>

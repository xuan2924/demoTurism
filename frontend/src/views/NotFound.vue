<template>
  <div class="not-found-page">
    <div class="not-found-container">
      <div class="not-found-content">
        <div class="error-code">404</div>
        <h1>页面未找到</h1>
        <p>抱歉，您访问的页面不存在或已被移除。</p>
        
        <div class="not-found-actions">
          <el-button type="primary" @click="goHome">
            <el-icon><House /></el-icon>
            返回首页
          </el-button>
          <el-button @click="goBack">
            <el-icon><ArrowLeft /></el-icon>
            返回上页
          </el-button>
        </div>

        <div class="suggestions">
          <h3>您可能在寻找：</h3>
          <ul>
            <li><router-link to="/">首页</router-link></li>
            <li><router-link to="/map">地图导航</router-link></li>
            <li><router-link to="/diary">日记广场</router-link></li>
            <li><router-link to="/food">美食推荐</router-link></li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { House, ArrowLeft } from '@element-plus/icons-vue'

const router = useRouter()

const goHome = () => {
  router.push('/')
}

const goBack = () => {
  router.go(-1)
}
</script>

<style lang="scss" scoped>
.not-found-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.not-found-container {
  text-align: center;
  color: white;
}

.not-found-content {
  .error-code {
    font-size: 120px;
    font-weight: bold;
    line-height: 1;
    margin-bottom: 20px;
    text-shadow: 0 4px 8px rgba(0, 0, 0, 0.3);
  }

  h1 {
    font-size: 32px;
    margin-bottom: 16px;
    font-weight: 300;
  }

  p {
    font-size: 18px;
    margin-bottom: 32px;
    opacity: 0.9;
  }

  .not-found-actions {
    display: flex;
    gap: 16px;
    justify-content: center;
    margin-bottom: 48px;

    .el-button {
      padding: 12px 24px;
      font-size: 16px;
    }
  }

  .suggestions {
    h3 {
      font-size: 20px;
      margin-bottom: 16px;
      font-weight: 300;
    }

    ul {
      list-style: none;
      padding: 0;
      margin: 0;

      li {
        margin-bottom: 8px;

        a {
          color: white;
          text-decoration: none;
          opacity: 0.8;
          transition: opacity 0.3s;

          &:hover {
            opacity: 1;
            text-decoration: underline;
          }
        }
      }
    }
  }
}

@media (max-width: 768px) {
  .not-found-content {
    .error-code {
      font-size: 80px;
    }

    h1 {
      font-size: 24px;
    }

    p {
      font-size: 16px;
    }

    .not-found-actions {
      flex-direction: column;
      align-items: center;

      .el-button {
        width: 200px;
      }
    }
  }
}
</style>

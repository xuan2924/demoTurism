<template>
  <div class="register-page">
    <div class="register-container">
      <div class="register-card">
        <div class="register-header">
          <h1>个性化旅游系统</h1>
          <p>创建您的账户</p>
        </div>

        <el-form
          ref="registerFormRef"
          :model="registerForm"
          :rules="registerRules"
          class="register-form"
          size="large"
        >
          <el-form-item prop="username">
            <el-input
              v-model="registerForm.username"
              placeholder="用户名"
              prefix-icon="User"
              clearable
            />
          </el-form-item>

          <el-form-item prop="email">
            <el-input
              v-model="registerForm.email"
              placeholder="邮箱"
              prefix-icon="Message"
              clearable
            />
          </el-form-item>

          <el-form-item prop="password">
            <el-input
              v-model="registerForm.password"
              type="password"
              placeholder="密码"
              prefix-icon="Lock"
              show-password
            />
          </el-form-item>

          <el-form-item prop="confirmPassword">
            <el-input
              v-model="registerForm.confirmPassword"
              type="password"
              placeholder="确认密码"
              prefix-icon="Lock"
              show-password
            />
          </el-form-item>

          <!-- 兴趣标签 -->
          <el-form-item prop="interests">
            <div class="interests-section">
              <label class="interests-label">选择您的兴趣标签（可选）</label>
              <el-checkbox-group v-model="registerForm.interests" class="interests-group">
                <el-checkbox
                  v-for="interest in availableInterests"
                  :key="interest"
                  :label="interest"
                  class="interest-item"
                >
                  {{ interest }}
                </el-checkbox>
              </el-checkbox-group>
            </div>
          </el-form-item>

          <el-form-item prop="agreement">
            <el-checkbox v-model="registerForm.agreement">
              我已阅读并同意
              <el-button text @click="showTerms = true">《用户协议》</el-button>
              和
              <el-button text @click="showPrivacy = true">《隐私政策》</el-button>
            </el-checkbox>
          </el-form-item>

          <el-form-item>
            <el-button
              type="primary"
              class="register-button"
              :loading="loading"
              @click="handleRegister"
            >
              注册
            </el-button>
          </el-form-item>
        </el-form>

        <div class="register-footer">
          <p>
            已有账户？
            <router-link to="/login" class="login-link">
              立即登录
            </router-link>
          </p>
        </div>
      </div>
    </div>

    <!-- 用户协议对话框 -->
    <el-dialog
      v-model="showTerms"
      title="用户协议"
      width="600px"
      class="terms-dialog"
    >
      <div class="terms-content">
        <h3>1. 服务条款</h3>
        <p>欢迎使用个性化旅游系统。通过注册和使用本服务，您同意遵守以下条款和条件。</p>
        
        <h3>2. 用户责任</h3>
        <p>用户需要提供真实、准确的注册信息，并对账户安全负责。</p>
        
        <h3>3. 内容规范</h3>
        <p>用户发布的内容必须符合法律法规，不得包含违法、有害信息。</p>
        
        <h3>4. 隐私保护</h3>
        <p>我们重视用户隐私，将按照隐私政策保护您的个人信息。</p>
        
        <h3>5. 知识产权</h3>
        <p>本系统的内容受知识产权法保护，未经授权不得复制或使用。</p>
      </div>
      <template #footer>
        <el-button @click="showTerms = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 隐私政策对话框 -->
    <el-dialog
      v-model="showPrivacy"
      title="隐私政策"
      width="600px"
      class="privacy-dialog"
    >
      <div class="privacy-content">
        <h3>1. 信息收集</h3>
        <p>我们收集您主动提供的信息，如用户名、邮箱等注册信息。</p>
        
        <h3>2. 信息使用</h3>
        <p>收集的信息用于提供个性化服务、改善用户体验和系统安全。</p>
        
        <h3>3. 信息保护</h3>
        <p>我们采用行业标准的安全措施保护您的个人信息。</p>
        
        <h3>4. 信息共享</h3>
        <p>未经您的同意，我们不会向第三方共享您的个人信息。</p>
        
        <h3>5. Cookie使用</h3>
        <p>我们使用Cookie来改善用户体验和分析网站使用情况。</p>
      </div>
      <template #footer>
        <el-button @click="showPrivacy = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()

// 表单引用
const registerFormRef = ref()

// 响应式数据
const loading = ref(false)
const showTerms = ref(false)
const showPrivacy = ref(false)

// 可选兴趣标签
const availableInterests = [
  '历史文化', '自然风光', '美食探索', '摄影打卡',
  '徒步登山', '海滨度假', '城市观光', '主题公园',
  '博物馆', '艺术文化', '购物娱乐', '民俗体验'
]

// 注册表单
const registerForm = reactive({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
  interests: [],
  agreement: false
})

// 自定义验证规则
const validateConfirmPassword = (rule, value, callback) => {
  if (value !== registerForm.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const validateAgreement = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请阅读并同意用户协议和隐私政策'))
  } else {
    callback()
  }
}

// 表单验证规则
const registerRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' },
    { pattern: /^[a-zA-Z0-9_]+$/, message: '用户名只能包含字母、数字和下划线', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度在 6 到 20 个字符', trigger: 'blur' },
    { pattern: /^(?=.*[a-zA-Z])(?=.*\d)/, message: '密码必须包含字母和数字', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ],
  agreement: [
    { validator: validateAgreement, trigger: 'change' }
  ]
}

// 方法
const handleRegister = async () => {
  try {
    await registerFormRef.value.validate()
    loading.value = true

    const userData = {
      username: registerForm.username,
      email: registerForm.email,
      password: registerForm.password,
      interests: registerForm.interests
    }

    const result = await userStore.register(userData)
    
    if (result.success) {
      ElMessage.success('注册成功！请登录您的账户')
      router.push('/login')
    } else {
      ElMessage.error(result.message)
    }
  } catch (error) {
    console.error('注册失败:', error)
  } finally {
    loading.value = false
  }
}
</script>

<style lang="scss" scoped>
.register-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.register-container {
  width: 100%;
  max-width: 500px;
}

.register-card {
  background: white;
  border-radius: 12px;
  padding: 40px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

.register-header {
  text-align: center;
  margin-bottom: 32px;

  h1 {
    margin: 0 0 8px 0;
    font-size: 28px;
    color: #303133;
    font-weight: 600;
  }

  p {
    margin: 0;
    color: #606266;
    font-size: 16px;
  }
}

.register-form {
  .el-form-item {
    margin-bottom: 20px;
  }

  .interests-section {
    width: 100%;

    .interests-label {
      display: block;
      margin-bottom: 12px;
      font-size: 14px;
      color: #606266;
      font-weight: 500;
    }

    .interests-group {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 8px;

      .interest-item {
        margin-right: 0;
      }
    }
  }

  .register-button {
    width: 100%;
    height: 44px;
    font-size: 16px;
    font-weight: 500;
  }
}

.register-footer {
  text-align: center;
  margin-top: 24px;

  p {
    margin: 0;
    color: #606266;
    font-size: 14px;

    .login-link {
      color: #409EFF;
      text-decoration: none;
      font-weight: 500;

      &:hover {
        text-decoration: underline;
      }
    }
  }
}

// 对话框样式
.terms-dialog,
.privacy-dialog {
  .terms-content,
  .privacy-content {
    max-height: 400px;
    overflow-y: auto;
    line-height: 1.6;

    h3 {
      margin: 16px 0 8px 0;
      color: #303133;
      font-size: 16px;
    }

    p {
      margin: 0 0 12px 0;
      color: #606266;
      font-size: 14px;
    }
  }
}

// 响应式设计
@media (max-width: 480px) {
  .register-card {
    padding: 24px;
  }

  .register-header h1 {
    font-size: 24px;
  }

  .interests-group {
    grid-template-columns: 1fr !important;
  }
}

// Element Plus 样式覆盖
:deep(.el-input__wrapper) {
  border-radius: 8px;
}

:deep(.el-button) {
  border-radius: 8px;
}

:deep(.el-checkbox__label) {
  font-size: 14px;
}

:deep(.el-checkbox-group) {
  width: 100%;
}
</style>

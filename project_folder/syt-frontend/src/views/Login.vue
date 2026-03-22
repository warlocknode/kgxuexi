<template>
  <div class="login-container">
    <el-card class="login-card">
      <h2 class="title">{{ isLogin ? '系统登录' : '注册账号' }}</h2>
      
      <el-form :model="formData" :rules="rules" ref="formRef" label-width="0px">
        <el-form-item prop="username">
          <el-input 
            v-model="formData.username" 
            placeholder="请输入用户名 (至少3位)" 
            prefix-icon="User"
            size="large"
          />
        </el-form-item>
        
        <el-form-item prop="password">
          <el-input 
            v-model="formData.password" 
            type="password" 
            placeholder="请输入密码 (至少6位)" 
            prefix-icon="Lock"
            show-password
            size="large"
            @keyup.enter="handleSubmit"
          />
        </el-form-item>
        
        <el-form-item prop="email" v-if="!isLogin">
          <el-input 
            v-model="formData.email" 
            placeholder="请输入邮箱 (可选)" 
            prefix-icon="Message"
            size="large"
          />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" class="submit-btn" size="large" @click="handleSubmit" :loading="loading">
            {{ isLogin ? '登 录' : '注 册' }}
          </el-button>
        </el-form-item>
        
        <div class="toggle-text">
          <span @click="toggleMode">
            {{ isLogin ? '没有账号？点击注册' : '已有账号？点击登录' }}
          </span>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import request from '../utils/request' // 刚才配置的 axios 实例

const router = useRouter()
const formRef = ref(null)
const isLogin = ref(true) // 默认显示登录模式
const loading = ref(false)

// 表单数据绑定
const formData = reactive({
  username: '',
  password: '',
  email: ''
})

// 表单校验规则
const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '长度在 3 到 50 个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少 6 位', trigger: 'blur' }
  ]
}

// 切换登录/注册模式
const toggleMode = () => {
  isLogin.value = !isLogin.value
  formRef.value.resetFields() // 切换时清空表单和校验信息
}

// 提交表单
const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        if (isLogin.value) {
          // ==============================
          // 登录请求：必须使用表单格式 (URLSearchParams)
          // ==============================
          const params = new URLSearchParams()
          params.append('username', formData.username)
          params.append('password', formData.password)
          
          const res = await request.post('/token', params, {
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
          })
          
          // 保存 token 到本地
          localStorage.setItem('token', res.access_token)
          ElMessage.success('登录成功！')
          router.push('/') // 跳转到首页
          
        } else {
          // ==============================
          // 注册请求：使用 JSON 格式
          // ==============================
          await request.post('/users/register', {
            username: formData.username,
            password: formData.password,
            email: formData.email
          })
          
          ElMessage.success('注册成功，请登录')
          isLogin.value = true // 注册成功后自动切回登录页面
        }
      } catch (error) {
        // request.js 里的拦截器会打印详细错误，这里统一弹窗提示
        ElMessage.error(error.response?.data?.detail || '操作失败，请重试')
      } finally {
        loading.value = false
      }
    }
  })
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background-color: #2d3a4b; /* 深色背景，显得大气 */
}

.login-card {
  width: 400px;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.title {
  text-align: center;
  margin-bottom: 30px;
  color: #303133;
}

.submit-btn {
  width: 100%;
  margin-top: 10px;
}

.toggle-text {
  text-align: center;
  font-size: 14px;
  color: #409eff;
  cursor: pointer;
  margin-top: 10px;
}
.toggle-text:hover {
  text-decoration: underline;
}
</style>
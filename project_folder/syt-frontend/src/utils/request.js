// src/utils/request.js
import axios from 'axios'

// 创建 axios 实例
const request = axios.create({
  baseURL: 'http://127.0.0.1:8000', // 你的 FastAPI 后端地址
  timeout: 5000 // 请求超时时间
})

// 请求拦截器：如果本地存了 Token，就在每次发请求时自动带上
request.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器：统一处理报错信息
request.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    // 这里可以结合 Element Plus 的 ElMessage 弹出错误提示
    console.error('接口报错:', error.response?.data?.detail || error.message)
    if (error.response?.status === 401) {
      // Token 过期或未登录，可以在这里处理跳转到登录页
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default request
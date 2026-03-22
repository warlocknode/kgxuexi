// src/router/index.js
import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue')
  },
  {
    path: '/',
    name: 'Layout',
    component: () => import('../views/Layout.vue'),
    meta: { requiresAuth: true }, // 标记这个路由需要登录才能访问
    redirect: '/dashboard', // 访问根目录直接重定向到看板
children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('../views/Dashboard.vue')
      },
      {
        path: 'wrong-questions',
        name: 'WrongQuestions',
        component: () => import('../views/WrongQuestion.vue')
      },
      {
        path: 'categories',
        name: 'Categories',
        component: () => import('../views/Category.vue')
      },
      // === 新增课程学习的路由 ===
      {
        path: 'courses',
        name: 'Courses',
        component: () => import('../views/Course.vue')
      }
    ]
  }
]

// 这就是刚才报错说找不到的 router 变量！现在我们把它定义好
const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫：拦截未登录用户的访问
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  
  if (to.meta.requiresAuth && !token) {
    // 需要登录但没有 token，去登录页
    next({ name: 'Login' })
  } else if (to.name === 'Login' && token) {
    // 已经登录了还去登录页，直接重定向到首页
    next({ name: 'Dashboard' })
  } else {
    next()
  }
})

export default router
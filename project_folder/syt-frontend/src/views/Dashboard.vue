<template>
  <div class="dashboard-container">
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card shadow="hover" class="stat-card" v-loading="loading">
          <div class="stat-title">累计学习时长 (小时)</div>
          <div class="stat-value text-primary">{{ stats.total_study_hours }}</div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover" class="stat-card" v-loading="loading">
          <div class="stat-title">今日学习时长 (分钟)</div>
          <div class="stat-value text-success">{{ stats.today_study_minutes }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="chart-row">
      <el-col :span="24">
        <el-card shadow="hover" v-loading="loading">
          <template #header>
            <div class="card-header">
              <span>易错知识点分布</span>
            </div>
          </template>
          <div ref="chartRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../utils/request'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'

const loading = ref(true)
const chartRef = ref(null)
let myChart = null

// 定义响应式数据，结构对应你后端的 DashboardStats Schema
const stats = ref({
  total_study_hours: 0,
  today_study_minutes: 0,
  wrong_question_stats: []
})

// 初始化 ECharts 图表
const initChart = () => {
  if (chartRef.value) {
    myChart = echarts.init(chartRef.value)
    
    // 把后端的数据格式转换成 ECharts 需要的 name 和 value
    const chartData = stats.value.wrong_question_stats.map(item => ({
      name: item.category_name,
      value: item.count
    }))

    const option = {
      tooltip: { trigger: 'item' },
      legend: { top: '5%', left: 'center' },
      series: [
        {
          name: '错题数量',
          type: 'pie',
          radius: ['40%', '70%'],
          avoidLabelOverlap: false,
          itemStyle: {
            borderRadius: 10,
            borderColor: '#fff',
            borderWidth: 2
          },
          label: { show: false, position: 'center' },
          emphasis: {
            label: { show: true, fontSize: 20, fontWeight: 'bold' }
          },
          labelLine: { show: false },
          data: chartData.length > 0 ? chartData : [{ name: '暂无数据', value: 0 }]
        }
      ]
    }
    myChart.setOption(option)
  }
}

// 获取后端数据
const fetchDashboardData = async () => {
  try {
    loading.value = true
    const res = await request.get('/users/me/dashboard')
    stats.value = res // 将后端返回的数据赋值给本地变量
    initChart() // 数据拿到了，开始画图
  } catch (error) {
    ElMessage.error('获取统计数据失败')
  } finally {
    loading.value = false
  }
}

// 页面挂载时请求数据
onMounted(() => {
  fetchDashboardData()
  
  // 监听窗口大小变化，让图表自适应缩放
  window.addEventListener('resize', () => {
    if (myChart) myChart.resize()
  })
})
</script>

<style scoped>
.dashboard-container {
  padding: 10px;
}
.stat-card {
  text-align: center;
  padding: 20px 0;
}
.stat-title {
  font-size: 14px;
  color: #909399;
  margin-bottom: 10px;
}
.stat-value {
  font-size: 32px;
  font-weight: bold;
}
.text-primary { color: #409EFF; }
.text-success { color: #67C23A; }
.chart-row {
  margin-top: 20px;
}
.card-header {
  font-weight: bold;
}
</style>
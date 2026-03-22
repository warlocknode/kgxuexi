<template>
  <div class="wrong-question-container">
    <el-card shadow="never">
      <div class="header-action">
        <el-button type="primary" :icon="Plus" @click="openAddDialog">
          新增错题
        </el-button>
      </div>

      <el-table :data="tableData" v-loading="loading" border style="width: 100%; margin-top: 20px">
        <el-table-column prop="id" label="ID" width="60" align="center" />
        <el-table-column prop="title" label="题目" min-width="200" show-overflow-tooltip />
        <el-table-column prop="category.name" label="所属知识点" width="150" />
        <el-table-column prop="mastery_level" label="掌握程度" width="120">
          <template #default="scope">
            <el-tag :type="getLevelTagType(scope.row.mastery_level)">
              {{ getLevelText(scope.row.mastery_level) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="收录时间" width="180" :formatter="formatDate" />
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="scope">
            <el-button size="small" type="primary" link>查看详情</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" title="新增错题" width="600px" @close="resetForm">
      <el-form ref="formRef" :model="formData" :rules="rules" label-width="100px">
        <el-form-item label="题目标题" prop="title">
          <el-input v-model="formData.title" placeholder="请输入题目简述或核心考点" />
        </el-form-item>
        
        <el-form-item label="知识点分类" prop="category_id">
          <el-select v-model="formData.category_id" placeholder="请选择知识点" style="width: 100%">
            <el-option
              v-for="item in categories"
              :key="item.id"
              :label="item.name"
              :value="item.id"
            />
          </el-select>
          <div v-if="categories.length === 0" class="tip-text">
            ⚠️ 暂无知识点分类，需管理员在后台添加。
          </div>
        </el-form-item>

        <el-form-item label="错误原因" prop="error_reason">
          <el-input v-model="formData.error_reason" type="textarea" rows="3" placeholder="分析一下为什么会做错..." />
        </el-form-item>

        <el-form-item label="正确解析" prop="analysis">
          <el-input v-model="formData.analysis" type="textarea" rows="3" placeholder="记录正确的解题思路..." />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitForm" :loading="submitLoading">保存记录</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import request from '../utils/request'

// 状态控制
const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const formRef = ref(null)

// 数据存放
const tableData = ref([])
const categories = ref([])

// 表单数据
const formData = reactive({
  title: '',
  category_id: null,
  error_reason: '',
  analysis: ''
})

// 表单校验规则
const rules = {
  title: [{ required: true, message: '题目标题不能为空', trigger: 'blur' }],
  category_id: [{ required: true, message: '必须选择一个知识点', trigger: 'change' }]
}

// 字典转换工具函数
const getLevelText = (level) => {
  const map = { unmastered: '未掌握', reviewing: '复习中', mastered: '已掌握' }
  return map[level] || '未知'
}
const getLevelTagType = (level) => {
  const map = { unmastered: 'danger', reviewing: 'warning', mastered: 'success' }
  return map[level] || 'info'
}
const formatDate = (row, column, cellValue) => {
  if (!cellValue) return ''
  // 简单格式化时间字符串：去除后半段的毫秒和 T
  return cellValue.replace('T', ' ').substring(0, 16)
}

// ================= API 请求 =================

// 1. 获取错题列表
const fetchQuestions = async () => {
  loading.value = true
  try {
    const res = await request.get('/users/me/wrong-questions/')
    tableData.value = res
  } catch (error) {
    ElMessage.error('获取错题列表失败')
  } finally {
    loading.value = false
  }
}

// 2. 获取分类列表 (供下拉框使用)
const fetchCategories = async () => {
  try {
    const res = await request.get('/categories/')
    categories.value = res
  } catch (error) {
    console.error('获取分类失败', error)
  }
}

// ================= 交互逻辑 =================

const openAddDialog = () => {
  dialogVisible.value = true
  // 如果还没拉取过分类，打开弹窗时拉取一下
  if (categories.value.length === 0) {
    fetchCategories()
  }
}

const resetForm = () => {
  if (formRef.value) formRef.value.resetFields()
}

const submitForm = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        await request.post('/users/me/wrong-questions/', formData)
        ElMessage.success('添加错题成功！')
        dialogVisible.value = false
        fetchQuestions() // 重新拉取列表刷新表格
      } catch (error) {
        ElMessage.error('添加失败，请重试')
      } finally {
        submitLoading.value = false
      }
    }
  })
}

// 页面加载时拉取错题列表
onMounted(() => {
  fetchQuestions()
})
</script>

<style scoped>
.header-action {
  margin-bottom: 20px;
}
.tip-text {
  font-size: 12px;
  color: #F56C6C;
  margin-top: 5px;
}
</style>
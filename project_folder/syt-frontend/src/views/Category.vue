<template>
  <div class="category-container">
    <el-card shadow="never">
      <div class="header-action">
        <el-button type="success" :icon="Plus" @click="openAddDialog">
          新增知识点分类
        </el-button>
      </div>

      <el-table :data="tableData" v-loading="loading" border style="width: 100%; margin-top: 20px">
        <el-table-column prop="id" label="分类ID" width="100" align="center" />
        <el-table-column prop="name" label="知识点名称" min-width="200" />
        <el-table-column prop="parent_id" label="父级ID" width="120" align="center">
          <template #default="scope">
            {{ scope.row.parent_id || '顶级分类' }}
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" title="新增知识点" width="450px" @close="resetForm">
      <el-form ref="formRef" :model="formData" :rules="rules" label-width="100px">
        <el-form-item label="知识点名称" prop="name">
          <el-input v-model="formData.name" placeholder="例如：资料分析、数量关系..." />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitForm" :loading="submitLoading">确认添加</el-button>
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

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const formRef = ref(null)

const tableData = ref([])

const formData = reactive({
  name: '',
  parent_id: null
})

const rules = {
  name: [{ required: true, message: '请输入知识点名称', trigger: 'blur' }]
}

// 获取分类列表
const fetchCategories = async () => {
  loading.value = true
  try {
    const res = await request.get('/categories/')
    tableData.value = res
  } catch (error) {
    ElMessage.error('获取分类列表失败')
  } finally {
    loading.value = false
  }
}

const openAddDialog = () => {
  dialogVisible.value = true
}

const resetForm = () => {
  if (formRef.value) formRef.value.resetFields()
}

// 提交新增分类（请求管理员接口）
const submitForm = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        await request.post('/admin/categories/', formData)
        ElMessage.success('添加知识点成功！')
        dialogVisible.value = false
        fetchCategories() // 刷新列表
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || '添加失败，请确认是否有管理员权限')
      } finally {
        submitLoading.value = false
      }
    }
  })
}

onMounted(() => {
  fetchCategories()
})
</script>

<style scoped>
.header-action {
  margin-bottom: 20px;
}
</style>
<template>
  <div class="course-container">
    <el-card shadow="never">
      <div class="header-action">
        <el-button type="primary" :icon="Plus" @click="openAddDialog">
          新增课程 (管理员)
        </el-button>
      </div>

      <el-table :data="tableData" v-loading="loading" border style="width: 100%; margin-top: 20px">
        <el-table-column type="expand">
          <template #default="props">
            <div style="padding: 10px 30px; background-color: #fafafa;">
              <h4>配套课件资料：</h4>
              <el-table :data="props.row.materials" :show-header="false" size="small">
                <el-table-column prop="file_name" label="文件名" />
                <el-table-column prop="upload_time" label="上传时间" width="180" :formatter="formatDate" />
                <el-table-column width="150">
                  <template #default="mScope">
                    <el-button size="small" type="primary" link @click="downloadFile(mScope.row.file_path)">
                      下载/查看
                    </el-button>
                  </template>
                </el-table-column>
              </el-table>
              <div v-if="props.row.materials.length === 0" style="color: #999; font-size: 13px;">暂无课件资料</div>
            </div>
          </template>
        </el-table-column>

        <el-table-column prop="id" label="ID" width="60" align="center" />
        <el-table-column prop="title" label="课程名称" min-width="180" />
        <el-table-column prop="category.name" label="所属知识点" width="120" />
        <el-table-column prop="suggested_duration" label="建议时长(分钟)" width="120" align="center" />
        <el-table-column prop="created_at" label="创建时间" width="160" :formatter="formatDate" />
        
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="scope">
            <el-button size="small" type="success" @click="openStudyDialog(scope.row)">
              打卡学习
            </el-button>
            <el-button size="small" type="warning" plain @click="openUploadDialog(scope.row)">
              上传资料
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="addDialogVisible" title="新增课程" width="500px" @close="resetAddForm">
      <el-form ref="addFormRef" :model="addForm" :rules="addRules" label-width="100px">
        <el-form-item label="课程名称" prop="title">
          <el-input v-model="addForm.title" placeholder="如：资料分析速算技巧" />
        </el-form-item>
        <el-form-item label="关联知识点" prop="category_id">
          <el-select v-model="addForm.category_id" placeholder="请选择知识点" style="width: 100%">
            <el-option v-for="item in categories" :key="item.id" :label="item.name" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="建议时长" prop="suggested_duration">
          <el-input-number v-model="addForm.suggested_duration" :min="1" /> 分钟
        </el-form-item>
        <el-form-item label="课程描述" prop="description">
          <el-input v-model="addForm.description" type="textarea" rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="addDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitAddForm" :loading="submitLoading">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="studyDialogVisible" title="学习打卡记录" width="400px" @close="resetStudyForm">
      <el-form ref="studyFormRef" :model="studyForm" label-width="120px">
        <el-form-item label="当前课程：">
          <strong>{{ currentCourse?.title }}</strong>
        </el-form-item>
        <el-form-item label="本次学习时长" prop="actual_duration" :rules="[{ required: true, message: '请输入时长' }]">
          <el-input-number v-model="studyForm.actual_duration" :min="1" /> 分钟
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="studyDialogVisible = false">取消</el-button>
        <el-button type="success" @click="submitStudyForm" :loading="submitLoading">提交打卡</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="uploadDialogVisible" title="上传配套课件" width="400px">
      <div style="text-align: center;">
        <p style="margin-bottom: 20px; color: #666;">正在为 <strong>{{ currentCourse?.title }}</strong> 上传资料</p>
        <el-upload
          drag
          :action="uploadUrl"
          :headers="uploadHeaders"
          :show-file-list="false"
          :on-success="handleUploadSuccess"
          :on-error="handleUploadError"
        >
          <el-icon class="el-icon--upload"><upload-filled /></el-icon>
          <div class="el-upload__text">将文件拖到此处，或 <em>点击上传</em></div>
        </el-upload>
      </div>
    </el-dialog>

  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { Plus, UploadFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import request from '../utils/request'

// 状态控制
const loading = ref(false)
const submitLoading = ref(false)
const tableData = ref([])
const categories = ref([])

// ================== 新增课程逻辑 ==================
const addDialogVisible = ref(false)
const addFormRef = ref(null)
const addForm = reactive({ title: '', category_id: null, suggested_duration: 30, description: '' })
const addRules = {
  title: [{ required: true, message: '请输入课程名称', trigger: 'blur' }],
  category_id: [{ required: true, message: '请选择知识点', trigger: 'change' }]
}

const openAddDialog = () => {
  addDialogVisible.value = true
  if (categories.value.length === 0) fetchCategories()
}

const resetAddForm = () => { if (addFormRef.value) addFormRef.value.resetFields() }

const submitAddForm = async () => {
  if (!addFormRef.value) return
  await addFormRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        await request.post('/admin/courses/', addForm)
        ElMessage.success('课程创建成功！')
        addDialogVisible.value = false
        fetchCourses() // 刷新列表
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || '创建失败，请检查管理员权限')
      } finally {
        submitLoading.value = false
      }
    }
  })
}

// ================== 打卡学习逻辑 ==================
const studyDialogVisible = ref(false)
const studyFormRef = ref(null)
const currentCourse = ref(null)
const studyForm = reactive({ actual_duration: 30 })

const openStudyDialog = (course) => {
  currentCourse.value = course
  studyForm.actual_duration = course.suggested_duration || 30 // 默认填入建议时长
  studyDialogVisible.value = true
}

const resetStudyForm = () => { currentCourse.value = null }

const submitStudyForm = async () => {
  submitLoading.value = true
  try {
    await request.post('/users/me/study-records/', {
      course_id: currentCourse.value.id,
      actual_duration: studyForm.actual_duration
    })
    ElMessage.success('打卡成功！快去首页看看你的学习时长吧！')
    studyDialogVisible.value = false
  } catch (error) {
    ElMessage.error('打卡失败')
  } finally {
    submitLoading.value = false
  }
}

// ================== 上传资料逻辑 ==================
const uploadDialogVisible = ref(false)
const uploadHeaders = { Authorization: `Bearer ${localStorage.getItem('token')}` }

const uploadUrl = computed(() => {
  return currentCourse.value ? `http://127.0.0.1:8000/admin/courses/${currentCourse.value.id}/materials/` : ''
})

const openUploadDialog = (course) => {
  currentCourse.value = course
  uploadDialogVisible.value = true
}

const handleUploadSuccess = (res, file) => {
  ElMessage.success(`文件 ${file.name} 上传成功！`)
  uploadDialogVisible.value = false
  fetchCourses() // 重新拉取课程列表，刷新展开行里的资料
}

const handleUploadError = () => {
  ElMessage.error('文件上传失败，请检查后台日志或接口配置')
}

// 查看/下载文件
const downloadFile = (filePath) => {
  // filePath 是 "/static/xxx"，我们要拼接完整的后端地址
  window.open(`http://127.0.0.1:8000${filePath}`, '_blank')
}

// ================== 通用数据获取 ==================
const fetchCourses = async () => {
  loading.value = true
  try {
    const res = await request.get('/courses/')
    tableData.value = res
  } catch (error) {
    ElMessage.error('获取课程列表失败')
  } finally {
    loading.value = false
  }
}

const fetchCategories = async () => {
  try {
    const res = await request.get('/categories/')
    categories.value = res
  } catch (error) { }
}

const formatDate = (row, column, cellValue) => {
  if (!cellValue) return ''
  return cellValue.replace('T', ' ').substring(0, 16)
}

onMounted(() => {
  fetchCourses()
})
</script>
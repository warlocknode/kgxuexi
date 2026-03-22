from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field

# =======================
# 1. 用户与权限 Schemas
# =======================

# 新增 Token 模型，解决应用启动崩溃问题
class Token(BaseModel):
    access_token: str
    token_type: str

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    email: Optional[str] = Field(None, description="邮箱")

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, description="密码")

class UserRead(UserBase):
    id: int
    role: str
    created_at: datetime
    
    # 修复 Pydantic V2 的 ORM 配置写法
    model_config = ConfigDict(from_attributes=True)

# =======================
# 2. 知识点分类 Schemas
# =======================

class CategoryBase(BaseModel):
    name: str = Field(..., max_length=100, description="分类名称")
    parent_id: Optional[int] = Field(None, description="父级分类ID")

class CategoryCreate(CategoryBase):
    pass

class CategoryRead(BaseModel):
    id: int
    name: str
    parent_id: Optional[int]
    
    model_config = ConfigDict(from_attributes=True)

# 这是一个特殊的Schema，用于递归展示树形结构
class CategoryTree(CategoryRead):
    children: List['CategoryTree'] = [] # 子分类列表

CategoryTree.model_rebuild()

# =======================
# 3. 课程与课件 Schemas
# =======================

# --- 课件 ---
class MaterialBase(BaseModel):
    file_name: str
    file_type: Optional[str] = None

class MaterialRead(MaterialBase):
    id: int
    file_path: str
    upload_time: datetime
    
    model_config = ConfigDict(from_attributes=True)

# --- 课程 ---
class CourseBase(BaseModel):
    title: str = Field(..., max_length=200, description="课程名称")
    description: Optional[str] = None
    video_url: Optional[str] = None
    category_id: int = Field(..., description="关联知识点ID")
    suggested_duration: int = Field(default=0, description="建议时长(分钟)")

class CourseCreate(CourseBase):
    pass

class CourseRead(CourseBase):
    id: int
    created_at: datetime
    category: Optional[CategoryRead] = None
    materials: List[MaterialRead] = []
    
    model_config = ConfigDict(from_attributes=True)

# =======================
# 4. 学习进度 Schemas
# =======================

class StudyRecordCreate(BaseModel):
    course_id: int
    actual_duration: int = Field(..., gt=0, description="实际学习时长(分钟)，必须大于0")

class StudyRecordRead(BaseModel):
    id: int
    course_id: int
    actual_duration: int
    study_date: datetime
    course: Optional[CourseRead] = None
    
    model_config = ConfigDict(from_attributes=True)

# =======================
# 5. 错题本 Schemas
# =======================

# --- 错题附件 ---
class WrongQuestionFileBase(BaseModel):
    file_name: str
    file_type: Optional[str] = None

class WrongQuestionFileRead(WrongQuestionFileBase):
    id: int
    file_path: str
    upload_time: datetime
    
    model_config = ConfigDict(from_attributes=True)

# --- 错题主体 ---
class WrongQuestionBase(BaseModel):
    title: str = Field(..., description="题目标题")
    category_id: int = Field(..., description="知识点分类ID")
    error_reason: Optional[str] = None
    analysis: Optional[str] = None
    mastery_level: str = Field(default="unmastered", description="掌握状态")

class WrongQuestionCreate(WrongQuestionBase):
    pass

class WrongQuestionUpdate(BaseModel):
    title: Optional[str] = None
    category_id: Optional[int] = None
    error_reason: Optional[str] = None
    analysis: Optional[str] = None
    mastery_level: Optional[str] = None

class WrongQuestionRead(WrongQuestionBase):
    id: int
    created_at: datetime
    updated_at: datetime
    category: Optional[CategoryRead] = None
    files: List[WrongQuestionFileRead] = []
    
    model_config = ConfigDict(from_attributes=True)

# =======================
# 6. 统计与首页 Schemas
# =======================

class WrongQuestionStatItem(BaseModel):
    category_name: str
    count: int

class DashboardStats(BaseModel):
    total_study_hours: float = Field(..., description="累计学习时长(小时)")
    today_study_minutes: int = Field(..., description="今日学习时长(分钟)")
    wrong_question_stats: List[WrongQuestionStatItem] = Field(..., description="错题分布数据，用于饼图")
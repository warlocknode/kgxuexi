from datetime import datetime
from sqlalchemy import (
    create_engine, Column, Integer, String, Text, DateTime, 
    ForeignKey, Enum, Float, Boolean
)
from sqlalchemy.orm import relationship, DeclarativeBase
from enum import Enum as PyEnum

# 基础类
class Base(DeclarativeBase):
    pass

# =======================
# 1. 用户与权限管理
# =======================

class UserRole(str, PyEnum):
    ADMIN = "admin"     # 管理员：管理课程、知识点分类
    USER = "user"       # 普通用户：学习、上传错题

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False, comment="用户名")
    hashed_password = Column(String(255), nullable=False, comment="加密密码")
    role = Column(String(20), default=UserRole.USER, comment="角色: admin/user")
    email = Column(String(100), comment="邮箱，用于提醒")
    created_at = Column(DateTime, default=datetime.utcnow, comment="注册时间")

    # 关系：用户的学习记录、错题记录
    study_records = relationship("StudyRecord", back_populates="user")
    wrong_questions = relationship("WrongQuestion", back_populates="user")

# =======================
# 2. 基础数据：知识点分类 (后台管理)
# =======================

class KnowledgeCategory(Base):
    """
    知识点分类树 (如：行测 -> 资料分析 -> 增长率)
    课程和错题都关联此分类，便于统计某知识点的学习情况和错误率
    """
    __tablename__ = "knowledge_categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, comment="分类名称")
    parent_id = Column(Integer, ForeignKey("knowledge_categories.id"), nullable=True, comment="父级ID，支持多级分类")
    
    # 关系
    courses = relationship("Course", back_populates="category")
    wrong_questions = relationship("WrongQuestion", back_populates="category")
    children = relationship("KnowledgeCategory", backref="parent", remote_side=[id])

# =======================
# 3. 课程学习模块 (后台强管控)
# =======================

class Course(Base):
    """
    网课课程信息 (仅Admin可增删改)
    """
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, comment="课程名称")
    description = Column(Text, comment="课程描述")
    video_url = Column(String(500), comment="视频链接或本地路径")
    category_id = Column(Integer, ForeignKey("knowledge_categories.id"), comment="关联知识点分类")
    suggested_duration = Column(Integer, default=0, comment="建议学习时长(分钟)")
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    category = relationship("KnowledgeCategory", back_populates="courses")
    materials = relationship("CourseMaterial", back_populates="course", cascade="all, delete-orphan")
    study_records = relationship("StudyRecord", back_populates="course")

class CourseMaterial(Base):
    """
    课程课件资料 (PDF/PPT等，仅Admin管理)
    """
    __tablename__ = "course_materials"

    id = Column(Integer, primary_key=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    file_name = Column(String(255), nullable=False, comment="文件名")
    file_path = Column(String(500), nullable=False, comment="文件存储路径")
    file_type = Column(String(50), comment="文件类型: pdf/ppt/img")
    upload_time = Column(DateTime, default=datetime.utcnow)

    # 关系
    course = relationship("Course", back_populates="materials")

# =======================
# 4. 学习进度记录 (用户端操作)
# =======================

class StudyRecord(Base):
    """
    用户学习某一课程的时间记录
    """
    __tablename__ = "study_records"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    actual_duration = Column(Integer, default=0, comment="实际学习时长(分钟)")
    study_date = Column(DateTime, default=datetime.utcnow, comment="学习时间")
    
    # 关系
    user = relationship("User", back_populates="study_records")
    course = relationship("Course", back_populates="study_records")

# =======================
# 5. 易错知识点回顾模块 (用户上传)
# =======================

class MasteryLevel(str, PyEnum):
    UNMASTERED = "unmastered" # 未掌握
    REVIEWING = "reviewing"   # 复习中
    MASTERED = "mastered"     # 已掌握

class WrongQuestion(Base):
    """
    错题本记录 (用户上传)
    """
    __tablename__ = "wrong_questions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    category_id = Column(Integer, ForeignKey("knowledge_categories.id"), comment="关联知识点分类")
    
    title = Column(String(255), nullable=False, comment="题目标题/简述")
    error_reason = Column(Text, comment="错误原因分析")
    analysis = Column(Text, comment="正确解析")
    
    mastery_level = Column(String(20), default=MasteryLevel.UNMASTERED, comment="掌握程度")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    user = relationship("User", back_populates="wrong_questions")
    category = relationship("KnowledgeCategory", back_populates="wrong_questions")
    files = relationship("WrongQuestionFile", back_populates="wrong_question", cascade="all, delete-orphan")

class WrongQuestionFile(Base):
    """
    错题附件 (图片/文档)
    """
    __tablename__ = "wrong_question_files"

    id = Column(Integer, primary_key=True)
    wrong_question_id = Column(Integer, ForeignKey("wrong_questions.id"), nullable=False)
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(50), comment="文件类型: image/pdf/docx")
    upload_time = Column(DateTime, default=datetime.utcnow)

    # 关系
    wrong_question = relationship("WrongQuestion", back_populates="files")
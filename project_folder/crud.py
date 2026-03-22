# crud.py
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, and_
from datetime import datetime, timedelta
from typing import List, Optional

# 导入模型和Schemas
import models
import schemas

# =======================
# 1. 用户管理
# =======================

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def create_user(db: Session, user: schemas.UserCreate):
    # 在实际项目中，这里应该使用 passlib 对密码进行哈希加密
    # 这里为了演示方便，暂时明文存储（生产环境绝对禁止）
    fake_hashed_password = user.password + "notreallyhashed" 
    db_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=fake_hashed_password,
# role=models.UserRole.USER  <-- 把这行注释掉
        role=models.UserRole.ADMIN   # <-- 改成强制赋予管理员角色！
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# =======================
# 2. 知识点分类
# =======================

def get_categories(db: Session):
    return db.query(models.KnowledgeCategory).all()

def create_category(db: Session, category: schemas.CategoryCreate):
    db_cat = models.KnowledgeCategory(**category.model_dump())
    db.add(db_cat)
    db.commit()
    db.refresh(db_cat)
    return db_cat

# =======================
# 3. 课程管理
# =======================

def create_course(db: Session, course: schemas.CourseCreate):
    db_course = models.Course(**course.model_dump())
    db.add(db_course)
    db.commit()
    db.refresh(db_course)
    return db_course

def get_courses(db: Session, skip: int = 0, limit: int = 100):
    # 使用 joinedload 预加载关联数据，避免 N+1 查询问题
    return db.query(models.Course)\
             .options(joinedload(models.Course.category), joinedload(models.Course.materials))\
             .offset(skip).limit(limit).all()

# =======================
# 4. 学习记录
# =======================

def create_study_record(db: Session, user_id: int, record: schemas.StudyRecordCreate):
    db_record = models.StudyRecord(**record.model_dump(), user_id=user_id)
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record

# =======================
# 5. 错题本管理
# =======================

def create_wrong_question(db: Session, user_id: int, question: schemas.WrongQuestionCreate):
    db_q = models.WrongQuestion(**question.model_dump(), user_id=user_id)
    db.add(db_q)
    db.commit()
    db.refresh(db_q)
    return db_q

def get_wrong_questions_by_user(db: Session, user_id: int, skip: int = 0, limit: int = 20):
    return db.query(models.WrongQuestion)\
             .filter(models.WrongQuestion.user_id == user_id)\
             .options(joinedload(models.WrongQuestion.category), joinedload(models.WrongQuestion.files))\
             .offset(skip).limit(limit).all()

def add_file_to_wrong_question(db: Session, question_id: int, file_data: dict):
    db_file = models.WrongQuestionFile(wrong_question_id=question_id, **file_data)
    db.add(db_file)
    db.commit()
    db.refresh(db_file)
    return db_file

# =======================
# 6. 首页统计 (核心需求)
# =======================

def get_dashboard_stats(db: Session, user_id: int):
    # 1. 累计学习时长 (分钟 -> 小时)
    total_minutes = db.query(func.sum(models.StudyRecord.actual_duration))\
                      .filter(models.StudyRecord.user_id == user_id)\
                      .scalar() or 0
    total_hours = round(total_minutes / 60, 1)

    # 2. 今日学习时长
    today = datetime.utcnow().date()
    today_start = datetime(today.year, today.month, today.day)
    today_minutes = db.query(func.sum(models.StudyRecord.actual_duration))\
                      .filter(and_(
                          models.StudyRecord.user_id == user_id,
                          models.StudyRecord.study_date >= today_start
                      )).scalar() or 0
    
    # 3. 易错题知识点分布 (用于饼图)
    # 查询逻辑：按 category_id 分组统计数量，并获取分类名称
    stats_data = db.query(
        models.KnowledgeCategory.name.label('category_name'),
        func.count(models.WrongQuestion.id).label('count')
    ).join(models.WrongQuestion, models.KnowledgeCategory.id == models.WrongQuestion.category_id)\
     .filter(models.WrongQuestion.user_id == user_id)\
     .group_by(models.KnowledgeCategory.name)\
     .all()

    # 转换为 Schemas 格式
    stat_list = [schemas.WrongQuestionStatItem(category_name=r.category_name, count=r.count) for r in stats_data]

    return schemas.DashboardStats(
        total_study_hours=total_hours,
        today_study_minutes=today_minutes,
        wrong_question_stats=stat_list
    )
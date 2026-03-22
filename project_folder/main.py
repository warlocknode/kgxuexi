import os
import shutil
from datetime import datetime, timedelta
from typing import List
from fastapi import Depends, FastAPI, HTTPException, status, UploadFile, File
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from fastapi.openapi.docs import get_swagger_ui_html
# 导入我们之前编写的模块
import models, schemas, crud
from database import SessionLocal, engine

# =======================
# 1. 初始化与配置
# =======================

models.Base.metadata.create_all(bind=engine)

# 将原来的 app = FastAPI(title="学习与错题管理系统 API") 改成这样：
app = FastAPI(title="学习与错题管理系统 API", docs_url=None)
@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui_html():
    return get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=app.title + " - Swagger UI",
        oauth2_redirect_url=app.swagger_ui_oauth2_redirect_url,
        # 使用国内 staticfile CDN
        swagger_js_url="https://cdn.staticfile.net/swagger-ui/5.11.0/swagger-ui-bundle.min.js",
        swagger_css_url="https://cdn.staticfile.net/swagger-ui/5.11.0/swagger-ui.min.css",
    )
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=UPLOAD_DIR), name="static")

SECRET_KEY = "a_very_secret_key_that_should_be_in_env" 
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# =======================
# 2. 认证与授权工具函数
# =======================

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无效的认证凭证",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = crud.get_user_by_username(db, username=username)
    if user is None:
        raise credentials_exception
    return user

async def get_current_admin(current_user: models.User = Depends(get_current_user)):
    if current_user.role != models.UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="权限不足：仅管理员可操作")
    return current_user

# =======================
# 3. API 路由
# =======================

# --- 认证接口 ---

@app.post("/token", response_model=schemas.Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.get_user_by_username(db, username=form_data.username)
    if not user or user.hashed_password != form_data.password + "notreallyhashed":
        raise HTTPException(status_code=400, detail="用户名或密码错误")
    
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/users/register", response_model=schemas.UserRead)
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_username(db, username=user.username)
    if db_user:
        raise HTTPException(status_code=400, detail="用户名已存在")
    return crud.create_user(db=db, user=user)

# --- 通用数据获取 ---

@app.get("/categories/", response_model=List[schemas.CategoryRead])
def read_categories(db: Session = Depends(get_db)):
    return crud.get_categories(db)

@app.get("/courses/", response_model=List[schemas.CourseRead])
def read_courses(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    courses = crud.get_courses(db, skip=skip, limit=limit)
    return courses

# --- 管理员接口 ---

@app.post("/admin/categories/", response_model=schemas.CategoryRead)
def create_category(category: schemas.CategoryCreate, db: Session = Depends(get_db), admin: models.User = Depends(get_current_admin)):
    return crud.create_category(db, category)

@app.post("/admin/courses/", response_model=schemas.CourseRead)
def create_course(course: schemas.CourseCreate, db: Session = Depends(get_db), admin: models.User = Depends(get_current_admin)):
    return crud.create_course(db, course)

# 修改：添加 course_id 并将课件信息存入数据库
@app.post("/admin/courses/{course_id}/materials/", response_model=schemas.MaterialRead)
async def upload_course_material(
    course_id: int, 
    file: UploadFile = File(...), 
    db: Session = Depends(get_db), 
    admin: models.User = Depends(get_current_admin)
):
    # 确保存储文件名不冲突
    file_location = f"{UPLOAD_DIR}/course_{course_id}_{file.filename}"
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # 存入数据库
    db_material = models.CourseMaterial(
        course_id=course_id,
        file_name=file.filename,
        file_path=f"/static/course_{course_id}_{file.filename}",
        file_type=file.content_type
    )
    db.add(db_material)
    db.commit()
    db.refresh(db_material)
    
    return db_material

# --- 用户行为接口 ---

@app.get("/users/me/dashboard", response_model=schemas.DashboardStats)
def get_dashboard(current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.get_dashboard_stats(db, user_id=current_user.id)

@app.post("/users/me/study-records/", response_model=schemas.StudyRecordRead)
def create_study_record(record: schemas.StudyRecordCreate, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.create_study_record(db, user_id=current_user.id, record=record)

@app.post("/users/me/wrong-questions/", response_model=schemas.WrongQuestionRead)
def create_wrong_question(question: schemas.WrongQuestionCreate, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.create_wrong_question(db, user_id=current_user.id, question=question)

@app.get("/users/me/wrong-questions/", response_model=List[schemas.WrongQuestionRead])
def read_wrong_questions(skip: int = 0, limit: int = 20, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.get_wrong_questions_by_user(db, user_id=current_user.id, skip=skip, limit=limit)

@app.post("/users/me/wrong-questions/{q_id}/files/", response_model=schemas.WrongQuestionFileRead)
async def upload_wrong_question_file(q_id: int, file: UploadFile = File(...), current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    question = db.query(models.WrongQuestion).filter(models.WrongQuestion.id == q_id, models.WrongQuestion.user_id == current_user.id).first()
    if not question:
        raise HTTPException(status_code=404, detail="错题不存在或无权访问")

    file_location = f"{UPLOAD_DIR}/wrong_{q_id}_{file.filename}"
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    file_data = {
        "file_name": file.filename,
        "file_path": f"/static/wrong_{q_id}_{file.filename}",
        "file_type": file.content_type
    }
    return crud.add_file_to_wrong_question(db, question_id=q_id, file_data=file_data)
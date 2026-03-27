from fastapi import FastAPI, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Base, User
from schemas import UserCreate, TaskCreate, TaskUpdate, CommentCreate, TaskOut, CommentOut
from repos import TaskRepository, CommentRepository
from auth import create_access_token, get_current_user, authenticate_user, get_password_hash
from typing import List
from fastapi import Form

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Task Manager API", version="1.0")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class TaskNotFound(Exception):
    pass

class CommentNotFound(Exception):
    pass

@app.exception_handler(TaskNotFound)
async def task_not_found_handler(request: Request, exc: TaskNotFound):
    return {
        "error": {
            "code": "TASK_NOT_FOUND",
            "message": "Задача не найдена или доступ запрещён"
        }
    }

@app.exception_handler(CommentNotFound)
async def comment_not_found_handler(request: Request, exc: CommentNotFound):
    return {
        "error": {
            "code": "COMMENT_NOT_FOUND",
            "message": "Комментарий не найден"
        }
    }

# 🔹 Корневой маршрут — теперь работает
@app.get("/")
def root():
    return {"service": "Task Management System"}

@app.post("/auth/register", response_model=dict)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.username == user_data.username).first()
    if existing:
        raise HTTPException(400, "Пользователь уже существует")
    hashed = get_password_hash(user_data.password)
    new_user = User(username=user_data.username, hashed_password=hashed)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"id": new_user.id, "username": new_user.username}

@app.post("/auth/login")
def login(
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = authenticate_user(db, username, password)
    if not user:
        raise HTTPException(401, "Неверный логин или пароль")
    token = create_access_token({"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}

@app.post("/v1/tasks", response_model=TaskOut, status_code=201)
def create_task(task_data: TaskCreate, db: Session = Depends(get_db), user = Depends(get_current_user)):
    repo = TaskRepository(db)
    task = repo.create_task(task_data, user.id)
    return task

@app.get("/v1/tasks/{task_id}", response_model=TaskOut)
def get_task(task_id: str, db: Session = Depends(get_db), user = Depends(get_current_user)):
    repo = TaskRepository(db)
    task = repo.get_task(task_id, user.id)
    if not task:
        raise TaskNotFound()
    return task

@app.post("/v1/tasks/{task_id}/comments", response_model=CommentOut, status_code=201)
def add_comment(
    task_id: str,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    user = Depends(get_current_user)
):
    repo = TaskRepository(db)
    task = repo.get_task(task_id, user.id)
    if not task:
        raise TaskNotFound()

    comm_repo = CommentRepository(db)
    comment = comm_repo.create_comment(comment_data, task_id, user.id)
    return comment

@app.get("/v1/tasks/{task_id}/comments", response_model=List[CommentOut])
def list_comments(
    task_id: str,
    db: Session = Depends(get_db),
    user = Depends(get_current_user)
):
    repo = TaskRepository(db)
    task = repo.get_task(task_id, user.id)
    if not task:
        raise TaskNotFound()

    comm_repo = CommentRepository(db)
    comments = comm_repo.get_comments(task_id)
    return comments
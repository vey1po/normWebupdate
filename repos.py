from sqlalchemy.orm import Session
from models import Task, Comment, User
from schemas import TaskCreate, TaskUpdate, CommentCreate
from datetime import datetime

class TaskRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_task(self, task_data: TaskCreate, owner_id: str):
        task = Task(
            name=task_data.name,
            details=task_data.details,
            priority=task_data.priority.value,
            owner_id=owner_id
        )
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task

    def get_task(self, task_id: str, owner_id: str):
        return self.db.query(Task).filter(Task.id == task_id, Task.owner_id == owner_id).first()

    def update_task(self, task_id: str, owner_id: str, update_data: TaskUpdate):
        task = self.get_task(task_id, owner_id)
        if not task:
            return None
        for k, v in update_data.model_dump(exclude_unset=True).items():
            setattr(task, k, v)
        task.modified_date = datetime.utcnow()
        self.db.commit()
        return task

    def delete_task(self, task_id: str, owner_id: str):
        task = self.get_task(task_id, owner_id)
        if not task:
            return False
        self.db.delete(task)
        self.db.commit()
        return True

class CommentRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_comment(self, comment_data: CommentCreate, task_id: str, author_id: str):
        comment = Comment(
            text=comment_data.text,
            task_id=task_id,
            author_id=author_id
        )
        self.db.add(comment)
        self.db.commit()
        self.db.refresh(comment)
        return comment

    def get_comments(self, task_id: str):
        return self.db.query(Comment).filter(Comment.task_id == task_id).order_by(Comment.created_at.desc()).all()
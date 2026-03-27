import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from unittest.mock import Mock
from schemas import TaskCreate  # или pydnews — как у вас называется
from repos import TaskRepository
from models import Task

def test_create_task():
    mock_db = Mock()
    repo = TaskRepository(mock_db)

    task_data = TaskCreate(name="Test", priority="medium")
    mock_db.add.return_value = None
    mock_db.commit.return_value = None
    mock_db.refresh.side_effect = lambda x: setattr(x, 'id', '123')

    result = repo.create_task(task_data, "user1")

    assert result.name == "Test"
    assert result.owner_id == "user1"
    mock_db.add.assert_called_once()
    mock_db.commit.assert_called_once()
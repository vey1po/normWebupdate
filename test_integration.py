import requests
import time
import json

BASE = "http://127.0.0.1:8000"

def test_full_flow():
    print("1. Регистрация нового пользователя...")
    reg = requests.post(f"{BASE}/auth/register", json={
        "username": "testuser",
        "password": "pass123"
    })
    assert reg.status_code == 200, f"Регистрация провалена: {reg.text}"
    print("Регистрация успешна")

    print("2. Вход в систему...")
    login = requests.post(f"{BASE}/auth/login", data={
        "username": "testuser",
        "password": "pass123"
    })
    assert login.status_code == 200, f"Логин провален: {login.text}"
    token = login.json()["access_token"]
    print("Вход успешен")

    headers = {"Authorization": f"Bearer {token}"}

    print("3. Создание задачи...")
    task_resp = requests.post(f"{BASE}/v1/tasks", json={"name": "Test task"}, headers=headers)
    assert task_resp.status_code == 201, f"Создание задачи провалено: {task_resp.text}"
    task_id = task_resp.json()["id"]
    print(f"Задача создана: ID = {task_id}")

    print("4. Добавление комментария к задаче...")
    comment_resp = requests.post(
        f"{BASE}/v1/tasks/{task_id}/comments",
        json={"text": "Первый комментарий"},
        headers=headers
    )
    assert comment_resp.status_code == 201, f"Комментарий не создан: {comment_resp.text}"
    print("Комментарий добавлен")

    print("5. Получение списка комментариев...")
    comments_resp = requests.get(f"{BASE}/v1/tasks/{task_id}/comments", headers=headers)
    assert comments_resp.status_code == 200
    comments = comments_resp.json()
    assert len(comments) == 1
    assert comments[0]["text"] == "Первый комментарий"
    print("Комментарии получены")

    print("Все интеграционные тесты пройдены")

if __name__ == "__main__":
    test_full_flow()

    login = requests.post(
    f"{BASE}/auth/login",
    data={"username": "testuser", "password": "pass123"}  # ← это правильно для Form
)
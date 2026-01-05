import os
import sqlite3
from typing import Optional, List
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

# Pydantic модели
class TodoCreate(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False


class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


class TodoResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    completed: bool

    class Config:
        from_attributes = True

# Путь к базе данных
DB_PATH = "/app/data/todo.db"
DB_DIR = os.path.dirname(DB_PATH)


def init_db():
    """Создает директорию для БД и таблицу todos, если они не существуют"""
    # Создаем директорию для базы данных, если её нет
    os.makedirs(DB_DIR, exist_ok=True)
    
    # Подключаемся к базе данных
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Создаем таблицу todos, если она не существует
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            completed BOOLEAN DEFAULT FALSE
        )
    """)
    
    conn.commit()
    conn.close()


@app.on_event("startup")
async def startup_event():
    """Инициализация базы данных при старте приложения"""
    init_db()


def get_db_connection():
    """Создает и возвращает соединение с базой данных"""
    return sqlite3.connect(DB_PATH)


# CRUD эндпоинты

@app.post("/items", response_model=TodoResponse, status_code=201)
async def create_item(todo: TodoCreate):
    """Создать новую задачу"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO todos (title, description, completed)
        VALUES (?, ?, ?)
    """, (todo.title, todo.description, todo.completed))
    
    item_id = cursor.lastrowid
    conn.commit()
    
    cursor.execute("SELECT * FROM todos WHERE id = ?", (item_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return TodoResponse(
            id=row[0],
            title=row[1],
            description=row[2],
            completed=bool(row[3])
        )
    raise HTTPException(status_code=500, detail="Failed to create item")


@app.get("/items", response_model=List[TodoResponse])
async def get_items():
    """Получить список всех задач"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM todos ORDER BY id")
    rows = cursor.fetchall()
    conn.close()
    
    return [
        TodoResponse(
            id=row[0],
            title=row[1],
            description=row[2],
            completed=bool(row[3])
        )
        for row in rows
    ]


@app.get("/items/{item_id}", response_model=TodoResponse)
async def get_item(item_id: int):
    """Получить задачу по ID"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM todos WHERE id = ?", (item_id,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        raise HTTPException(status_code=404, detail="Item not found")
    
    return TodoResponse(
        id=row[0],
        title=row[1],
        description=row[2],
        completed=bool(row[3])
    )


@app.put("/items/{item_id}", response_model=TodoResponse)
async def update_item(item_id: int, todo: TodoUpdate):
    """Обновить задачу"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Проверяем существование задачи
    cursor.execute("SELECT * FROM todos WHERE id = ?", (item_id,))
    existing = cursor.fetchone()
    
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail="Item not found")
    
    # Формируем запрос на обновление только переданных полей
    update_fields = []
    values = []
    
    if todo.title is not None:
        update_fields.append("title = ?")
        values.append(todo.title)
    
    if todo.description is not None:
        update_fields.append("description = ?")
        values.append(todo.description)
    
    if todo.completed is not None:
        update_fields.append("completed = ?")
        values.append(todo.completed)
    
    if not update_fields:
        # Если ничего не передано для обновления, возвращаем существующую запись
        conn.close()
        return TodoResponse(
            id=existing[0],
            title=existing[1],
            description=existing[2],
            completed=bool(existing[3])
        )
    
    values.append(item_id)
    query = f"UPDATE todos SET {', '.join(update_fields)} WHERE id = ?"
    cursor.execute(query, values)
    conn.commit()
    
    # Получаем обновленную запись
    cursor.execute("SELECT * FROM todos WHERE id = ?", (item_id,))
    row = cursor.fetchone()
    conn.close()
    
    return TodoResponse(
        id=row[0],
        title=row[1],
        description=row[2],
        completed=bool(row[3])
    )


@app.delete("/items/{item_id}", status_code=204)
async def delete_item(item_id: int):
    """Удалить задачу"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Проверяем существование задачи
    cursor.execute("SELECT * FROM todos WHERE id = ?", (item_id,))
    existing = cursor.fetchone()
    
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail="Item not found")
    
    cursor.execute("DELETE FROM todos WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    
    return None


@app.get("/")
async def root():
    """Корневой эндпоинт"""
    return {"message": "ToDo API is running"}


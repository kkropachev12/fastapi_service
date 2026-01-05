import os
import sqlite3
import secrets
import string
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

app = FastAPI()

# Путь к базе данных
DB_PATH = "/app/data/shorturl.db"
DB_DIR = os.path.dirname(DB_PATH)

# Длина короткого ID
SHORT_ID_LENGTH = 8


def generate_short_id() -> str:
    """Генерирует уникальный короткий ID"""
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(SHORT_ID_LENGTH))


def init_db():
    """Создает директорию для БД и таблицу urls, если они не существуют"""
    # Создаем директорию для базы данных, если её нет
    os.makedirs(DB_DIR, exist_ok=True)
    
    # Подключаемся к базе данных
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Создаем таблицу urls, если она не существует
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            short_id TEXT PRIMARY KEY,
            full_url TEXT NOT NULL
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


# Pydantic модели
class UrlRequest(BaseModel):
    url: str


class ShortUrlResponse(BaseModel):
    short_id: str
    short_url: str
    full_url: str


class StatsResponse(BaseModel):
    short_id: str
    full_url: str


@app.post("/shorten", response_model=ShortUrlResponse, status_code=201)
async def shorten_url(request: UrlRequest):
    """Создает короткую ссылку для переданного URL"""
    try:
        # Валидация URL
        if not request.url or not request.url.startswith(('http://', 'https://')):
            raise HTTPException(status_code=400, detail="Invalid URL format. URL must start with http:// or https://")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Генерируем уникальный short_id
        max_attempts = 10
        short_id = None
        
        for _ in range(max_attempts):
            candidate_id = generate_short_id()
            cursor.execute("SELECT short_id FROM urls WHERE short_id = ?", (candidate_id,))
            if not cursor.fetchone():
                short_id = candidate_id
                break
        
        if not short_id:
            conn.close()
            raise HTTPException(status_code=500, detail="Failed to generate unique short ID")
        
        # Сохраняем в базу данных
        cursor.execute("INSERT INTO urls (short_id, full_url) VALUES (?, ?)", (short_id, request.url))
        conn.commit()
        conn.close()
        
        # Формируем короткий URL (предполагаем, что сервис доступен по базовому URL)
        # В реальном приложении можно использовать request.base_url
        short_url = f"/{short_id}"
        
        return ShortUrlResponse(
            short_id=short_id,
            short_url=short_url,
            full_url=request.url
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/stats/{short_id}", response_model=StatsResponse)
async def get_stats(short_id: str):
    """Получить статистику по короткой ссылке"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT short_id, full_url FROM urls WHERE short_id = ?", (short_id,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            raise HTTPException(status_code=404, detail="Short URL not found")
        
        return StatsResponse(
            short_id=row[0],
            full_url=row[1]
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/{short_id}")
async def redirect_to_url(short_id: str):
    """Редирект на полный URL по короткому ID"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT full_url FROM urls WHERE short_id = ?", (short_id,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            raise HTTPException(status_code=404, detail="Short URL not found")
        
        full_url = row[0]
        return RedirectResponse(url=full_url, status_code=302)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/")
async def root():
    """Корневой эндпоинт"""
    return {"message": "ShortURL API is running"}


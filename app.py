from fastapi import FastAPI, Query
from db import get_connection

app = FastAPI()

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "Recipes API running"}

@app.get("/api/recipes")
def get_recipes(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100)
):
    offset = (page - 1) * limit

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)


    cursor.execute(
        "SELECT * FROM recipes ORDER BY rating DESC LIMIT %s OFFSET %s",
        (limit, offset)
    )
    data = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) AS total FROM recipes")
    total = cursor.fetchone()["total"]

    cursor.close()
    conn.close()

    return {
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": (total + limit - 1) // limit,
        "data": data
    }

@app.get("/api/recipes/search")
def get_recipes(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    cuisine: str = None,
    min_calories: int = None,
    max_total_time: int = None,
    min_rating: float = None,
    title: str = None
):
    offset = (page - 1) * limit

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = "SELECT * FROM recipes WHERE 1=1"
    params = []

    
    if cuisine:
        query += " AND cuisine = %s"
        params.append(cuisine)

    if min_calories:
        query += " AND calories >= %s"
        params.append(min_calories)

    if max_total_time:
        query += " AND total_time <= %s"
        params.append(max_total_time)

    if min_rating:
        query += " AND rating >= %s"
        params.append(min_rating)

    if title:
        query += " AND title LIKE %s"
        params.append(f"%{title}%")

    
    query += " ORDER BY rating IS NULL, rating DESC LIMIT %s OFFSET %s"
    params.extend([limit, offset])

    cursor.execute(query, tuple(params))
    data = cursor.fetchall()

    count_query = "SELECT COUNT(*) AS total FROM recipes WHERE 1=1"
    count_params = []

    if cuisine:
        count_query += " AND cuisine = %s"
        count_params.append(cuisine)

    if min_calories:
        count_query += " AND calories >= %s"
        count_params.append(min_calories)

    if max_total_time:
        count_query += " AND total_time <= %s"
        count_params.append(max_total_time)

    if min_rating:
        count_query += " AND rating >= %s"
        count_params.append(min_rating)

    if title:
        count_query += " AND title LIKE %s"
        count_params.append(f"%{title}%")

    cursor.execute(count_query, tuple(count_params))
    total = cursor.fetchone()["total"]

    cursor.close()
    conn.close()

    return {
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": (total + limit - 1) // limit,
        "data": data
    }

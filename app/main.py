from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import requests

app = FastAPI()


class Post(BaseModel):
    userId: int
    id: Optional[int] = None
    title: str
    body: str


class PostCreate(BaseModel):
    userId: int
    title: str
    body: str


BASE_URL = "https://jsonplaceholder.typicode.com"


@app.get("/")
def root():
    """Root endpoint"""
    return {"message": "Posts API - FastAPI"}


@app.get("/posts", response_model=List[Post])
def get_all_posts(limit: int = 10):
    """GET - List all posts"""
    try:
        response = requests.get(f"{BASE_URL}/posts", timeout=10)

        if response.status_code != 200:
            raise HTTPException(
                status_code=500,
                detail="An error occurred in the external API.",
            )

        posts = response.json()
        return posts[:limit]

    except requests.RequestException as exception:
        raise HTTPException(
            status_code=503, detail=f"Service unavailable: {str(exception)}"
        )


@app.get("/posts/{post_id}", response_model=Post)
def get_post_by_id(post_id: int):
    """GET - Search for post by ID"""
    if post_id <= 0:
        raise HTTPException(status_code=422, detail="Invalid ID.")

    try:
        response = requests.get(f"{BASE_URL}/posts/{post_id}", timeout=10)

        if response.status_code == 404:
            raise HTTPException(status_code=404, detail="Post not found.")

        if response.status_code != 200:
            raise HTTPException(
                status_code=500,
                detail="An error occurred in the external API.",
            )

        return response.json()

    except requests.RequestException as exception:
        raise HTTPException(
            status_code=503, detail=f"Service unavailable: {str(exception)}"
        )


@app.post("/posts", response_model=Post, status_code=201)
def create_post(post: PostCreate):
    """POST - Create new post"""
    if not post.title or not post.body:
        raise HTTPException(
            status_code=400, detail="The title and body cannot be empty."
        )

    try:
        response = requests.post(
            url=f"{BASE_URL}/posts", json=post.model_dump(), timeout=10
        )

        if response.status_code != 201:
            raise HTTPException(
                status_code=500,
                detail="An error occurred in the external API.",
            )

        return response.json()

    except requests.RequestException as exception:
        raise HTTPException(
            status_code=503, detail=f"Service unavailable: {str(exception)}"
        )

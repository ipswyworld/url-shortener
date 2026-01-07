from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
import redis
import os

from core.database import get_db, URLModel, engine, Base
from app.utils import encode_base62
from pydantic import BaseModel

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Scalable URL Shortener")

# Redis for caching
redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=6379,
    decode_responses=True
)

class URLCreate(BaseModel):
    url: str

@app.post("/shorten")
def shorten_url(payload: URLCreate, db: Session = Depends(get_db)):
    # 1. Save to DB to get the auto-increment ID
    db_url = URLModel(original_url=payload.url)
    db.add(db_url)
    db.commit()
    db.refresh(db_url)
    
    # 2. Generate short code from ID
    short_code = encode_base62(db_url.id)
    db_url.short_code = short_code
    db.commit()
    
    # 3. Cache it
    redis_client.set(short_code, payload.url, ex=3600)
    
    return {"short_url": f"http://localhost:8000/{short_code}"}

@app.get("/{short_code}")
def redirect_to_url(short_code: str, db: Session = Depends(get_db)):
    # 1. Check cache first
    cached_url = redis_client.get(short_code)
    if cached_url:
        return RedirectResponse(url=cached_url)
    
    # 2. Check DB
    db_url = db.query(URLModel).filter(URLModel.short_code == short_code).first()
    if not db_url:
        raise HTTPException(status_code=404, detail="URL not found")
    
    # 3. Update cache
    redis_client.set(short_code, db_url.original_url, ex=3600)
    
    return RedirectResponse(url=db_url.original_url)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

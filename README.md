# Scalable URL Shortener

A high-performance URL shortening service designed for scale. This project focuses on efficient encoding, database indexing, and multi-level caching.

## Key Features
- **Base62 Encoding**: Custom algorithm to transform auto-incrementing IDs into short, URL-safe strings.
- **Redis Caching**: Sub-millisecond redirection by caching hot URLs in memory.
- **Relational Integrity**: PostgreSQL ensures durability and consistency of original vs. short mappings.
- **Scalable Design**: Separated API, Database, and Cache layers.

## Tech Stack
- **Language**: Python 3.9+
- **Framework**: FastAPI
- **Database**: PostgreSQL (SQLAlchemy ORM)
- **Cache**: Redis
- **Containerization**: Docker

## Design Decisions (Interview Talking Points)
1.  **Why Base62?** It uses 0-9, a-z, and A-Z, providing 62^N combinations while remaining human-readable and URL-safe.
2.  **ID-based Generation**: Instead of hashing the URL (which can lead to collisions), we use the database's primary key as the source of truth for the short code.
3.  **Caching Strategy**: Read-through caching is implemented. On redirect, we check Redis first. On cache miss, we check Postgres and then populate Redis.

## How to Run
```bash
docker-compose up --build
```
Create a short URL:
```bash
curl -X POST "http://localhost:8000/shorten" -H "Content-Type: application/json" -d '{"url": "https://www.google.com"}'
```
Redirect:
```bash
# Visit the short_url returned in the browser or via curl
```

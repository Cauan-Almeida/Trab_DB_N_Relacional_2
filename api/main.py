from fastapi import FastAPI, Request, Response, HTTPException
import redis
import os
import time
import json

app = FastAPI()

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = os.getenv("REDIS_PORT", 6379)

# Connect to Redis
redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0, decode_responses=True)

RATE_LIMIT = 5
RATE_LIMIT_WINDOW = 60 # seconds

@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    # Only apply to specific routes or all? Let's apply to all for simplicity in this exercise
    client_ip = request.client.host
    redis_key = f"rate_limit:{client_ip}"
    
    # Increment the counter
    current_count = redis_client.incr(redis_key)
    
    # If it's the first request, set the expiration
    if current_count == 1:
        redis_client.expire(redis_key, RATE_LIMIT_WINDOW)
        
    if current_count > RATE_LIMIT:
        return Response(content="Too Many Requests", status_code=429)
        
    response = await call_next(request)
    return response

@app.get("/data")
async def get_data(response: Response):
    cache_key = "my_data"
    
    # Try to get from cache
    cached_data = redis_client.get(cache_key)
    
    if cached_data:
        response.headers["X-Cache"] = "HIT"
        return {"data": cached_data, "source": "cache"}
        
    # Simulate work
    time.sleep(2)
    data = "This is some expensive data to compute!"
    
    # Store in cache with 30s TTL
    redis_client.setex(cache_key, 30, data)
    
    response.headers["X-Cache"] = "MISS"
    return {"data": data, "source": "computed"}

@app.post("/job")
async def create_job(task_name: str):
    job = {
        "task": task_name,
        "timestamp": time.time()
    }
    # Push to queue
    redis_client.lpush("job_queue", json.dumps(job))
    return {"status": "Job added to queue", "job": job}

@app.get("/")
def read_root():
    return {"message": "Hello World"}

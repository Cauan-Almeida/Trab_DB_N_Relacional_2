import redis
import os
import json
import time

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = os.getenv("REDIS_PORT", 6379)

def main():
    print("Worker starting... Connecting to Redis at", REDIS_HOST)
    redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0, decode_responses=True)
    
    # Check connection
    try:
        redis_client.ping()
        print("Connected to Redis gracefully.")
    except redis.ConnectionError:
        print("Could not connect to Redis.")
        return

    print("Waiting for jobs on 'job_queue'...")
    while True:
        try:
            # BRPOP blocks until an item is available in the list
            # Returns a tuple: (list_name, item)
            # Timeout 0 means wait indefinitely
            result = redis_client.brpop("job_queue", timeout=0)
            
            if result:
                queue_name, job_data_str = result
                job_data = json.loads(job_data_str)
                
                print(f"[x] Received job from {queue_name}: {job_data['task']}")
                print(f"    Processing...")
                
                # Simulate work processing
                time.sleep(3) 
                
                print(f"    Done processing: {job_data['task']}")
        except Exception as e:
            print(f"Error processing job: {e}")
            time.sleep(1) # wait a bit before retrying in case of redis crash

if __name__ == "__main__":
    main()

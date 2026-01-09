import redis 
import os
from dotenv import load_dotenv

load_dotenv()

redis_client = redis.Redis(host=os.getenv("REDIS HOST"),port=os.getenv("REDIS_PORT"))



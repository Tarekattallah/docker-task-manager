
import os
import json

import redis

CACHE_KEY = "taskflow:tasks"
CACHE_TTL = int(os.getenv("CACHE_TTL", "60"))

client = redis.Redis(
    host=os.getenv("REDIS_HOST", "taskflow-redis"),
    port=int(os.getenv("REDIS_PORT", "6379")),
    decode_responses=True,
    socket_connect_timeout=1,
    socket_timeout=1
)


def get_cached_tasks():
    try:
        data = client.get(CACHE_KEY)

        if data is not None:
            return json.loads(data)

    except (redis.RedisError, ValueError):
        pass

    return None


def cache_tasks(tasks):
    try:
        client.setex(
            CACHE_KEY,
            CACHE_TTL,
            json.dumps(tasks)
        )

    except redis.RedisError:
        pass


def invalidate_tasks():
    try:
        client.delete(CACHE_KEY)

    except redis.RedisError:
        pass


def redis_health():
    try:
        return bool(client.ping())

    except redis.RedisError:
        return False

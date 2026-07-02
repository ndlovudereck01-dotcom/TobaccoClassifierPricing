import redis
from django.conf import settings

def get_redis_client():
    """Return a Redis client using the default connection."""
    return redis.Redis.from_url(settings.CACHES['default']['LOCATION'])
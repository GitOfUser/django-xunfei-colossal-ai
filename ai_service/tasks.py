from celery import shared_task
from django.core.cache import cache

@shared_task
def async_spark_request(user_id, messages):
    """异步处理星火API请求"""
    # 简化实现，实际需要调用SparkClient
    result = {"response": "异步处理完成", "messages": messages}
    cache.set(f"async_result:{user_id}", result)
    return result
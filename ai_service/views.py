from django.http import JsonResponse
from django.core.cache import cache
from .utils import SparkStreamClient, generate_sign, verify_timestamp
from .model_router import ModelRouter
from .tasks import async_spark_request

def spark_chat(request):
    """处理星火API聊天请求"""
    user_id = request.session.get("uid", "anonymous")
    query = request.POST.get("query", "")
    
    if not query:
        return JsonResponse({"error": "查询内容不能为空"}, status=400)
    
    # 获取聊天历史
    history = cache.get(f"chat_history:{user_id}", [])
    messages = history[-10:] + [{"role": "user", "content": query}]
    
    # 保存聊天历史
    history.append({"role": "user", "content": query})
    cache.set(f"chat_history:{user_id}", history, timeout=3600)
    
    # 使用模型路由器分发请求
    router = ModelRouter()
    result = router.dispatch(query, request.user)
    
    return JsonResponse(result)

def verify_request(request):
    """验证请求签名和时间戳"""
    params = request.GET.dict()
    timestamp = params.get("timestamp")
    sign = params.get("sign")
    
    if not timestamp or not sign:
        return JsonResponse({"error": "缺少必要参数"}, status=400)
    
    if not verify_timestamp(int(timestamp)):
        return JsonResponse({"error": "时间戳过期"}, status=401)
    
    # 验证签名
    secret = "your_secret_key"
    expected_sign = generate_sign(params, secret)
    if sign != expected_sign:
        return JsonResponse({"error": "签名验证失败"}, status=401)
    
    return JsonResponse({"status": "success"})

def async_chat(request):
    """异步处理聊天请求"""
    user_id = request.session.get("uid", "anonymous")
    query = request.POST.get("query", "")
    
    if not query:
        return JsonResponse({"error": "查询内容不能为空"}, status=400)
    
    messages = [{"role": "user", "content": query}]
    async_spark_request.delay(user_id, messages)
    
    return JsonResponse({"status": "async_started"})
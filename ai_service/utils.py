import websocket
import json
import hashlib
import time
import threading
from django_redis import get_redis_connection
from django.core.cache import cache

class SparkStreamClient:
    def __init__(self, user_id):
        self.user_id = user_id
        self.redis = get_redis_connection("ws")
        self.ws_url = self._build_auth_url(user_id)
    
    def _build_auth_url(self, user_id):
        # 这里需要根据讯飞星火API文档构建认证URL
        # 实际使用时需要替换为真实的APPID、APISecret、APIKey
        app_id = "your_app_id"
        api_key = "your_api_key"
        api_secret = "your_api_secret"
        # 简化实现，实际需要根据官方文档生成认证URL
        return f"wss://spark-api.xf-yun.com/v1.1/chat?appid={app_id}&userid={user_id}"
    
    def _build_payload(self, messages):
        return {
            "header": {
                "app_id": "your_app_id",
                "uid": self.user_id
            },
            "parameter": {
                "chat": {
                    "domain": "general",
                    "temperature": 0.7,
                    "max_tokens": 2048
                }
            },
            "payload": {
                "message": {
                    "text": messages
                }
            }
        }
    
    def stream_query(self, messages):
        """WebSocket流式响应避免长连接阻塞"""
        def on_message(ws, message):
            self.redis.publish(f"spark:response:{self.user_id}", message)
        
        def on_error(ws, error):
            print(f"WebSocket error: {error}")
        
        def on_close(ws, close_status_code, close_msg):
            print(f"WebSocket closed: {close_status_code} {close_msg}")
        
        def on_open(ws):
            ws.send(json.dumps(self._build_payload(messages)))
        
        ws = websocket.WebSocketApp(
            self.ws_url,
            on_message=on_message,
            on_error=on_error,
            on_close=on_close,
            on_open=on_open
        )
        
        # 启动WebSocket线程
        thread = threading.Thread(target=ws.run_forever)
        thread.daemon = True
        thread.start()

def generate_sign(params: dict, secret: str) -> str:
    """生成请求签名"""
    sorted_params = sorted(params.items())
    query_str = "&".join([f"{k}={v}" for k, v in sorted_params])
    sign_str = f"{query_str}&secret={secret}"
    return hashlib.sha256(sign_str.encode()).hexdigest()

def verify_timestamp(req_timestamp):
    """验证时间戳，防止重放攻击"""
    current_ts = int(time.time() * 1000)
    return abs(current_ts - req_timestamp) < 300000  # 5分钟内有效

def get_chat_history(session_id):
    """获取聊天历史，防止上下文泄露"""
    return cache.get(f"chat_ctx:{session_id}", [])

def contains_sensitive_words(query):
    """检测敏感词"""
    sensitive_words = ["敏感", "机密", "隐私"]
    for word in sensitive_words:
        if word in query:
            return True
    return False
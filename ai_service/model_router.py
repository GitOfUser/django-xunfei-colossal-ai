from .utils import contains_sensitive_words

class ModelRouter:
    def select_model(self, query: str, user) -> str:
        """根据查询内容和用户选择合适的模型"""
        if contains_sensitive_words(query):
            return "colossal_deepseek"
        return "spark_free_api"
    
    def dispatch(self, query, user):
        """分发查询到相应的模型"""
        model_name = self.select_model(query, user)
        if model_name == "spark_free_api":
            from .utils import SparkStreamClient
            # 简化实现，实际需要传入用户ID和消息
            user_id = getattr(user, 'id', 'anonymous')
            messages = [{"role": "user", "content": query}]
            SparkStreamClient(user_id).stream_query(messages)
            return {"status": "streaming_started", "model": "spark_free_api"}
        else:
            # 私有模型处理逻辑
            return self.load_private_model().predict(query)
    
    def load_private_model(self):
        """加载私有模型"""
        # 简化实现，实际需要加载Colossal-AI微调的模型
        class MockPrivateModel:
            def predict(self, query):
                return {"response": f"私有模型响应: {query}", "model": "colossal_deepseek"}
        return MockPrivateModel()
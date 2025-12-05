"""
AI模型服务层
"""
import re
import asyncio
from datetime import datetime
from typing import Dict, Any, Optional

from backend.config import (
    MODEL_NAME,
    MODEL_CACHE_DIR,
    MAX_INPUT_LENGTH,
    MAX_NEW_TOKENS,
    TEMPERATURE
)


class ModelService:
    """AI模型服务"""
    
    _instance: Optional["ModelService"] = None
    _model = None
    _tokenizer = None
    _is_loaded = False
    
    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    async def load_model(self):
        """加载模型（异步）"""
        if self._is_loaded:
            return
        
        # 在线程池中加载模型，避免阻塞
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, self._load_model_sync)
    
    def _load_model_sync(self):
        """同步加载模型"""
        if self._is_loaded:
            return
        
        try:
            from transformers import GPT2Tokenizer, GPT2LMHeadModel
            
            print(f"正在加载模型: {MODEL_NAME}")
            
            # 确保缓存目录存在
            MODEL_CACHE_DIR.mkdir(parents=True, exist_ok=True)
            
            # 加载tokenizer和模型
            self._tokenizer = GPT2Tokenizer.from_pretrained(
                MODEL_NAME,
                cache_dir=str(MODEL_CACHE_DIR)
            )
            self._model = GPT2LMHeadModel.from_pretrained(
                MODEL_NAME,
                cache_dir=str(MODEL_CACHE_DIR)
            )
            
            # 设置pad_token
            if self._tokenizer.pad_token is None:
                self._tokenizer.pad_token = self._tokenizer.eos_token
            
            self._is_loaded = True
            print("模型加载完成")
            
        except Exception as e:
            print(f"模型加载失败: {e}")
            raise
    
    async def analyze(self, mail_content: str) -> Dict[str, Any]:
        """
        分析邮件内容
        
        Args:
            mail_content: 邮件文本内容
            
        Returns:
            {
                "summary": "邮件摘要",
                "phishing_prob": 0.0-100.0,
                "is_spam": True/False,
                "timestamp": "YYYY-MM-DD HH:MM:SS"
            }
        """
        # 确保模型已加载
        await self.load_model()
        
        # 在线程池中执行推理
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None,
            self._analyze_sync,
            mail_content
        )
        
        return result
    
    def _analyze_sync(self, mail_content: str) -> Dict[str, Any]:
        """同步执行分析"""
        # 构建prompt
        prompt = self._build_prompt(mail_content)
        
        # 执行推理
        try:
            output_text = self._generate(prompt)
            result = self._parse_output(output_text)
        except Exception as e:
            print(f"推理失败: {e}")
            # 返回默认结果
            result = self._get_default_result()
        
        result["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return result
    
    def _build_prompt(self, mail_content: str) -> str:
        """构建prompt"""
        # 截断过长的内容
        if len(mail_content) > 500:
            mail_content = mail_content[:500] + "..."
        
        prompt = f"""分析以下邮件内容，请按格式输出：

邮件内容：
{mail_content}

请分析并输出：
【总结】（50字以内的一句话总结）
【钓鱼概率】（0-100的数字）%
【垃圾邮件】（是/否）"""
        
        return prompt
    
    def _generate(self, prompt: str) -> str:
        """生成文本"""
        inputs = self._tokenizer(
            prompt,
            return_tensors="pt",
            truncation=True,
            max_length=MAX_INPUT_LENGTH,
            padding=True
        )
        
        outputs = self._model.generate(
            **inputs,
            max_new_tokens=MAX_NEW_TOKENS,
            temperature=TEMPERATURE,
            do_sample=True,
            pad_token_id=self._tokenizer.pad_token_id,
            eos_token_id=self._tokenizer.eos_token_id
        )
        
        result = self._tokenizer.decode(outputs[0], skip_special_tokens=True)
        return result
    
    def _parse_output(self, output_text: str) -> Dict[str, Any]:
        """解析模型输出"""
        result = self._get_default_result()
        
        # 解析总结
        summary_match = re.search(r"【总结】(.+?)(?=【|$)", output_text, re.DOTALL)
        if summary_match:
            summary = summary_match.group(1).strip()
            # 限制长度
            if len(summary) > 50:
                summary = summary[:50] + "..."
            result["summary"] = summary
        
        # 解析钓鱼概率
        prob_match = re.search(r"【钓鱼概率】\s*(\d+(?:\.\d+)?)\s*%?", output_text)
        if prob_match:
            prob = float(prob_match.group(1))
            result["phishing_prob"] = min(max(prob, 0), 100)  # 限制在0-100
        
        # 解析垃圾邮件判定
        spam_match = re.search(r"【垃圾邮件】\s*(是|否)", output_text)
        if spam_match:
            result["is_spam"] = spam_match.group(1) == "是"
        
        return result
    
    def _get_default_result(self) -> Dict[str, Any]:
        """获取默认结果"""
        return {
            "summary": "无法生成摘要",
            "phishing_prob": 0.0,
            "is_spam": False,
            "timestamp": ""
        }


# 用于开发测试的模拟服务
class MockModelService(ModelService):
    """模拟模型服务（用于开发测试）"""
    
    async def load_model(self):
        """模拟加载"""
        self._is_loaded = True
    
    def _analyze_sync(self, mail_content: str) -> Dict[str, Any]:
        """模拟分析"""
        import random
        
        # 简单的规则判断（用于演示）
        is_spam = any(keyword in mail_content.lower() for keyword in [
            "中奖", "免费", "促销", "优惠", "点击", "立即", "限时"
        ])
        
        phishing_keywords = ["验证", "账户", "密码", "银行", "转账", "紧急"]
        phishing_prob = sum(
            15 for keyword in phishing_keywords 
            if keyword in mail_content
        )
        phishing_prob = min(phishing_prob + random.randint(0, 20), 100)
        
        # 生成简单摘要（取前50字）
        clean_content = mail_content.replace("\n", " ").strip()
        summary = clean_content[:50] if len(clean_content) > 50 else clean_content
        
        return {
            "summary": summary or "邮件内容为空",
            "phishing_prob": float(phishing_prob),
            "is_spam": is_spam,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }


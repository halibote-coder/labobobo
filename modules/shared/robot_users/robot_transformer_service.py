"""
Transformer架构集成服务
使用预训练语言模型增强机器人的语言理解和生成能力
支持BERT/GPT风格的模型，多头注意力机制，长期记忆检索
"""

import os
import json
import logging
import numpy as np
from datetime import datetime
from typing import List, Dict, Any, Optional
from config.database import BaseMySql

os.environ['HF_HUB_DISABLE_SYMLINKS_WARNING'] = '1'

logging.getLogger('httpx').setLevel(logging.ERROR)
logging.getLogger('huggingface_hub').setLevel(logging.ERROR)
logging.getLogger('huggingface_hub.utils._http').setLevel(logging.ERROR)
logging.getLogger('urllib3').setLevel(logging.ERROR)

TRANSFORMERS_AVAILABLE = None
SENTENCE_TRANSFORMERS_AVAILABLE = None

def _check_transformers_available():
    global TRANSFORMERS_AVAILABLE
    if TRANSFORMERS_AVAILABLE is None:
        try:
            import transformers
            import torch
            TRANSFORMERS_AVAILABLE = True
        except ImportError:
            TRANSFORMERS_AVAILABLE = False
    return TRANSFORMERS_AVAILABLE

def _check_sentence_transformers_available():
    global SENTENCE_TRANSFORMERS_AVAILABLE
    if SENTENCE_TRANSFORMERS_AVAILABLE is None:
        try:
            import sentence_transformers
            SENTENCE_TRANSFORMERS_AVAILABLE = True
        except ImportError:
            SENTENCE_TRANSFORMERS_AVAILABLE = False
    return SENTENCE_TRANSFORMERS_AVAILABLE


class TransformerService:
    """Transformer架构服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.models = {}
        self.tokenizers = {}
        self.device = 'cpu'
        self._models_initialized = False
    
    def _ensure_models_initialized(self):
        if self._models_initialized:
            return
        
        self._models_initialized = True
        
        if not _check_transformers_available():
            print("[警告] transformers或torch未安装，Transformer功能将使用简化版本")
            return
        
        try:
            from transformers import AutoTokenizer, AutoModel, AutoModelForCausalLM, pipeline
            import torch
            
            self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
            self._initialize_models()
        except Exception as e:
            print(f"[Transformer] 模型初始化失败: {str(e)}")
    
    def _initialize_models(self):
        try:
            from transformers import AutoTokenizer, AutoModel, AutoModelForCausalLM, pipeline
            import torch
            
            print(f"[Transformer] 使用设备: {self.device}")
            
            self.tokenizers['bert'] = AutoTokenizer.from_pretrained('bert-base-chinese')
            self.models['bert'] = AutoModel.from_pretrained('bert-base-chinese').to(self.device)
            
            self.tokenizers['gpt2'] = AutoTokenizer.from_pretrained('gpt2-chinese-cluecorpussmall')
            self.models['gpt2'] = AutoModelForCausalLM.from_pretrained('gpt2-chinese-cluecorpussmall').to(self.device)
            
            self.models['sentiment'] = pipeline(
                'sentiment-analysis',
                model='uer/roberta-base-finetuned-dianping-chinese',
                device=0 if self.device == 'cuda' else -1
            )
            
            print("[Transformer] 模型初始化成功")
            
        except Exception as e:
            print(f"[Transformer] 模型初始化失败: {str(e)}")
            self.models = {}
            self.tokenizers = {}
    
    def encode_text(self, text: str, model_type: str = 'bert') -> np.ndarray:
        self._ensure_models_initialized()
        if not _check_transformers_available() or model_type not in self.models:
            return self._simple_encode(text)
        
        try:
            tokenizer = self.tokenizers[model_type]
            model = self.models[model_type]
            
            # Tokenize
            inputs = tokenizer(text, return_tensors='pt', padding=True, truncation=True, max_length=512)
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # 获取embedding
            with torch.no_grad():
                outputs = model(**inputs)
                # 使用[CLS] token的表示
                embedding = outputs.last_hidden_state[:, 0, :].cpu().numpy()
            
            return embedding[0]
            
        except Exception as e:
            print(f"[Transformer] 编码失败: {str(e)}")
            return self._simple_encode(text)
    
    def _simple_encode(self, text: str) -> np.ndarray:
        """简化的文本编码（降级方案）"""
        # 使用简单的词频+字符特征
        features = []
        
        # 基本统计特征
        features.append(len(text))
        features.append(len(text.split()))
        features.append(text.count('！') + text.count('!'))
        features.append(text.count('？') + text.count('?'))
        features.append(text.count('。') + text.count('.'))
        
        # 情感词特征
        positive_words = ['开心', '快乐', '幸福', '美好', '喜欢', '爱', '棒', '好']
        negative_words = ['难过', '伤心', '痛苦', '失望', '讨厌', '烦', '累']
        
        features.append(sum(1 for word in positive_words if word in text))
        features.append(sum(1 for word in negative_words if word in text))
        
        # 补齐到固定长度
        while len(features) < 768:
            features.append(0.0)
        
        return np.array(features[:768], dtype=np.float32)
    
    def semantic_search(self, query: str, documents: List[str], top_k: int = 5) -> List[Dict[str, Any]]:
        if not documents:
            return []
        
        if _check_sentence_transformers_available():
            try:
                from sentence_transformers import SentenceTransformer
                model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
                
                # 编码查询和文档
                query_embedding = model.encode(query)
                doc_embeddings = model.encode(documents)
                
                # 计算相似度
                from sklearn.metrics.pairwise import cosine_similarity
                similarities = cosine_similarity([query_embedding], doc_embeddings)[0]
                
                # 排序并返回top_k
                results = []
                for idx, sim in enumerate(similarities):
                    results.append({
                        'document': documents[idx],
                        'similarity': float(sim),
                        'index': idx
                    })
                
                results.sort(key=lambda x: x['similarity'], reverse=True)
                return results[:top_k]
                
            except Exception as e:
                print(f"[Transformer] 语义搜索失败: {str(e)}")
        
        # 降级方案：关键词匹配
        return self._keyword_search(query, documents, top_k)
    
    def _keyword_search(self, query: str, documents: List[str], top_k: int = 5) -> List[Dict[str, Any]]:
        """关键词搜索（降级方案）"""
        query_words = set(query.split())
        
        results = []
        for idx, doc in enumerate(documents):
            doc_words = set(doc.split())
            intersection = query_words & doc_words
            similarity = len(intersection) / max(len(query_words), 1)
            
            results.append({
                'document': doc,
                'similarity': similarity,
                'index': idx
            })
        
        results.sort(key=lambda x: x['similarity'], reverse=True)
        return results[:top_k]
    
    def retrieve_relevant_memories(self, robot_id: int, context: str, limit: int = 5) -> List[Dict[str, Any]]:
        """检索与上下文相关的记忆"""
        # 获取所有记忆
        memories = self.db.query(
            '''SELECT * FROM robot_learning 
            WHERE robot_id = %s 
            ORDER BY importance DESC, created_at DESC 
            LIMIT 100''',
            (robot_id,)
        )
        
        if not memories:
            return []
        
        # 提取记忆内容
        memory_contents = [m['content'] for m in memories]
        
        # 语义搜索
        search_results = self.semantic_search(context, memory_contents, top_k=limit)
        
        # 返回完整的记忆记录
        relevant_memories = []
        for result in search_results:
            memory = memories[result['index']]
            memory['relevance_score'] = result['similarity']
            relevant_memories.append(memory)
        
        return relevant_memories
    
    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        self._ensure_models_initialized()
        if _check_transformers_available() and 'sentiment' in self.models:
            try:
                result = self.models['sentiment'](text[:512])
                return {
                    'label': result[0]['label'],
                    'score': float(result[0]['score']),
                    'method': 'transformer'
                }
            except Exception as e:
                print(f"[Transformer] 情感分析失败: {str(e)}")
        
        # 降级方案
        return self._simple_sentiment_analysis(text)
    
    def _simple_sentiment_analysis(self, text: str) -> Dict[str, Any]:
        """简化的情感分析（降级方案）"""
        positive_words = ['开心', '快乐', '高兴', '幸福', '喜欢', '爱', '棒', '好', '优秀', '成功']
        negative_words = ['难过', '悲伤', '痛苦', '讨厌', '恨', '差', '坏', '失败', '失望', '生气']
        
        positive_count = sum(1 for word in positive_words if word in text)
        negative_count = sum(1 for word in negative_words if word in text)
        
        if positive_count > negative_count:
            label = 'positive'
            score = min(0.9, 0.5 + positive_count * 0.1)
        elif negative_count > positive_count:
            label = 'negative'
            score = min(0.9, 0.5 + negative_count * 0.1)
        else:
            label = 'neutral'
            score = 0.5
        
        return {
            'label': label,
            'score': score,
            'method': 'keyword'
        }
    
    def generate_text(self, prompt: str, max_length: int = 100, temperature: float = 0.7) -> str:
        self._ensure_models_initialized()
        if not _check_transformers_available() or 'gpt2' not in self.models:
            return self._simple_generate(prompt)
        
        try:
            import torch
            tokenizer = self.tokenizers['gpt2']
            model = self.models['gpt2']
            
            # Tokenize
            inputs = tokenizer(prompt, return_tensors='pt')
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Generate
            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_length=max_length,
                    temperature=temperature,
                    do_sample=True,
                    top_p=0.95,
                    num_return_sequences=1
                )
            
            # Decode
            generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # 移除prompt部分
            if generated_text.startswith(prompt):
                generated_text = generated_text[len(prompt):]
            
            return generated_text.strip()
            
        except Exception as e:
            print(f"[Transformer] 文本生成失败: {str(e)}")
            return self._simple_generate(prompt)
    
    def _simple_generate(self, prompt: str) -> str:
        """简化的文本生成（降级方案）"""
        # 基于规则的简单生成
        responses = [
            "哈哈，有意思！",
            "嗯，我理解你的意思。",
            "这个观点不错！",
            "让我想想...",
            "确实是这样。"
        ]
        
        import random
        return random.choice(responses)
    
    def extract_entities(self, text: str) -> List[Dict[str, Any]]:
        self._ensure_models_initialized()
        if not _check_transformers_available():
            return self._simple_entity_extraction(text)
        
        try:
            from transformers import pipeline
            ner_pipeline = pipeline(
                'ner',
                model='ckiplab/bert-base-chinese-ner',
                aggregation_strategy='simple',
                device=0 if self.device == 'cuda' else -1
            )
            
            results = ner_pipeline(text)
            
            entities = []
            for entity in results:
                entities.append({
                    'text': entity['word'],
                    'label': entity['entity_group'],
                    'score': float(entity['score']),
                    'start': entity['start'],
                    'end': entity['end']
                })
            
            return entities
            
        except Exception as e:
            print(f"[Transformer] 实体提取失败: {str(e)}")
            return self._simple_entity_extraction(text)
    
    def _simple_entity_extraction(self, text: str) -> List[Dict[str, Any]]:
        """简化的实体提取（降级方案）"""
        entities = []
        
        # 简单的人名、地名、组织名识别
        patterns = {
            'PERSON': ['张三', '李四', '王五', '小明', '小红'],
            'LOCATION': ['北京', '上海', '广州', '深圳', '杭州'],
            'ORG': ['公司', '学校', '医院', '银行']
        }
        
        for label, keywords in patterns.items():
            for keyword in keywords:
                if keyword in text:
                    entities.append({
                        'text': keyword,
                        'label': label,
                        'score': 0.8,
                        'start': text.find(keyword),
                        'end': text.find(keyword) + len(keyword)
                    })
        
        return entities
    
    def compute_attention_weights(self, text: str, query_word: str) -> Dict[str, float]:
        self._ensure_models_initialized()
        if not _check_transformers_available() or 'bert' not in self.models:
            return self._simple_attention_weights(text, query_word)
        
        try:
            import torch
            tokenizer = self.tokenizers['bert']
            model = self.models['bert']
            
            # Tokenize
            inputs = tokenizer(text, return_tensors='pt')
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # 获取attention weights
            with torch.no_grad():
                outputs = model(**inputs, output_attentions=True)
                attentions = outputs.attentions
            
            # 计算对query_word的注意力
            query_tokens = tokenizer.tokenize(query_word)
            attention_weights = {}
            
            for layer_idx, layer_attention in enumerate(attentions):
                for head_idx, head_attention in enumerate(layer_attention):
                    # 取最后一个token的attention
                    attention = head_attention[0, :, -1, :].cpu().numpy()
                    
                    tokens = tokenizer.convert_ids_to_tokens(inputs['input_ids'][0])
                    for token, weight in zip(tokens, attention):
                        if token not in attention_weights:
                            attention_weights[token] = []
                        attention_weights[token].append(weight)
            
            # 平均注意力
            avg_attention = {k: np.mean(v) for k, v in attention_weights.items()}
            
            return avg_attention
            
        except Exception as e:
            print(f"[Transformer] 注意力计算失败: {str(e)}")
            return self._simple_attention_weights(text, query_word)
    
    def _simple_attention_weights(self, text: str, query_word: str) -> Dict[str, float]:
        """简化的注意力权重（降级方案）"""
        words = text.split()
        attention_weights = {}
        
        for word in words:
            if query_word in word:
                attention_weights[word] = 1.0
            elif any(c in word for c in query_word):
                attention_weights[word] = 0.5
            else:
                attention_weights[word] = 0.1
        
        return attention_weights
    
    def enhance_system_message(self, robot_config: Dict[str, Any], context: str, 
                              relevant_memories: List[Dict[str, Any]]) -> str:
        """使用Transformer增强system message"""
        # 检索相关记忆
        memory_context = ""
        if relevant_memories:
            memory_context = "\n\n相关记忆：\n"
            for memory in relevant_memories[:3]:
                memory_context += f"- {memory['content']} (相关性: {memory.get('relevance_score', 0):.2f})\n"
        
        # 分析上下文情感
        sentiment = self.analyze_sentiment(context)
        sentiment_desc = {
            'positive': '积极',
            'negative': '消极',
            'neutral': '中性'
        }
        
        # 构建增强的system message
        robot_name = robot_config.get('robot_name', '机器人')
        personality = robot_config.get('personality', 'friendly')
        emotional_state = robot_config.get('emotional_state', 'neutral')
        
        enhanced_message = f"""你是{robot_name}，一个具有Transformer增强智能的机器人。

你的基本信息：
- 性格：{personality}
- 当前情绪：{emotional_state}
- 上下文情感：{sentiment_desc.get(sentiment['label'], '中性')} (置信度: {sentiment['score']:.2%})
{memory_context}

基于Transformer模型的理解能力，你应该：
1. 深度理解上下文的语义和情感
2. 利用相关记忆提供个性化回应
3. 保持自然流畅的语言表达
4. 体现你的性格和当前情绪

请根据以上信息，自然地表达自己。"""
        
        return enhanced_message
    
    def get_model_info(self) -> Dict[str, Any]:
        info = {
            'device': self.device,
            'transformers_available': _check_transformers_available(),
            'sentence_transformers_available': _check_sentence_transformers_available(),
            'loaded_models': list(self.models.keys())
        }
        
        if _check_transformers_available():
            try:
                import torch
                info['cuda_available'] = torch.cuda.is_available()
                if torch.cuda.is_available():
                    info['cuda_device_count'] = torch.cuda.device_count()
                    info['cuda_device_name'] = torch.cuda.get_device_name(0)
            except Exception:
                pass
        
        return info
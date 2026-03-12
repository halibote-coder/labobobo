"""
跨模态学习（多模态融合）服务
实现多模态表示、跨模态对齐、多模态融合、跨模态迁移
"""

import numpy as np
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict
from config.database import BaseMySql

try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    PYTORCH_AVAILABLE = True
except ImportError:
    PYTORCH_AVAILABLE = False
    print("[警告] PyTorch未安装，跨模态学习功能将使用简化版本")


class ModalityEncoder:
    """模态编码器"""
    
    def __init__(self, modality_type: str, embedding_dim: int = 128):
        self.modality_type = modality_type
        self.embedding_dim = embedding_dim
        
        # 模态特定编码器
        if PYTORCH_AVAILABLE:
            if modality_type == 'text':
                self.encoder = nn.Sequential(
                    nn.Linear(768, 256),  # 假设BERT输出768维
                    nn.ReLU(),
                    nn.Linear(256, embedding_dim)
                )
            elif modality_type == 'image':
                self.encoder = nn.Sequential(
                    nn.Linear(2048, 512),  # 假设ResNet输出2048维
                    nn.ReLU(),
                    nn.Linear(512, embedding_dim)
                )
            elif modality_type == 'audio':
                self.encoder = nn.Sequential(
                    nn.Linear(128, 256),  # 假设音频特征128维
                    nn.ReLU(),
                    nn.Linear(256, embedding_dim)
                )
            else:
                self.encoder = nn.Linear(128, embedding_dim)
        else:
            self.encoder = None
    
    def encode(self, input_data: np.ndarray) -> np.ndarray:
        """编码输入数据"""
        if PYTORCH_AVAILABLE and self.encoder is not None:
            with torch.no_grad():
                input_tensor = torch.FloatTensor(input_data)
                embedding = self.encoder(input_tensor)
                return embedding.numpy()
        else:
            # 降级方案：简单的线性变换
            if len(input_data.shape) == 1:
                # 一维向量
                if len(input_data) >= self.embedding_dim:
                    return input_data[:self.embedding_dim]
                else:
                    padded = np.zeros(self.embedding_dim)
                    padded[:len(input_data)] = input_data
                    return padded
            else:
                # 多维数据，展平
                flattened = input_data.flatten()
                if len(flattened) >= self.embedding_dim:
                    return flattened[:self.embedding_dim]
                else:
                    padded = np.zeros(self.embedding_dim)
                    padded[:len(flattened)] = flattened
                    return padded
    
    def get_embedding_dim(self) -> int:
        """获取嵌入维度"""
        return self.embedding_dim


class CrossModalAlignment:
    """跨模态对齐"""
    
    def __init__(self, modality1: str, modality2: str,
                 embedding_dim: int = 128):
        self.modality1 = modality1
        self.modality2 = modality2
        self.embedding_dim = embedding_dim
        
        # 对齐矩阵
        self.alignment_matrix = np.eye(embedding_dim)
        
        # 对齐历史
        self.alignment_history = []
    
    def align_embeddings(self, embedding1: np.ndarray,
                        embedding2: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """对齐两个模态的嵌入"""
        # 应用对齐矩阵
        aligned1 = np.dot(embedding1, self.alignment_matrix)
        aligned2 = embedding2
        
        return aligned1, aligned2
    
    def update_alignment(self, pairs: List[Tuple[np.ndarray, np.ndarray]]):
        """更新对齐"""
        if not pairs:
            return
        
        # 简化的对齐更新：使用最小二乘法
        X = np.array([emb1 for emb1, _ in pairs])
        Y = np.array([emb2 for _, emb2 in pairs])
        
        # 计算对齐矩阵
        try:
            self.alignment_matrix = np.linalg.lstsq(X, Y, rcond=None)[0]
        except:
            pass
        
        # 记录历史
        self.alignment_history.append({
            'timestamp': datetime.now(),
            'num_pairs': len(pairs),
            'alignment_matrix': self.alignment_matrix.copy()
        })
        
        # 限制历史记录
        if len(self.alignment_history) > 100:
            self.alignment_history = self.alignment_history[-100:]
    
    def compute_alignment_score(self, embedding1: np.ndarray,
                              embedding2: np.ndarray) -> float:
        """计算对齐分数"""
        aligned1, aligned2 = self.align_embeddings(embedding1, embedding2)
        
        # 使用余弦相似度
        dot_product = np.dot(aligned1, aligned2)
        norm1 = np.linalg.norm(aligned1)
        norm2 = np.linalg.norm(aligned2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def get_alignment_statistics(self) -> Dict[str, Any]:
        """获取对齐统计"""
        return {
            'modality1': self.modality1,
            'modality2': self.modality2,
            'embedding_dim': self.embedding_dim,
            'alignment_history_size': len(self.alignment_history),
            'avg_alignment_pairs': np.mean([
                h['num_pairs'] for h in self.alignment_history
            ]) if self.alignment_history else 0.0
        }


class MultiModalFusion:
    """多模态融合"""
    
    def __init__(self, modalities: List[str], fusion_method: str = 'concatenation'):
        self.modalities = modalities
        self.fusion_method = fusion_method
        self.fusion_weights = {mod: 1.0 for mod in modalities}
        
        # 融合历史
        self.fusion_history = []
    
    def fuse(self, embeddings: Dict[str, np.ndarray]) -> np.ndarray:
        """融合多个模态的嵌入"""
        if not embeddings:
            return np.zeros(128)
        
        if self.fusion_method == 'concatenation':
            return self._concatenation_fusion(embeddings)
        elif self.fusion_method == 'weighted_average':
            return self._weighted_average_fusion(embeddings)
        elif self.fusion_method == 'attention':
            return self._attention_fusion(embeddings)
        elif self.fusion_method == 'gated':
            return self._gated_fusion(embeddings)
        else:
            return self._concatenation_fusion(embeddings)
    
    def _concatenation_fusion(self, embeddings: Dict[str, np.ndarray]) -> np.ndarray:
        """拼接融合"""
        vectors = [embeddings[mod] for mod in self.modalities if mod in embeddings]
        if not vectors:
            return np.zeros(128)
        
        concatenated = np.concatenate(vectors)
        
        # 如果太长，截断
        if len(concatenated) > 128:
            concatenated = concatenated[:128]
        
        # 如果太短，填充
        elif len(concatenated) < 128:
            padded = np.zeros(128)
            padded[:len(concatenated)] = concatenated
            concatenated = padded
        
        return concatenated
    
    def _weighted_average_fusion(self, embeddings: Dict[str, np.ndarray]) -> np.ndarray:
        """加权平均融合"""
        vectors = []
        weights = []
        
        for mod in self.modalities:
            if mod in embeddings:
                vectors.append(embeddings[mod])
                weights.append(self.fusion_weights[mod])
        
        if not vectors:
            return np.zeros(128)
        
        # 归一化权重
        weights = np.array(weights)
        weights = weights / np.sum(weights)
        
        # 加权平均
        weighted_sum = sum(w * v for w, v in zip(weights, vectors))
        return weighted_sum
    
    def _attention_fusion(self, embeddings: Dict[str, np.ndarray]) -> np.ndarray:
        """注意力融合"""
        vectors = [embeddings[mod] for mod in self.modalities if mod in embeddings]
        if not vectors:
            return np.zeros(128)
        
        # 计算注意力权重
        vectors_array = np.array(vectors)
        attention_scores = np.mean(vectors_array, axis=1)
        attention_weights = F.softmax(torch.FloatTensor(attention_scores), dim=0).numpy()
        
        # 加权求和
        fused = sum(w * v for w, v in zip(attention_weights, vectors))
        return fused
    
    def _gated_fusion(self, embeddings: Dict[str, np.ndarray]) -> np.ndarray:
        """门控融合"""
        vectors = [embeddings[mod] for mod in self.modalities if mod in embeddings]
        if not vectors:
            return np.zeros(128)
        
        # 简化的门控：基于重要性
        importances = [np.linalg.norm(v) for v in vectors]
        total_importance = sum(importances)
        
        if total_importance == 0:
            return np.mean(vectors, axis=0)
        
        gates = [imp / total_importance for imp in importances]
        gated_fusion = sum(g * v for g, v in zip(gates, vectors))
        
        return gated_fusion
    
    def update_fusion_weights(self, feedback: Dict[str, float]):
        """根据反馈更新融合权重"""
        for modality, feedback_value in feedback.items():
            if modality in self.fusion_weights:
                # 使用反馈调整权重
                self.fusion_weights[modality] = (
                    0.9 * self.fusion_weights[modality] +
                    0.1 * feedback_value
                )
        
        # 归一化权重
        total_weight = sum(self.fusion_weights.values())
        if total_weight > 0:
            for modality in self.fusion_weights:
                self.fusion_weights[modality] /= total_weight
        
        # 记录历史
        self.fusion_history.append({
            'timestamp': datetime.now(),
            'fusion_weights': self.fusion_weights.copy(),
            'feedback': feedback
        })
        
        # 限制历史记录
        if len(self.fusion_history) > 100:
            self.fusion_history = self.fusion_history[-100:]
    
    def get_fusion_statistics(self) -> Dict[str, Any]:
        """获取融合统计"""
        return {
            'modalities': self.modalities,
            'fusion_method': self.fusion_method,
            'fusion_weights': self.fusion_weights.copy(),
            'fusion_history_size': len(self.fusion_history)
        }


class CrossModalTransfer:
    """跨模态迁移"""
    
    def __init__(self, source_modality: str, target_modality: str):
        self.source_modality = source_modality
        self.target_modality = target_modality
        
        # 迁移映射
        self.transfer_mapping = {}
        
        # 迁移历史
        self.transfer_history = []
    
    def transfer(self, source_embedding: np.ndarray,
                 target_context: Optional[Dict[str, Any]] = None) -> np.ndarray:
        """将源模态嵌入迁移到目标模态"""
        # 简化的迁移：使用映射
        if self.transfer_mapping:
            # 使用最近邻映射
            closest_key = min(
                self.transfer_mapping.keys(),
                key=lambda k: np.linalg.norm(k - source_embedding)
            )
            return self.transfer_mapping[closest_key].copy()
        else:
            # 如果没有映射，返回源嵌入
            return source_embedding.copy()
    
    def learn_transfer(self, source_embeddings: List[np.ndarray],
                       target_embeddings: List[np.ndarray]):
        """学习迁移映射"""
        if len(source_embeddings) != len(target_embeddings):
            return
        
        # 简化的映射：存储配对
        for source_emb, target_emb in zip(source_embeddings, target_embeddings):
            self.transfer_mapping[source_emb.copy()] = target_emb.copy()
        
        # 限制映射数量
        if len(self.transfer_mapping) > 1000:
            # 随机移除一些旧映射
            keys = list(self.transfer_mapping.keys())
            keys_to_remove = keys[:len(keys) - 1000]
            for key in keys_to_remove:
                del self.transfer_mapping[key]
        
        # 记录历史
        self.transfer_history.append({
            'timestamp': datetime.now(),
            'num_pairs': len(source_embeddings),
            'mapping_size': len(self.transfer_mapping)
        })
        
        # 限制历史记录
        if len(self.transfer_history) > 100:
            self.transfer_history = self.transfer_history[-100:]
    
    def evaluate_transfer(self, source_embedding: np.ndarray,
                         target_embedding: np.ndarray) -> Dict[str, Any]:
        """评估迁移质量"""
        transferred = self.transfer(source_embedding)
        
        # 计算误差
        error = np.linalg.norm(transferred - target_embedding)
        
        # 计算相似度
        similarity = np.dot(transferred, target_embedding) / (
            np.linalg.norm(transferred) * np.linalg.norm(target_embedding)
        ) if np.linalg.norm(transferred) > 0 and np.linalg.norm(target_embedding) > 0 else 0.0
        
        return {
            'transfer_error': error,
            'similarity': similarity,
            'transfer_quality': 1.0 - error / (np.linalg.norm(target_embedding) + 1e-8)
        }
    
    def get_transfer_statistics(self) -> Dict[str, Any]:
        """获取迁移统计"""
        return {
            'source_modality': self.source_modality,
            'target_modality': self.target_modality,
            'mapping_size': len(self.transfer_mapping),
            'transfer_history_size': len(self.transfer_history),
            'avg_pairs_per_update': np.mean([
                h['num_pairs'] for h in self.transfer_history
            ]) if self.transfer_history else 0.0
        }


class CrossModalLearningService:
    """跨模态学习服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.modality_encoders = {}
        self.cross_modal_alignments = {}
        self.multi_modal_fusions = {}
        self.cross_modal_transfers = {}
        
        # 支持的模态
        self.supported_modalities = ['text', 'image', 'audio', 'video']
        
        # 融合方法
        self.fusion_methods = [
            'concatenation', 'weighted_average', 'attention', 'gated'
        ]
    
    def get_modality_encoder(self, modality_type: str,
                             embedding_dim: int = 128) -> ModalityEncoder:
        """获取或创建模态编码器"""
        key = f"{modality_type}_{embedding_dim}"
        if key not in self.modality_encoders:
            self.modality_encoders[key] = ModalityEncoder(
                modality_type, embedding_dim
            )
        return self.modality_encoders[key]
    
    def encode_modality(self, modality_type: str, input_data: np.ndarray,
                         embedding_dim: int = 128) -> np.ndarray:
        """编码模态数据"""
        encoder = self.get_modality_encoder(modality_type, embedding_dim)
        return encoder.encode(input_data)
    
    def get_cross_modal_alignment(self, modality1: str, modality2: str,
                                  embedding_dim: int = 128) -> CrossModalAlignment:
        """获取或创建跨模态对齐"""
        key = f"{modality1}_{modality2}_{embedding_dim}"
        if key not in self.cross_modal_alignments:
            self.cross_modal_alignments[key] = CrossModalAlignment(
                modality1, modality2, embedding_dim
            )
        return self.cross_modal_alignments[key]
    
    def align_modalities(self, modality1: str, modality2: str,
                         pairs: List[Tuple[np.ndarray, np.ndarray]],
                         embedding_dim: int = 128) -> Dict[str, Any]:
        """对齐两个模态"""
        alignment = self.get_cross_modal_alignment(modality1, modality2, embedding_dim)
        alignment.update_alignment(pairs)
        
        # 计算平均对齐分数
        alignment_scores = []
        for emb1, emb2 in pairs:
            score = alignment.compute_alignment_score(emb1, emb2)
            alignment_scores.append(score)
        
        return {
            'alignment_updated': True,
            'num_pairs': len(pairs),
            'avg_alignment_score': np.mean(alignment_scores) if alignment_scores else 0.0,
            'alignment_statistics': alignment.get_alignment_statistics()
        }
    
    def get_multi_modal_fusion(self, modalities: List[str],
                                fusion_method: str = 'concatenation') -> MultiModalFusion:
        """获取或创建多模态融合"""
        key = f"{'_'.join(sorted(modalities))}_{fusion_method}"
        if key not in self.multi_modal_fusions:
            self.multi_modal_fusions[key] = MultiModalFusion(
                modalities, fusion_method
            )
        return self.multi_modal_fusions[key]
    
    def fuse_modalities(self, embeddings: Dict[str, np.ndarray],
                        fusion_method: str = 'concatenation') -> Dict[str, Any]:
        """融合多个模态"""
        modalities = list(embeddings.keys())
        fusion = self.get_multi_modal_fusion(modalities, fusion_method)
        
        fused_embedding = fusion.fuse(embeddings)
        
        return {
            'fusion_performed': True,
            'modalities': modalities,
            'fusion_method': fusion_method,
            'fused_embedding': fused_embedding,
            'fusion_statistics': fusion.get_fusion_statistics()
        }
    
    def update_fusion_weights(self, modalities: List[str],
                               feedback: Dict[str, float],
                               fusion_method: str = 'concatenation') -> Dict[str, Any]:
        """更新融合权重"""
        fusion = self.get_multi_modal_fusion(modalities, fusion_method)
        fusion.update_fusion_weights(feedback)
        
        return {
            'fusion_weights_updated': True,
            'new_weights': fusion.get_fusion_statistics()['fusion_weights']
        }
    
    def get_cross_modal_transfer(self, source_modality: str,
                                 target_modality: str) -> CrossModalTransfer:
        """获取或创建跨模态迁移"""
        key = f"{source_modality}_to_{target_modality}"
        if key not in self.cross_modal_transfers:
            self.cross_modal_transfers[key] = CrossModalTransfer(
                source_modality, target_modality
            )
        return self.cross_modal_transfers[key]
    
    def learn_cross_modal_transfer(self, source_modality: str, target_modality: str,
                                  source_embeddings: List[np.ndarray],
                                  target_embeddings: List[np.ndarray]) -> Dict[str, Any]:
        """学习跨模态迁移"""
        transfer = self.get_cross_modal_transfer(source_modality, target_modality)
        transfer.learn_transfer(source_embeddings, target_embeddings)
        
        # 评估迁移质量
        transfer_qualities = []
        for source_emb, target_emb in zip(source_embeddings, target_embeddings):
            evaluation = transfer.evaluate_transfer(source_emb, target_emb)
            transfer_qualities.append(evaluation['transfer_quality'])
        
        return {
            'transfer_learned': True,
            'num_pairs': len(source_embeddings),
            'avg_transfer_quality': np.mean(transfer_qualities) if transfer_qualities else 0.0,
            'transfer_statistics': transfer.get_transfer_statistics()
        }
    
    def transfer_across_modalities(self, source_modality: str, target_modality: str,
                                   source_embedding: np.ndarray,
                                   target_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """跨模态迁移"""
        transfer = self.get_cross_modal_transfer(source_modality, target_modality)
        transferred = transfer.transfer(source_embedding, target_context)
        
        return {
            'transfer_performed': True,
            'source_modality': source_modality,
            'target_modality': target_modality,
            'transferred_embedding': transferred,
            'transfer_statistics': transfer.get_transfer_statistics()
        }
    
    def process_multi_modal_input(self, robot_id: int,
                                   inputs: Dict[str, np.ndarray],
                                   fusion_method: str = 'attention') -> Dict[str, Any]:
        """处理多模态输入"""
        # 编码各个模态
        encoded_embeddings = {}
        for modality, input_data in inputs.items():
            if modality in self.supported_modalities:
                encoded = self.encode_modality(modality, input_data)
                encoded_embeddings[modality] = encoded
        
        # 融合模态
        fusion_result = self.fuse_modalities(encoded_embeddings, fusion_method)
        
        return {
            'robot_id': robot_id,
            'modalities_processed': list(encoded_embeddings.keys()),
            'encoded_embeddings': encoded_embeddings,
            'fused_embedding': fusion_result['fused_embedding'],
            'fusion_method': fusion_method
        }
    
    def get_cross_modal_learning_capabilities(self) -> Dict[str, Any]:
        """获取跨模态学习能力"""
        return {
            'modality_encoding': True,
            'cross_modal_alignment': True,
            'multi_modal_fusion': True,
            'cross_modal_transfer': True,
            'supported_modalities': self.supported_modalities,
            'fusion_methods': self.fusion_methods,
            'total_encoders': len(self.modality_encoders),
            'total_alignments': len(self.cross_modal_alignments),
            'total_fusions': len(self.multi_modal_fusions),
            'total_transfers': len(self.cross_modal_transfers)
        }
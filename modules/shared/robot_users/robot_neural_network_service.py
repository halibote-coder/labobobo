"""
机器人神经网络服务
使用神经网络增强机器人的决策、内容生成和情感分析能力
"""

import numpy as np
import json
from datetime import datetime, timedelta
from config.database import BaseMySql

SKLEARN_AVAILABLE = None

def _check_sklearn_available():
    global SKLEARN_AVAILABLE
    if SKLEARN_AVAILABLE is None:
        try:
            import sklearn
            SKLEARN_AVAILABLE = True
        except ImportError:
            SKLEARN_AVAILABLE = False
    return SKLEARN_AVAILABLE

NEURAL_NETWORK_AVAILABLE = property(lambda self: _check_sklearn_available())


class RobotNeuralNetworkService:
    """机器人神经网络服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.models = {}
        self.scalers = {}
        self.encoders = {}
        self._models_initialized = False
    
    def _ensure_models_initialized(self):
        if self._models_initialized:
            return
        
        self._models_initialized = True
        
        if not _check_sklearn_available():
            print("[警告] scikit-learn未安装，神经网络功能将使用简化版本")
            return
        
        self._initialize_models()
    
    def _initialize_models(self):
        from sklearn.neural_network import MLPClassifier, MLPRegressor
        from sklearn.preprocessing import StandardScaler, LabelEncoder
        
        self.models = {
            'decision_model': MLPClassifier(
                hidden_layer_sizes=(128, 64, 32),
                activation='relu',
                solver='adam',
                max_iter=500,
                random_state=42,
                early_stopping=True,
                validation_fraction=0.2
            ),
            'emotion_model': MLPClassifier(
                hidden_layer_sizes=(64, 32, 16),
                activation='relu',
                solver='adam',
                max_iter=300,
                random_state=42
            ),
            'content_quality_model': MLPRegressor(
                hidden_layer_sizes=(100, 50),
                activation='relu',
                solver='adam',
                max_iter=300,
                random_state=42
            ),
            'engagement_predictor': MLPRegressor(
                hidden_layer_sizes=(128, 64),
                activation='relu',
                solver='adam',
                max_iter=300,
                random_state=42
            )
        }
        
        self.scalers = {
            'decision': StandardScaler(),
            'emotion': StandardScaler(),
            'content': StandardScaler(),
            'engagement': StandardScaler()
        }
        
        self.encoders = {
            'emotion': LabelEncoder(),
            'personality': LabelEncoder(),
            'profession': LabelEncoder()
        }
    
    def train_decision_model(self, robot_id=None, retrain=False):
        self._ensure_models_initialized()
        if not _check_sklearn_available():
            return {'success': False, 'message': 'scikit-learn未安装'}
        
        from sklearn.model_selection import train_test_split
        
        training_data = self._collect_decision_training_data(robot_id)
        
        if len(training_data) < 50:
            return {
                'success': False,
                'message': f'训练数据不足，需要至少50条，当前{len(training_data)}条'
            }
        
        X, y = self._prepare_decision_features(training_data)
        
        X_scaled = self.scalers['decision'].fit_transform(X)
        
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, test_size=0.2, random_state=42
        )
        
        self.models['decision_model'].fit(X_train, y_train)
        
        accuracy = self.models['decision_model'].score(X_test, y_test)
        
        self._save_model('decision_model', robot_id)
        
        return {
            'success': True,
            'accuracy': accuracy,
            'training_samples': len(X_train),
            'test_samples': len(X_test)
        }
    
    def predict_decision(self, robot_id, context_features):
        self._ensure_models_initialized()
        if not _check_sklearn_available() or not hasattr(self.models['decision_model'], 'coefs_'):
            return self._rule_based_decision(robot_id, context_features)
        
        features = self._extract_decision_features(robot_id, context_features)
        features_scaled = self.scalers['decision'].transform([features])
        
        prediction = self.models['decision_model'].predict(features_scaled)[0]
        probabilities = self.models['decision_model'].predict_proba(features_scaled)[0]
        
        return {
            'action': 'post' if prediction == 1 else 'wait',
            'confidence': float(max(probabilities)),
            'probabilities': {
                'post': float(probabilities[1]) if len(probabilities) > 1 else 0.0,
                'wait': float(probabilities[0])
            },
            'source': 'neural_network'
        }
    
    def train_emotion_model(self, robot_id=None):
        self._ensure_models_initialized()
        if not _check_sklearn_available():
            return {'success': False, 'message': 'scikit-learn未安装'}
        
        from sklearn.model_selection import train_test_split
        
        training_data = self._collect_emotion_training_data(robot_id)
        
        if len(training_data) < 30:
            return {
                'success': False,
                'message': f'训练数据不足，需要至少30条，当前{len(training_data)}条'
            }
        
        X, y = self._prepare_emotion_features(training_data)
        
        self.encoders['emotion'].fit(y)
        y_encoded = self.encoders['emotion'].transform(y)
        
        X_scaled = self.scalers['emotion'].fit_transform(X)
        
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y_encoded, test_size=0.2, random_state=42
        )
        
        self.models['emotion_model'].fit(X_train, y_train)
        
        accuracy = self.models['emotion_model'].score(X_test, y_test)
        
        self._save_model('emotion_model', robot_id)
        
        return {
            'success': True,
            'accuracy': accuracy,
            'emotions': list(self.encoders['emotion'].classes_)
        }
    
    def predict_emotion(self, text_features):
        self._ensure_models_initialized()
        if not _check_sklearn_available() or not hasattr(self.models['emotion_model'], 'coefs_'):
            return self._keyword_based_emotion(text_features)
        
        features = self._extract_text_features(text_features)
        features_scaled = self.scalers['emotion'].transform([features])
        
        prediction = self.models['emotion_model'].predict(features_scaled)[0]
        probabilities = self.models['emotion_model'].predict_proba(features_scaled)[0]
        
        emotion_label = self.encoders['emotion'].inverse_transform([prediction])[0]
        
        return {
            'emotion': emotion_label,
            'confidence': float(max(probabilities)),
            'probabilities': {
                self.encoders['emotion'].classes_[i]: float(prob)
                for i, prob in enumerate(probabilities)
            }
        }
    
    def train_engagement_predictor(self, robot_id=None):
        self._ensure_models_initialized()
        if not _check_sklearn_available():
            return {'success': False, 'message': 'scikit-learn未安装'}
        
        from sklearn.model_selection import train_test_split
        
        training_data = self._collect_engagement_training_data(robot_id)
        
        if len(training_data) < 50:
            return {
                'success': False,
                'message': f'训练数据不足，需要至少50条，当前{len(training_data)}条'
            }
        
        X, y = self._prepare_engagement_features(training_data)
        
        X_scaled = self.scalers['engagement'].fit_transform(X)
        
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, test_size=0.2, random_state=42
        )
        
        self.models['engagement_predictor'].fit(X_train, y_train)
        
        r2_score = self.models['engagement_predictor'].score(X_test, y_test)
        
        self._save_model('engagement_predictor', robot_id)
        
        return {
            'success': True,
            'r2_score': r2_score,
            'training_samples': len(X_train)
        }
    
    def predict_engagement(self, content_features, robot_config):
        self._ensure_models_initialized()
        if not _check_sklearn_available() or not hasattr(self.models['engagement_predictor'], 'coefs_'):
            return self._heuristic_engagement_prediction(content_features, robot_config)
        
        features = self._extract_engagement_prediction_features(content_features, robot_config)
        features_scaled = self.scalers['engagement'].transform([features])
        
        predicted_engagement = self.models['engagement_predictor'].predict(features_scaled)[0]
        
        return {
            'predicted_likes': int(predicted_engagement * 10),
            'predicted_comments': int(predicted_engagement * 2),
            'predicted_engagement_rate': float(predicted_engagement),
            'confidence': 'high' if predicted_engagement > 0.5 else 'medium',
            'source': 'neural_network'
        }
    
    def _collect_decision_training_data(self, robot_id=None):
        """收集决策训练数据"""
        where_clause = '1=1'
        where_params = []
        
        if robot_id:
            where_clause = 'robot_id = %s'
            where_params = [robot_id]
        
        query = f'''
            SELECT 
                ral.*,
                ruc.personality,
                ruc.activity_level,
                ruc.emotional_state,
                rds.posts_count,
                rds.likes_count,
                rds.comments_count
            FROM robot_activity_log ral
            JOIN robot_users_config ruc ON ral.robot_id = ruc.robot_id
            LEFT JOIN robot_daily_stats rds ON ral.robot_id = rds.robot_id
                AND rds.stat_date = DATE(ral.created_at)
            WHERE {where_clause}
            AND ral.activity_type IN ('post', 'like', 'comment', 'follow')
            ORDER BY ral.created_at DESC
            LIMIT 1000
        '''
        
        return self.db.query(query, where_params)
    
    def _prepare_decision_features(self, training_data):
        """准备决策特征"""
        X = []
        y = []
        
        for data in training_data:
            features = [
                self._encode_activity_level(data.get('activity_level', 'medium')),
                self._encode_personality(data.get('personality', 'friendly')),
                self._encode_emotion(data.get('emotional_state', 'neutral')),
                data.get('posts_count', 0) or 0,
                data.get('likes_count', 0) or 0,
                data.get('comments_count', 0) or 0,
                self._encode_time_of_day(data.get('created_at')),
                self._encode_day_of_week(data.get('created_at'))
            ]
            
            X.append(features)
            
            label = 1 if data.get('activity_type') == 'post' and data.get('status') == 'success' else 0
            y.append(label)
        
        return np.array(X), np.array(y)
    
    def _extract_decision_features(self, robot_id, context_features):
        """提取决策特征"""
        robot_config = self.db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        today = datetime.now().date()
        stats = self.db.select_one(
            'robot_daily_stats',
            where='robot_id = %s AND stat_date = %s',
            where_params=(robot_id, today)
        )
        
        features = [
            self._encode_activity_level(robot_config.get('activity_level', 'medium')),
            self._encode_personality(robot_config.get('personality', 'friendly')),
            self._encode_emotion(robot_config.get('emotional_state', 'neutral')),
            stats.get('posts_count', 0) if stats else 0,
            stats.get('likes_count', 0) if stats else 0,
            stats.get('comments_count', 0) if stats else 0,
            self._encode_time_of_day(datetime.now()),
            self._encode_day_of_week(datetime.now())
        ]
        
        return features
    
    def _collect_emotion_training_data(self, robot_id=None):
        """收集情感训练数据"""
        where_clause = 'emotion IS NOT NULL'
        where_params = []
        
        if robot_id:
            where_clause += ' AND robot_id = %s'
            where_params.append(robot_id)
        
        query = f'''
            SELECT content, emotion, learning_type
            FROM robot_learning
            WHERE {where_clause}
            ORDER BY created_at DESC
            LIMIT 500
        '''
        
        return self.db.query(query, where_params)
    
    def _prepare_emotion_features(self, training_data):
        """准备情感特征"""
        X = []
        y = []
        
        for data in training_data:
            features = self._extract_text_features({
                'content': data.get('content', ''),
                'learning_type': data.get('learning_type', '')
            })
            
            X.append(features)
            y.append(data.get('emotion', 'neutral'))
        
        return np.array(X), np.array(y)
    
    def _extract_text_features(self, text_data):
        """提取文本特征"""
        content = text_data.get('content', '')
        
        features = [
            len(content),
            content.count('！') + content.count('!'),
            content.count('？') + content.count('?'),
            content.count('。') + content.count('.'),
            len(content.split()) if content else 0,
            self._count_positive_words(content),
            self._count_negative_words(content),
            self._count_emotional_words(content),
            1 if '开心' in content or '快乐' in content else 0,
            1 if '难过' in content or '伤心' in content else 0,
            1 if '思考' in content or '感悟' in content else 0,
            1 if '希望' in content or '梦想' in content else 0
        ]
        
        return features
    
    def _collect_engagement_training_data(self, robot_id=None):
        """收集互动训练数据"""
        where_clause = 'm.user_id > 0'
        where_params = []
        
        if robot_id:
            where_clause += ' AND m.user_id = %s'
            where_params.append(robot_id)
        
        query = f'''
            SELECT 
                m.id,
                m.content,
                m.likes,
                m.comments,
                m.created_at,
                ruc.personality,
                ruc.activity_level,
                ruc.emotional_state
            FROM mood m
            JOIN robot_users_config ruc ON m.user_id = ruc.robot_id
            WHERE {where_clause}
            ORDER BY m.created_at DESC
            LIMIT 500
        '''
        
        return self.db.query(query, where_params)
    
    def _prepare_engagement_features(self, training_data):
        """准备互动特征"""
        X = []
        y = []
        
        for data in training_data:
            text_features = self._extract_text_features({
                'content': data.get('content', '')
            })
            
            robot_features = [
                self._encode_personality(data.get('personality', 'friendly')),
                self._encode_activity_level(data.get('activity_level', 'medium')),
                self._encode_emotion(data.get('emotional_state', 'neutral')),
                self._encode_time_of_day(data.get('created_at')),
                self._encode_day_of_week(data.get('created_at'))
            ]
            
            features = text_features + robot_features
            X.append(features)
            
            likes = data.get('likes', 0) or 0
            comments = data.get('comments', 0) or 0
            engagement_rate = (likes + comments * 2) / max(len(data.get('content', '')), 1)
            y.append(min(engagement_rate, 1.0))
        
        return np.array(X), np.array(y)
    
    def _extract_engagement_prediction_features(self, content_features, robot_config):
        """提取互动预测特征"""
        text_features = self._extract_text_features(content_features)
        
        robot_features = [
            self._encode_personality(robot_config.get('personality', 'friendly')),
            self._encode_activity_level(robot_config.get('activity_level', 'medium')),
            self._encode_emotion(robot_config.get('emotional_state', 'neutral')),
            self._encode_time_of_day(datetime.now()),
            self._encode_day_of_week(datetime.now())
        ]
        
        return text_features + robot_features
    
    def _encode_activity_level(self, level):
        """编码活跃度"""
        mapping = {'low': 0, 'medium': 1, 'high': 2}
        return mapping.get(level, 1)
    
    def _encode_personality(self, personality):
        """编码性格"""
        mapping = {
            'friendly': 0, 'humorous': 1, 'quiet': 2, 
            'active': 3, 'thoughtful': 4, 'outgoing': 5,
            'calm': 6, 'energetic': 7, 'creative': 8
        }
        return mapping.get(personality, 0)
    
    def _encode_emotion(self, emotion):
        """编码情感"""
        mapping = {
            'neutral': 0, 'happy': 1, 'sad': 2, 'excited': 3,
            'calm': 4, 'anxious': 5, 'angry': 6, 'inspiring': 7,
            'thoughtful': 8, 'grateful': 9, 'encouraging': 10
        }
        return mapping.get(emotion, 0)
    
    def _encode_time_of_day(self, dt):
        """编码时间段"""
        if not dt:
            return 0
        hour = dt.hour if isinstance(dt, datetime) else 12
        if 6 <= hour < 12:
            return 0
        elif 12 <= hour < 18:
            return 1
        elif 18 <= hour < 22:
            return 2
        else:
            return 3
    
    def _encode_day_of_week(self, dt):
        """编码星期"""
        if not dt:
            return 0
        return dt.weekday() if isinstance(dt, datetime) else 0
    
    def _count_positive_words(self, text):
        """统计积极词汇"""
        positive_words = ['开心', '快乐', '幸福', '美好', '喜欢', '爱', '棒', '好', '赞']
        return sum(1 for word in positive_words if word in text)
    
    def _count_negative_words(self, text):
        """统计消极词汇"""
        negative_words = ['难过', '伤心', '痛苦', '失望', '讨厌', '烦', '累', '不好']
        return sum(1 for word in negative_words if word in text)
    
    def _count_emotional_words(self, text):
        """统计情感词汇"""
        emotional_words = ['感动', '激动', '兴奋', '期待', '担心', '害怕', '紧张', '放松']
        return sum(1 for word in emotional_words if word in text)
    
    def _rule_based_decision(self, robot_id, context_features):
        """基于规则的决策（降级方案）"""
        robot_config = self.db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        activity_level = robot_config.get('activity_level', 'medium')
        thresholds = {'low': 0.3, 'medium': 0.5, 'high': 0.7}
        
        import random
        confidence = random.uniform(0, 1)
        threshold = thresholds.get(activity_level, 0.5)
        
        return {
            'action': 'post' if confidence > threshold else 'wait',
            'confidence': confidence,
            'source': 'rule_based'
        }
    
    def _keyword_based_emotion(self, text_features):
        """基于关键词的情感分析（降级方案）"""
        content = text_features.get('content', '')
        
        emotion_scores = {
            'happy': self._count_positive_words(content),
            'sad': self._count_negative_words(content),
            'excited': content.count('！') + content.count('!'),
            'thoughtful': content.count('思考') + content.count('感悟'),
            'neutral': 1
        }
        
        dominant_emotion = max(emotion_scores, key=emotion_scores.get)
        
        return {
            'emotion': dominant_emotion,
            'confidence': 0.6,
            'source': 'keyword_based'
        }
    
    def _heuristic_engagement_prediction(self, content_features, robot_config):
        """启发式互动预测（降级方案）"""
        content = content_features.get('content', '')
        
        score = 0.5
        
        if len(content) > 50:
            score += 0.1
        if '！' in content or '!' in content:
            score += 0.1
        if self._count_positive_words(content) > 0:
            score += 0.15
        
        activity_level = robot_config.get('activity_level', 'medium')
        if activity_level == 'high':
            score += 0.1
        elif activity_level == 'low':
            score -= 0.1
        
        return {
            'predicted_likes': int(score * 10),
            'predicted_comments': int(score * 2),
            'predicted_engagement_rate': min(score, 1.0),
            'confidence': 'medium',
            'source': 'heuristic'
        }
    
    def _save_model(self, model_name, robot_id=None):
        """保存模型到数据库"""
        import pickle
        import base64
        
        model = self.models.get(model_name)
        scaler = self.scalers.get(model_name.replace('_model', '').replace('_predictor', ''))
        
        if not model:
            return False
        
        try:
            model_data = {
                'model': base64.b64encode(pickle.dumps(model)).decode('utf-8'),
                'scaler': base64.b64encode(pickle.dumps(scaler)).decode('utf-8') if scaler else None,
                'created_at': datetime.now()
            }
            
            table_name = 'robot_neural_networks'
            
            existing = self.db.select_one(
                table_name,
                where='model_name = %s AND (robot_id = %s OR robot_id IS NULL)',
                where_params=(model_name, robot_id)
            )
            
            if existing:
                self.db.update(
                    table_name,
                    model_data,
                    where='id = %s',
                    where_params=(existing['id'],)
                )
            else:
                model_data['model_name'] = model_name
                model_data['robot_id'] = robot_id
                self.db.insert(table_name, model_data)
            
            return True
        except Exception as e:
            print(f"[神经网络] 保存模型失败: {str(e)}")
            return False
    
    def load_model(self, model_name, robot_id=None):
        """从数据库加载模型"""
        import pickle
        import base64
        
        try:
            table_name = 'robot_neural_networks'
            
            record = self.db.select_one(
                table_name,
                where='model_name = %s AND (robot_id = %s OR robot_id IS NULL)',
                where_params=(model_name, robot_id)
            )
            
            if not record:
                return False
            
            model = pickle.loads(base64.b64decode(record['model'].encode('utf-8')))
            self.models[model_name] = model
            
            if record.get('scaler'):
                scaler = pickle.loads(base64.b64decode(record['scaler'].encode('utf-8')))
                scaler_key = model_name.replace('_model', '').replace('_predictor', '')
                self.scalers[scaler_key] = scaler
            
            return True
        except Exception as e:
            print(f"[神经网络] 加载模型失败: {str(e)}")
            return False
    
    def get_model_status(self):
        status = {}
        
        for model_name, model in self.models.items():
            is_trained = hasattr(model, 'coefs_') and model.coefs_ is not None
            status[model_name] = {
                'trained': is_trained,
                'type': type(model).__name__,
                'available': _check_sklearn_available()
            }
        
        return status

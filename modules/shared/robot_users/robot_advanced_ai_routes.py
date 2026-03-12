"""
高级AI能力集成路由
集成Transformer、DQN、情感计算、知识图谱等高级AI能力
"""

from flask import Blueprint, request, jsonify
from config.database import BaseMySql
from common.auth.decorators import token_required

try:
    from modules.shared.robot_users.robot_transformer_service import TransformerService
    TRANSFORMER_AVAILABLE = True
except ImportError:
    TRANSFORMER_AVAILABLE = False

try:
    from modules.shared.robot_users.robot_dqn_service import DQNService
    DQN_AVAILABLE = True
except ImportError:
    DQN_AVAILABLE = False

try:
    from modules.shared.robot_users.robot_emotion_computation_service import EmotionComputationService
    EMOTION_COMPUTATION_AVAILABLE = True
except ImportError:
    EMOTION_COMPUTATION_AVAILABLE = False

try:
    from modules.shared.robot_users.robot_knowledge_graph_service import KnowledgeGraphService
    KNOWLEDGE_GRAPH_AVAILABLE = True
except ImportError:
    KNOWLEDGE_GRAPH_AVAILABLE = False

advanced_ai_routes = Blueprint('advanced_ai_routes', __name__)

_transformer_service = None
_dqn_service = None
_emotion_computation_service = None
_knowledge_graph_service = None

def get_transformer_service():
    global _transformer_service
    if _transformer_service is None and TRANSFORMER_AVAILABLE:
        try:
            _transformer_service = TransformerService()
        except Exception as e:
            print(f"[高级AI] Transformer服务初始化失败: {str(e)}")
    return _transformer_service

def get_dqn_service():
    global _dqn_service
    if _dqn_service is None and DQN_AVAILABLE:
        try:
            _dqn_service = DQNService()
        except Exception as e:
            print(f"[高级AI] DQN服务初始化失败: {str(e)}")
    return _dqn_service

def get_emotion_computation_service():
    global _emotion_computation_service
    if _emotion_computation_service is None and EMOTION_COMPUTATION_AVAILABLE:
        try:
            _emotion_computation_service = EmotionComputationService()
        except Exception as e:
            print(f"[高级AI] 情感计算服务初始化失败: {str(e)}")
    return _emotion_computation_service

def get_knowledge_graph_service():
    global _knowledge_graph_service
    if _knowledge_graph_service is None and KNOWLEDGE_GRAPH_AVAILABLE:
        try:
            _knowledge_graph_service = KnowledgeGraphService()
        except Exception as e:
            print(f"[高级AI] 知识图谱服务初始化失败: {str(e)}")
    return _knowledge_graph_service


@advanced_ai_routes.route('/api/advanced-ai/status', methods=['GET'])
def get_status():
    """获取高级AI服务状态"""
    ts = get_transformer_service()
    ds = get_dqn_service()
    es = get_emotion_computation_service()
    ks = get_knowledge_graph_service()
    
    status = {
        'code': 0,
        'message': 'success',
        'data': {
            'transformer': {
                'available': TRANSFORMER_AVAILABLE,
                'initialized': ts is not None
            },
            'dqn': {
                'available': DQN_AVAILABLE,
                'initialized': ds is not None
            },
            'emotion_computation': {
                'available': EMOTION_COMPUTATION_AVAILABLE,
                'initialized': es is not None
            },
            'knowledge_graph': {
                'available': KNOWLEDGE_GRAPH_AVAILABLE,
                'initialized': ks is not None
            }
        }
    }
    
    if ts:
        status['data']['transformer']['model_info'] = ts.get_model_info()
    
    return jsonify(status)


@advanced_ai_routes.route('/api/advanced-ai/transformer/semantic-search', methods=['POST'])
@token_required
def semantic_search():
    """语义搜索"""
    ts = get_transformer_service()
    if not ts:
        return jsonify({
            'code': 500,
            'message': 'Transformer服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        query = data.get('query')
        limit = data.get('limit', 5)
        
        if not robot_id or not query:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数'
            }), 400
        
        results = ts.semantic_search(query, [], limit)
        
        if robot_id:
            relevant_memories = ts.retrieve_relevant_memories(
                robot_id, query, limit
            )
            results.extend([{
                'document': m['content'],
                'similarity': m.get('relevance_score', 0.5),
                'index': m['id'],
                'type': 'memory'
            } for m in relevant_memories])
        
        results.sort(key=lambda x: x['similarity'], reverse=True)
        results = results[:limit]
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'results': results,
                'query': query,
                'total': len(results)
            }
        })
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'语义搜索失败: {str(e)}'
        }), 500


@advanced_ai_routes.route('/api/advanced-ai/transformer/sentiment-analysis', methods=['POST'])
@token_required
def sentiment_analysis():
    """情感分析"""
    ts = get_transformer_service()
    if not ts:
        return jsonify({
            'code': 500,
            'message': 'Transformer服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        text = data.get('text')
        
        if not text:
            return jsonify({
                'code': 400,
                'message': '缺少文本参数'
            }), 400
        
        result = ts.analyze_sentiment(text)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'情感分析失败: {str(e)}'
        }), 500


@advanced_ai_routes.route('/api/advanced-ai/transformer/generate-text', methods=['POST'])
@token_required
def generate_text():
    """文本生成"""
    ts = get_transformer_service()
    if not ts:
        return jsonify({
            'code': 500,
            'message': 'Transformer服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        prompt = data.get('prompt')
        max_length = data.get('max_length', 100)
        temperature = data.get('temperature', 0.7)
        
        if not prompt:
            return jsonify({
                'code': 400,
                'message': '缺少提示词参数'
            }), 400
        
        generated_text = ts.generate_text(
            prompt, max_length, temperature
        )
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'prompt': prompt,
                'generated_text': generated_text,
                'max_length': max_length,
                'temperature': temperature
            }
        })
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'文本生成失败: {str(e)}'
        }), 500


@advanced_ai_routes.route('/api/advanced-ai/dqn/decision', methods=['POST'])
@token_required
def dqn_decision():
    """DQN决策"""
    ds = get_dqn_service()
    if not ds:
        return jsonify({
            'code': 500,
            'message': 'DQN服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        context = data.get('context', {})
        training = data.get('training', True)
        
        if not robot_id:
            return jsonify({
                'code': 400,
                'message': '缺少robot_id参数'
            }), 400
        
        db = BaseMySql()
        robot_config = db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if not robot_config:
            return jsonify({
                'code': 404,
                'message': '机器人不存在'
            }), 404
        
        context['emotional_state'] = context.get('emotional_state', 
                                                robot_config.get('emotional_state', 'neutral'))
        
        decision = ds.make_decision(robot_id, context, training)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': decision
        })
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'DQN决策失败: {str(e)}'
        }), 500


@advanced_ai_routes.route('/api/advanced-ai/dqn/train', methods=['POST'])
@token_required
def dqn_train():
    """DQN训练"""
    ds = get_dqn_service()
    if not ds:
        return jsonify({
            'code': 500,
            'message': 'DQN服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        max_steps = data.get('max_steps', 100)
        
        if not robot_id:
            return jsonify({
                'code': 400,
                'message': '缺少robot_id参数'
            }), 400
        
        result = ds.train_episode(robot_id, max_steps)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'DQN训练失败: {str(e)}'
        }), 500


@advanced_ai_routes.route('/api/advanced-ai/dqn/evaluate', methods=['POST'])
@token_required
def dqn_evaluate():
    """DQN评估"""
    ds = get_dqn_service()
    if not ds:
        return jsonify({
            'code': 500,
            'message': 'DQN服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        num_episodes = data.get('num_episodes', 10)
        
        if not robot_id:
            return jsonify({
                'code': 400,
                'message': '缺少robot_id参数'
            }), 400
        
        result = ds.evaluate_policy(robot_id, num_episodes)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'DQN评估失败: {str(e)}'
        }), 500


@advanced_ai_routes.route('/api/advanced-ai/emotion/analyze', methods=['POST'])
@token_required
def emotion_analyze():
    """情感分析"""
    es = get_emotion_computation_service()
    if not es:
        return jsonify({
            'code': 500,
            'message': '情感计算服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        text = data.get('text')
        
        if not text:
            return jsonify({
                'code': 400,
                'message': '缺少文本参数'
            }), 400
        
        result = es.analyze_emotion(text)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'情感分析失败: {str(e)}'
        }), 500


@advanced_ai_routes.route('/api/advanced-ai/emotion/update', methods=['POST'])
@token_required
def emotion_update():
    """更新情感状态"""
    es = get_emotion_computation_service()
    if not es:
        return jsonify({
            'code': 500,
            'message': '情感计算服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        stimulus = data.get('stimulus')
        
        if not robot_id or not stimulus:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数'
            }), 400
        
        result = es.update_robot_emotion(robot_id, stimulus)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'情感更新失败: {str(e)}'
        }), 500


@advanced_ai_routes.route('/api/advanced-ai/emotion/history', methods=['POST'])
@token_required
def emotion_history():
    """获取情感历史"""
    es = get_emotion_computation_service()
    if not es:
        return jsonify({
            'code': 500,
            'message': '情感计算服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        days = data.get('days', 7)
        
        if not robot_id:
            return jsonify({
                'code': 400,
                'message': '缺少robot_id参数'
            }), 400
        
        result = es.get_emotion_history_analysis(
            robot_id, days
        )
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取情感历史失败: {str(e)}'
        }), 500


@advanced_ai_routes.route('/api/advanced-ai/emotion/contagion', methods=['POST'])
@token_required
def emotion_contagion():
    """情感传染"""
    es = get_emotion_computation_service()
    if not es:
        return jsonify({
            'code': 500,
            'message': '情感计算服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        source_user_id = data.get('source_user_id')
        
        if not robot_id or not source_user_id:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数'
            }), 400
        
        result = es.simulate_emotional_contagion(
            robot_id, source_user_id
        )
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'情感传染失败: {str(e)}'
        }), 500


@advanced_ai_routes.route('/api/advanced-ai/knowledge/add', methods=['POST'])
@token_required
def knowledge_add():
    """添加知识"""
    ks = get_knowledge_graph_service()
    if not ks:
        return jsonify({
            'code': 500,
            'message': '知识图谱服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        text = data.get('text')
        source_type = data.get('source_type', 'user_input')
        
        if not robot_id or not text:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数'
            }), 400
        
        result = ks.add_knowledge(
            robot_id, text, source_type
        )
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'添加知识失败: {str(e)}'
        }), 500


@advanced_ai_routes.route('/api/advanced-ai/knowledge/query', methods=['POST'])
@token_required
def knowledge_query():
    """查询知识"""
    ks = get_knowledge_graph_service()
    if not ks:
        return jsonify({
            'code': 500,
            'message': '知识图谱服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        query_type = data.get('query_type')
        kwargs = data.get('kwargs', {})
        
        if not robot_id or not query_type:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数'
            }), 400
        
        results = ks.query_knowledge(
            robot_id, query_type, **kwargs
        )
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'results': results,
                'total': len(results)
            }
        })
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'查询知识失败: {str(e)}'
        }), 500


@advanced_ai_routes.route('/api/advanced-ai/knowledge/infer', methods=['POST'])
@token_required
def knowledge_infer():
    """推理知识"""
    ks = get_knowledge_graph_service()
    if not ks:
        return jsonify({
            'code': 500,
            'message': '知识图谱服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        entity = data.get('entity')
        
        if not robot_id or not entity:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数'
            }), 400
        
        inferences = ks.infer_knowledge(robot_id, entity)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'inferences': inferences,
                'total': len(inferences)
            }
        })
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'推理知识失败: {str(e)}'
        }), 500


@advanced_ai_routes.route('/api/advanced-ai/knowledge/explain', methods=['POST'])
@token_required
def knowledge_explain():
    """解释关系"""
    ks = get_knowledge_graph_service()
    if not ks:
        return jsonify({
            'code': 500,
            'message': '知识图谱服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        entity1 = data.get('entity1')
        entity2 = data.get('entity2')
        
        if not robot_id or not entity1 or not entity2:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数'
            }), 400
        
        explanation = ks.explain_relation(
            robot_id, entity1, entity2
        )
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': explanation
        })
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'解释关系失败: {str(e)}'
        }), 500


@advanced_ai_routes.route('/api/advanced-ai/knowledge/statistics', methods=['POST'])
@token_required
def knowledge_statistics():
    """获取图谱统计"""
    ks = get_knowledge_graph_service()
    if not ks:
        return jsonify({
            'code': 500,
            'message': '知识图谱服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        
        if not robot_id:
            return jsonify({
                'code': 400,
                'message': '缺少robot_id参数'
            }), 400
        
        stats = ks.get_graph_statistics(robot_id)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': stats
        })
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取图谱统计失败: {str(e)}'
        }), 500


@advanced_ai_routes.route('/api/advanced-ai/integrated-decision', methods=['POST'])
@token_required
def integrated_decision():
    """集成决策：结合所有高级AI能力"""
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        context = data.get('context', {})
        
        if not robot_id:
            return jsonify({
                'code': 400,
                'message': '缺少robot_id参数'
            }), 400
        
        db = BaseMySql()
        robot_config = db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if not robot_config:
            return jsonify({
                'code': 404,
                'message': '机器人不存在'
            }), 404
        
        decision_info = {
            'robot_id': robot_id,
            'timestamp': str(datetime.now()),
            'services': {}
        }
        
        ds = get_dqn_service()
        es = get_emotion_computation_service()
        ks = get_knowledge_graph_service()
        ts = get_transformer_service()
        
        if ds:
            dqn_decision = ds.make_decision(robot_id, context, training=False)
            decision_info['services']['dqn'] = dqn_decision
        
        if es:
            stimulus = context.get('stimulus', '')
            if stimulus:
                emotion_analysis = es.analyze_emotion(stimulus)
                decision_info['services']['emotion'] = emotion_analysis
        
        if ks and 'query' in context:
            query = context['query']
            knowledge_results = ks.query_knowledge(
                robot_id, 'connected_entities', entity_id=query, max_hops=2
            )
            decision_info['services']['knowledge'] = knowledge_results
        
        if ts and 'prompt' in context:
            prompt = context['prompt']
            relevant_memories = ts.retrieve_relevant_memories(
                robot_id, prompt, limit=3
            )
            decision_info['services']['transformer'] = {
                'relevant_memories': relevant_memories
            }
        
        final_decision = {
            'action': 'wait',
            'confidence': 0.5,
            'reason': '综合分析结果'
        }
        
        if 'dqn' in decision_info['services']:
            final_decision['action'] = decision_info['services']['dqn']['action']
            final_decision['confidence'] = decision_info['services']['dqn']['confidence']
        
        decision_info['final_decision'] = final_decision
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': decision_info
        })
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'集成决策失败: {str(e)}'
        }), 500
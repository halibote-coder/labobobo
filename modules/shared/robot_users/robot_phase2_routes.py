"""
第二阶段高级AI能力API路由
提供记忆网络、心智理论、在线学习、元学习等高级AI能力的API接口
"""

from flask import Blueprint, request, jsonify
from common.auth.decorators import token_required

try:
    from modules.shared.robot_users.robot_phase2_integration import Phase2AIIntegrationService
    PHASE2_AVAILABLE = True
except ImportError:
    PHASE2_AVAILABLE = False

phase2_routes = Blueprint('phase2_routes', __name__)

_phase2_integration_service = None

def get_phase2_service():
    """延迟加载第二阶段集成服务"""
    global _phase2_integration_service
    if _phase2_integration_service is None and PHASE2_AVAILABLE:
        try:
            _phase2_integration_service = Phase2AIIntegrationService()
            print("[第二阶段] 集成服务初始化成功")
        except Exception as e:
            print(f"[第二阶段] 集成服务初始化失败: {str(e)}")
    return _phase2_integration_service


@phase2_routes.route('/api/phase2/status', methods=['GET'])
def get_status():
    """获取第二阶段服务状态"""
    service = get_phase2_service()
    if not service:
        return jsonify({
            'code': 500,
            'message': '第二阶段集成服务未初始化'
        }), 500
    
    try:
        status = service.get_service_status()
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': status
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取状态失败: {str(e)}'
        }), 500


@phase2_routes.route('/api/phase2/social-interaction', methods=['POST'])
@token_required
def enhanced_social_interaction():
    """增强的社交互动"""
    service = get_phase2_service()
    if not service:
        return jsonify({
            'code': 500,
            'message': '第二阶段集成服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        other_id = data.get('other_id')
        interaction_type = data.get('interaction_type')
        content = data.get('content')
        
        if not robot_id or not other_id or not interaction_type or not content:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数'
            }), 400
        
        result = service.enhanced_social_interaction(
            robot_id, other_id, interaction_type, content
        )
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'社交互动失败: {str(e)}'
        }), 500


@phase2_routes.route('/api/phase2/content-generation', methods=['POST'])
@token_required
def adaptive_content_generation():
    """自适应内容生成"""
    service = get_phase2_service()
    if not service:
        return jsonify({
            'code': 500,
            'message': '第二阶段集成服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        context = data.get('context')
        content_type = data.get('content_type', 'post')
        
        if not robot_id or not context:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数'
            }), 400
        
        result = service.adaptive_content_generation(
            robot_id, context, content_type
        )
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'内容生成失败: {str(e)}'
        }), 500


@phase2_routes.route('/api/phase2/cognitive-reasoning', methods=['POST'])
@token_required
def cognitive_reasoning():
    """认知推理"""
    service = get_phase2_service()
    if not service:
        return jsonify({
            'code': 500,
            'message': '第二阶段集成服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        situation = data.get('situation')
        
        if not robot_id or not situation:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数'
            }), 400
        
        result = service.cognitive_reasoning(robot_id, situation)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'认知推理失败: {str(e)}'
        }), 500


@phase2_routes.route('/api/phase2/continuous-learning', methods=['POST'])
@token_required
def continuous_learning():
    """持续学习"""
    service = get_phase2_service()
    if not service:
        return jsonify({
            'code': 500,
            'message': '第二阶段集成服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        learning_data = data.get('learning_data', [])
        learning_strategy = data.get('learning_strategy', 'balanced')
        
        if not robot_id:
            return jsonify({
                'code': 400,
                'message': '缺少robot_id参数'
            }), 400
        
        result = service.continuous_learning(
            robot_id, learning_data, learning_strategy
        )
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'持续学习失败: {str(e)}'
        }), 500


@phase2_routes.route('/api/phase2/cognitive-profile', methods=['POST'])
@token_required
def get_comprehensive_cognitive_profile():
    """获取综合认知档案"""
    service = get_phase2_service()
    if not service:
        return jsonify({
            'code': 500,
            'message': '第二阶段集成服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        
        if not robot_id:
            return jsonify({
                'code': 400,
                'message': '缺少robot_id参数'
            }), 400
        
        profile = service.get_comprehensive_cognitive_profile(robot_id)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': profile
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取认知档案失败: {str(e)}'
        }), 500


@phase2_routes.route('/api/phase2/simulate-cognition', methods=['POST'])
@token_required
def simulate_human_like_cognition():
    """模拟类人认知"""
    service = get_phase2_service()
    if not service:
        return jsonify({
            'code': 500,
            'message': '第二阶段集成服务未初始化'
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
        
        result = service.simulate_human_like_cognition(robot_id, stimulus)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'模拟认知失败: {str(e)}'
        }), 500


@phase2_routes.route('/api/phase2/train-all', methods=['POST'])
@token_required
def train_all_models():
    """训练所有模型"""
    service = get_phase2_service()
    if not service:
        return jsonify({
            'code': 500,
            'message': '第二阶段集成服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        
        if not robot_id:
            return jsonify({
                'code': 400,
                'message': '缺少robot_id参数'
            }), 400
        
        results = service.train_all_models(robot_id)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': results
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'训练模型失败: {str(e)}'
        }), 500
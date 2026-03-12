"""
第三阶段高级AI能力API路由
提供因果推理、创造性思维、意识模拟、元认知、跨模态学习等高级AI能力的API接口
"""

from flask import Blueprint, request, jsonify
from common.auth.decorators import token_required

try:
    from modules.shared.robot_users.robot_phase3_integration import Phase3Integration
    PHASE3_AVAILABLE = True
except ImportError:
    PHASE3_AVAILABLE = False

phase3_routes = Blueprint('phase3_routes', __name__)

_phase3_integration = None

def get_phase3_service():
    """延迟加载第三阶段集成服务"""
    global _phase3_integration
    if _phase3_integration is None and PHASE3_AVAILABLE:
        try:
            _phase3_integration = Phase3Integration()
            print("[第三阶段] 集成服务初始化成功")
        except Exception as e:
            print(f"[第三阶段] 集成服务初始化失败: {str(e)}")
    return _phase3_integration


@phase3_routes.route('/api/phase3/status', methods=['GET'])
def get_status():
    """获取第三阶段服务状态"""
    service = get_phase3_service()
    if not service:
        return jsonify({
            'code': 500,
            'message': '第三阶段集成服务未初始化'
        }), 500
    
    try:
        data = request.get_json() if request.is_json else {}
        robot_id = data.get('robot_id')
        
        if robot_id:
            status = service.get_integration_status(robot_id)
        else:
            status = {
                'capabilities': service.get_capabilities_summary(),
                'service_available': True
            }
        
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


@phase3_routes.route('/api/phase3/initialize', methods=['POST'])
@token_required
def initialize_integration():
    """初始化第三阶段集成"""
    service = get_phase3_service()
    if not service:
        return jsonify({
            'code': 500,
            'message': '第三阶段集成服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        
        if not robot_id:
            return jsonify({
                'code': 400,
                'message': '缺少robot_id参数'
            }), 400
        
        result = service.initialize_integration(robot_id)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'初始化集成失败: {str(e)}'
        }), 500


@phase3_routes.route('/api/phase3/process-task', methods=['POST'])
@token_required
def process_complex_task():
    """处理复杂任务"""
    service = get_phase3_service()
    if not service:
        return jsonify({
            'code': 500,
            'message': '第三阶段集成服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        task = data.get('task')
        
        if not robot_id or not task:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数'
            }), 400
        
        result = service.process_complex_task(robot_id, task)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'处理复杂任务失败: {str(e)}'
        }), 500


@phase3_routes.route('/api/phase3/causal-creativity', methods=['POST'])
@token_required
def integrate_causal_creativity():
    """集成因果推理和创造性思维"""
    service = get_phase3_service()
    if not service:
        return jsonify({
            'code': 500,
            'message': '第三阶段集成服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        seed_concept = data.get('seed_concept')
        
        if not robot_id or not seed_concept:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数'
            }), 400
        
        result = service.integrate_causal_creativity(robot_id, seed_concept)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'因果创造性集成失败: {str(e)}'
        }), 500


@phase3_routes.route('/api/phase3/consciousness-metacognition', methods=['POST'])
@token_required
def integrate_consciousness_metacognition():
    """集成意识模拟和元认知"""
    service = get_phase3_service()
    if not service:
        return jsonify({
            'code': 500,
            'message': '第三阶段集成服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        task_context = data.get('task_context')
        
        if not robot_id or not task_context:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数'
            }), 400
        
        result = service.integrate_consciousness_metacognition(
            robot_id, task_context
        )
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'意识元认知集成失败: {str(e)}'
        }), 500


@phase3_routes.route('/api/phase3/multi-modal-consciousness', methods=['POST'])
@token_required
def integrate_multi_modal_consciousness():
    """集成跨模态学习和意识模拟"""
    service = get_phase3_service()
    if not service:
        return jsonify({
            'code': 500,
            'message': '第三阶段集成服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        multi_modal_inputs = data.get('multi_modal_inputs')
        
        if not robot_id or not multi_modal_inputs:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数'
            }), 400
        
        result = service.integrate_multi_modal_consciousness(
            robot_id, multi_modal_inputs
        )
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'跨模态意识集成失败: {str(e)}'
        }), 500


@phase3_routes.route('/api/phase3/causal-reasoning/infer', methods=['POST'])
@token_required
def causal_inference():
    """因果推理"""
    service = get_phase3_service()
    if not service:
        return jsonify({
            'code': 500,
            'message': '第三阶段集成服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        causal_query = data.get('causal_query')
        
        if not robot_id or not causal_query:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数'
            }), 400
        
        result = service.causal_reasoning.perform_causal_inference(
            robot_id, causal_query
        )
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'因果推理失败: {str(e)}'
        }), 500


@phase3_routes.route('/api/phase3/creative-thinking/generate', methods=['POST'])
@token_required
def creative_content_generation():
    """创造性内容生成"""
    service = get_phase3_service()
    if not service:
        return jsonify({
            'code': 500,
            'message': '第三阶段集成服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        creative_task = data.get('creative_task')
        
        if not robot_id or not creative_task:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数'
            }), 400
        
        result = service.creative_thinking.generate_creative_content(
            robot_id, creative_task
        )
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'创造性内容生成失败: {str(e)}'
        }), 500


@phase3_routes.route('/api/phase3/consciousness/process', methods=['POST'])
@token_required
def conscious_processing():
    """意识处理"""
    service = get_phase3_service()
    if not service:
        return jsonify({
            'code': 500,
            'message': '第三阶段集成服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        stimuli = data.get('stimuli', [])
        
        if not robot_id:
            return jsonify({
                'code': 400,
                'message': '缺少robot_id参数'
            }), 400
        
        result = service.consciousness.simulate_conscious_processing(
            robot_id, stimuli
        )
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'意识处理失败: {str(e)}'
        }), 500


@phase3_routes.route('/api/phase3/metacognitive/reflect', methods=['POST'])
@token_required
def self_reflection():
    """自我反思"""
    service = get_phase3_service()
    if not service:
        return jsonify({
            'code': 500,
            'message': '第三阶段集成服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        context = data.get('context')
        performance = data.get('performance')
        
        if not robot_id or not context or not performance:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数'
            }), 400
        
        result = service.metacognitive.perform_self_reflection(
            robot_id, context, performance
        )
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'自我反思失败: {str(e)}'
        }), 500


@phase3_routes.route('/api/phase3/cross-modal/process', methods=['POST'])
@token_required
def cross_modal_processing():
    """跨模态处理"""
    service = get_phase3_service()
    if not service:
        return jsonify({
            'code': 500,
            'message': '第三阶段集成服务未初始化'
        }), 500
    
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        multi_modal_inputs = data.get('multi_modal_inputs')
        fusion_method = data.get('fusion_method', 'attention')
        
        if not robot_id or not multi_modal_inputs:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数'
            }), 400
        
        result = service.cross_modal_learning.process_multi_modal_input(
            robot_id, multi_modal_inputs, fusion_method
        )
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'跨模态处理失败: {str(e)}'
        }), 500


@phase3_routes.route('/api/phase3/capabilities', methods=['GET'])
def get_capabilities():
    """获取能力摘要"""
    service = get_phase3_service()
    if not service:
        return jsonify({
            'code': 500,
            'message': '第三阶段集成服务未初始化'
        }), 500
    
    try:
        capabilities = service.get_capabilities_summary()
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': capabilities
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取能力摘要失败: {str(e)}'
        }), 500
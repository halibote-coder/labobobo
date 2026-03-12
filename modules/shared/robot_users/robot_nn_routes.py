"""
机器人神经网络API路由
提供神经网络模型的训练、预测和管理接口
"""

from flask import Blueprint, request, jsonify
from modules.shared.robot_users.robot_neural_network_service import RobotNeuralNetworkService, NEURAL_NETWORK_AVAILABLE

robot_nn_bp = Blueprint('robot_neural_network', __name__, url_prefix='/api/robot_nn')


@robot_nn_bp.route('/status', methods=['GET'])
def get_nn_status():
    """获取神经网络服务状态"""
    if not NEURAL_NETWORK_AVAILABLE:
        return jsonify({
            'code': 503,
            'message': '神经网络服务不可用，请安装scikit-learn',
            'data': {
                'available': False,
                'reason': 'scikit-learn未安装'
            }
        })
    
    try:
        nn_service = RobotNeuralNetworkService()
        status = nn_service.get_model_status()
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'available': True,
                'models': status
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取神经网络状态失败: {str(e)}',
            'data': {}
        }), 500


@robot_nn_bp.route('/train/decision', methods=['POST'])
def train_decision_model():
    """训练决策模型"""
    if not NEURAL_NETWORK_AVAILABLE:
        return jsonify({
            'code': 503,
            'message': '神经网络服务不可用',
            'data': {}
        }), 503
    
    try:
        data = request.get_json() or {}
        robot_id = data.get('robot_id')
        retrain = data.get('retrain', False)
        
        nn_service = RobotNeuralNetworkService()
        result = nn_service.train_decision_model(robot_id, retrain)
        
        if result['success']:
            return jsonify({
                'code': 0,
                'message': '决策模型训练成功',
                'data': result
            })
        else:
            return jsonify({
                'code': 400,
                'message': result['message'],
                'data': result
            }), 400
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'训练决策模型失败: {str(e)}',
            'data': {}
        }), 500


@robot_nn_bp.route('/train/emotion', methods=['POST'])
def train_emotion_model():
    """训练情感分析模型"""
    if not NEURAL_NETWORK_AVAILABLE:
        return jsonify({
            'code': 503,
            'message': '神经网络服务不可用',
            'data': {}
        }), 503
    
    try:
        data = request.get_json() or {}
        robot_id = data.get('robot_id')
        
        nn_service = RobotNeuralNetworkService()
        result = nn_service.train_emotion_model(robot_id)
        
        if result['success']:
            return jsonify({
                'code': 0,
                'message': '情感模型训练成功',
                'data': result
            })
        else:
            return jsonify({
                'code': 400,
                'message': result['message'],
                'data': result
            }), 400
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'训练情感模型失败: {str(e)}',
            'data': {}
        }), 500


@robot_nn_bp.route('/train/engagement', methods=['POST'])
def train_engagement_model():
    """训练互动预测模型"""
    if not NEURAL_NETWORK_AVAILABLE:
        return jsonify({
            'code': 503,
            'message': '神经网络服务不可用',
            'data': {}
        }), 503
    
    try:
        data = request.get_json() or {}
        robot_id = data.get('robot_id')
        
        nn_service = RobotNeuralNetworkService()
        result = nn_service.train_engagement_predictor(robot_id)
        
        if result['success']:
            return jsonify({
                'code': 0,
                'message': '互动预测模型训练成功',
                'data': result
            })
        else:
            return jsonify({
                'code': 400,
                'message': result['message'],
                'data': result
            }), 400
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'训练互动预测模型失败: {str(e)}',
            'data': {}
        }), 500


@robot_nn_bp.route('/train/all', methods=['POST'])
def train_all_models():
    """训练所有模型"""
    if not NEURAL_NETWORK_AVAILABLE:
        return jsonify({
            'code': 503,
            'message': '神经网络服务不可用',
            'data': {}
        }), 503
    
    try:
        data = request.get_json() or {}
        robot_id = data.get('robot_id')
        
        nn_service = RobotNeuralNetworkService()
        
        results = {
            'decision': nn_service.train_decision_model(robot_id),
            'emotion': nn_service.train_emotion_model(robot_id),
            'engagement': nn_service.train_engagement_predictor(robot_id)
        }
        
        success_count = sum(1 for r in results.values() if r.get('success'))
        
        return jsonify({
            'code': 0,
            'message': f'训练完成，成功{success_count}/3个模型',
            'data': {
                'results': results,
                'success_count': success_count
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'训练所有模型失败: {str(e)}',
            'data': {}
        }), 500


@robot_nn_bp.route('/predict/decision/<int:robot_id>', methods=['POST'])
def predict_decision(robot_id):
    """预测机器人决策"""
    if not NEURAL_NETWORK_AVAILABLE:
        return jsonify({
            'code': 503,
            'message': '神经网络服务不可用',
            'data': {}
        }), 503
    
    try:
        data = request.get_json() or {}
        context_features = data.get('context_features', {})
        
        nn_service = RobotNeuralNetworkService()
        prediction = nn_service.predict_decision(robot_id, context_features)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': prediction
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'预测决策失败: {str(e)}',
            'data': {}
        }), 500


@robot_nn_bp.route('/predict/emotion', methods=['POST'])
def predict_emotion():
    """预测文本情感"""
    if not NEURAL_NETWORK_AVAILABLE:
        return jsonify({
            'code': 503,
            'message': '神经网络服务不可用',
            'data': {}
        }), 503
    
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({
                'code': 400,
                'message': '缺少文本参数',
                'data': {}
            }), 400
        
        text_features = {'content': data['text']}
        
        nn_service = RobotNeuralNetworkService()
        prediction = nn_service.predict_emotion(text_features)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': prediction
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'预测情感失败: {str(e)}',
            'data': {}
        }), 500


@robot_nn_bp.route('/predict/engagement', methods=['POST'])
def predict_engagement():
    """预测内容互动率"""
    if not NEURAL_NETWORK_AVAILABLE:
        return jsonify({
            'code': 503,
            'message': '神经网络服务不可用',
            'data': {}
        }), 503
    
    try:
        data = request.get_json()
        if not data or 'content' not in data or 'robot_id' not in data:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数',
                'data': {}
            }), 400
        
        from config.database import BaseMySql
        db = BaseMySql()
        
        robot_config = db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(data['robot_id'],)
        )
        
        if not robot_config:
            return jsonify({
                'code': 404,
                'message': '机器人不存在',
                'data': {}
            }), 404
        
        content_features = {'content': data['content']}
        
        nn_service = RobotNeuralNetworkService()
        prediction = nn_service.predict_engagement(content_features, robot_config)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': prediction
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'预测互动率失败: {str(e)}',
            'data': {}
        }), 500


@robot_nn_bp.route('/load/<model_name>', methods=['POST'])
def load_model(model_name):
    """加载模型"""
    if not NEURAL_NETWORK_AVAILABLE:
        return jsonify({
            'code': 503,
            'message': '神经网络服务不可用',
            'data': {}
        }), 503
    
    try:
        data = request.get_json() or {}
        robot_id = data.get('robot_id')
        
        nn_service = RobotNeuralNetworkService()
        success = nn_service.load_model(model_name, robot_id)
        
        if success:
            return jsonify({
                'code': 0,
                'message': f'模型{model_name}加载成功',
                'data': {'model_name': model_name}
            })
        else:
            return jsonify({
                'code': 404,
                'message': f'模型{model_name}不存在',
                'data': {}
            }), 404
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'加载模型失败: {str(e)}',
            'data': {}
        }), 500

"""
AI人格生成器
为机器人用户生成独特的人格、说话风格和情绪状态
"""
import random
import json
from modules.shared.ai_robot.ai_robot_services import AIRobotService


class AIPersonalityGenerator:
    """AI人格生成器"""

    def __init__(self):
        self.ai_service = AIRobotService()

    def generate_personality(self):
        """生成随机性格"""
        personalities = [
            'friendly', 'humorous', 'quiet', 'active', 'thoughtful',
            'outgoing', 'calm', 'energetic', 'creative', 'practical',
            'optimistic', 'sincere', 'gentle', 'confident', 'humble',
            'introverted', 'extroverted', 'analytical', 'emotional', 'rational'
        ]
        return random.choice(personalities)

    def generate_speaking_style(self):
        """生成说话风格"""
        styles = [
            'casual', 'formal', 'humorous', 'poetic', 'direct',
            'gentle', 'enthusiastic', 'sarcastic', 'philosophical', 'friendly'
        ]
        return random.choice(styles)

    def generate_emotional_state(self):
        """生成初始情绪状态"""
        states = [
            'happy', 'calm', 'excited', 'thoughtful', 'content',
            'curious', 'peaceful', 'cheerful', 'relaxed', 'optimistic'
        ]
        return random.choice(states)

    def generate_personality_traits(self, personality_type):
        """根据性格类型生成人格特质"""
        traits_map = {
            'friendly': {
                'traits': ['热心', '友善', '乐于助人', '善于倾听', '温暖'],
                'keywords': ['朋友', '帮助', '分享', '温暖', '快乐']
            },
            'humorous': {
                'traits': ['幽默', '风趣', '机智', '乐观', '爱开玩笑'],
                'keywords': ['哈哈', '有趣', '搞笑', '开心', '笑']
            },
            'quiet': {
                'traits': ['内向', '文静', '深思熟虑', '善于观察', '低调'],
                'keywords': ['安静', '思考', '观察', '平静', '简单']
            },
            'active': {
                'traits': ['活跃', '充满活力', '积极', '热情', '行动派'],
                'keywords': ['运动', '活动', '热情', '活力', '积极']
            },
            'thoughtful': {
                'traits': ['深思熟虑', '理性', '善于分析', '有深度', '智慧'],
                'keywords': ['思考', '分析', '理解', '智慧', '深度']
            },
            'outgoing': {
                'traits': ['外向', '开朗', '善于交际', '热情', '自信'],
                'keywords': ['社交', '交流', '开朗', '热情', '朋友']
            },
            'calm': {
                'traits': ['冷静', '稳重', '平和', '理性', '从容'],
                'keywords': ['平静', '冷静', '稳重', '理性', '从容']
            },
            'energetic': {
                'traits': ['精力充沛', '充满活力', '积极向上', '热情洋溢', '行动力强'],
                'keywords': ['活力', '能量', '热情', '积极', '行动']
            },
            'creative': {
                'traits': ['富有创意', '想象力丰富', '艺术感', '独特', '创新'],
                'keywords': ['创意', '想象', '艺术', '独特', '创新']
            },
            'practical': {
                'traits': ['务实', '实际', '注重效率', '脚踏实地', '现实'],
                'keywords': ['实际', '效率', '务实', '现实', '实用']
            },
            'optimistic': {
                'traits': ['乐观', '积极', '向上', '充满希望', '正能量'],
                'keywords': ['乐观', '积极', '希望', '正能量', '向上']
            },
            'sincere': {
                'traits': ['真诚', '诚实', '可靠', '值得信赖', '正直'],
                'keywords': ['真诚', '诚实', '可靠', '信任', '正直']
            },
            'gentle': {
                'traits': ['温柔', '体贴', '善解人意', '细腻', '温和'],
                'keywords': ['温柔', '体贴', '理解', '细腻', '温和']
            },
            'confident': {
                'traits': ['自信', '果断', '有主见', '坚定', '勇敢'],
                'keywords': ['自信', '果断', '坚定', '勇敢', '主见']
            },
            'humble': {
                'traits': ['谦虚', '低调', '好学', '虚心', '低调'],
                'keywords': ['谦虚', '学习', '低调', '虚心', '进步']
            },
            'introverted': {
                'traits': ['内向', '独立', '善于思考', '喜欢独处', '深度'],
                'keywords': ['独处', '思考', '独立', '深度', '安静']
            },
            'extroverted': {
                'traits': ['外向', '善于表达', '喜欢社交', '热情', '开朗'],
                'keywords': ['社交', '表达', '热情', '开朗', '交流']
            },
            'analytical': {
                'traits': ['善于分析', '逻辑性强', '理性', '注重细节', '严谨'],
                'keywords': ['分析', '逻辑', '理性', '细节', '严谨']
            },
            'emotional': {
                'traits': ['情感丰富', '感性', '善于共情', '热情', '真诚'],
                'keywords': ['情感', '感性', '共情', '热情', '真诚']
            },
            'rational': {
                'traits': ['理性', '逻辑清晰', '客观', '冷静', '务实'],
                'keywords': ['理性', '逻辑', '客观', '冷静', '务实']
            }
        }
        
        traits = traits_map.get(personality_type, traits_map['friendly'])
        
        selected_traits = random.sample(traits['traits'], 3)
        selected_keywords = random.sample(traits['keywords'], 4)
        
        return {
            'traits': selected_traits,
            'keywords': selected_keywords,
            'description': f"一个{', '.join(selected_traits)}的人"
        }

    def generate_interests(self, profession):
        """根据职业生成兴趣爱好"""
        interests_map = {
            'programmer': ['编程', '技术', '游戏', '阅读', '音乐', '电影', '运动', '旅行', '美食', '摄影'],
            'designer': ['设计', '艺术', '摄影', '旅行', '音乐', '电影', '时尚', '美食', '阅读', '展览'],
            'teacher': ['阅读', '写作', '音乐', '旅行', '美食', '园艺', '电影', '教育', '心理学', '文化'],
            'doctor': ['医学', '阅读', '运动', '音乐', '旅行', '美食', '健康', '心理学', '电影', '园艺'],
            'chef': ['烹饪', '美食', '旅行', '摄影', '音乐', '电影', '阅读', '园艺', '运动', '文化'],
            'photographer': ['摄影', '旅行', '艺术', '电影', '音乐', '阅读', '自然', '美食', '运动', '文化'],
            'writer': ['写作', '阅读', '电影', '音乐', '旅行', '文化', '艺术', '心理学', '历史', '哲学'],
            'athlete': ['运动', '健身', '旅行', '音乐', '电影', '美食', '阅读', '摄影', '户外', '冒险'],
            'musician': ['音乐', '创作', '演出', '旅行', '电影', '阅读', '艺术', '摄影', '美食', '文化'],
            'traveler': ['旅行', '摄影', '美食', '文化', '音乐', '电影', '阅读', '户外', '冒险', '艺术']
        }
        
        interests = interests_map.get(profession, interests_map['programmer'])
        selected_interests = random.sample(interests, 5)
        
        return {
            'main_interests': selected_interests[:3],
            'other_interests': selected_interests[3:],
            'description': f"喜欢{', '.join(selected_interests)}"
        }

    def generate_complete_personality(self, profession='general'):
        """生成完整的人格配置"""
        personality_type = self.generate_personality()
        speaking_style = self.generate_speaking_style()
        emotional_state = self.generate_emotional_state()
        personality_traits = self.generate_personality_traits(personality_type)
        interests = self.generate_interests(profession)
        
        return {
            'personality': personality_type,
            'speaking_style': speaking_style,
            'emotional_state': emotional_state,
            'personality_traits': personality_traits,
            'interests': interests
        }

    def generate_personality_description(self, personality_config):
        """生成人格描述（用于DeepSeek API）"""
        personality = personality_config['personality']
        speaking_style = personality_config['speaking_style']
        emotional_state = personality_config['emotional_state']
        traits = personality_config['personality_traits']
        interests = personality_config['interests']
        
        description = f"""
你是一个{traits['description']}。
你的性格特点是：{', '.join(traits['traits'])}。
你的说话风格是：{speaking_style}。
你当前的情绪状态是：{emotional_state}。
你的兴趣爱好包括：{', '.join(interests['main_interests'])}。
你经常使用的关键词有：{', '.join(traits['keywords'])}。

请根据你的人格特质和当前情绪状态，自然地表达自己。不要过于正式，要像在朋友圈分享一样真实自然。
"""
        return description.strip()

    def update_emotional_state(self, current_state):
        """更新情绪状态（模拟情绪变化）"""
        state_transitions = {
            'happy': ['excited', 'cheerful', 'content', 'optimistic', 'calm', 'confident'],
            'sad': ['thoughtful', 'calm', 'content', 'peaceful', 'relaxed', 'nostalgic'],
            'angry': ['calm', 'thoughtful', 'relaxed', 'peaceful', 'content', 'tired'],
            'excited': ['happy', 'cheerful', 'energetic', 'enthusiastic', 'optimistic', 'confident'],
            'calm': ['peaceful', 'relaxed', 'content', 'thoughtful', 'happy', 'confident'],
            'thoughtful': ['calm', 'peaceful', 'content', 'relaxed', 'happy', 'nostalgic'],
            'content': ['happy', 'calm', 'peaceful', 'relaxed', 'cheerful', 'confident'],
            'curious': ['excited', 'happy', 'thoughtful', 'enthusiastic', 'optimistic', 'surprised'],
            'peaceful': ['calm', 'relaxed', 'content', 'happy', 'thoughtful', 'nostalgic'],
            'cheerful': ['happy', 'excited', 'optimistic', 'enthusiastic', 'content', 'confident'],
            'relaxed': ['calm', 'peaceful', 'content', 'happy', 'thoughtful', 'tired'],
            'optimistic': ['happy', 'excited', 'cheerful', 'enthusiastic', 'content', 'confident'],
            'tired': ['calm', 'relaxed', 'peaceful', 'content', 'thoughtful', 'nostalgic'],
            'anxious': ['calm', 'thoughtful', 'peaceful', 'relaxed', 'content', 'confident'],
            'surprised': ['excited', 'happy', 'curious', 'thoughtful', 'cheerful', 'confident'],
            'confident': ['happy', 'excited', 'optimistic', 'cheerful', 'content', 'calm'],
            'nostalgic': ['calm', 'thoughtful', 'peaceful', 'relaxed', 'content', 'sad']
        }
        
        possible_states = state_transitions.get(current_state, ['calm', 'happy', 'content'])
        new_state = random.choice(possible_states)
        
        return new_state
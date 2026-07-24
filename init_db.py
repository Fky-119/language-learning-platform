import sqlite3
import os
from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'language_platform.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    
    conn = get_db()
    cursor = conn.cursor()
    
    # 用户表
    cursor.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            avatar TEXT DEFAULT 'default.png',
            target_languages TEXT DEFAULT 'English',
            daily_goal INTEGER DEFAULT 30,
            streak INTEGER DEFAULT 0,
            total_xp INTEGER DEFAULT 0,
            level INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 课程表
    cursor.execute('''
        CREATE TABLE courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            language TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            level TEXT NOT NULL,
            category TEXT NOT NULL,
            image TEXT,
            order_index INTEGER DEFAULT 0,
            xp_reward INTEGER DEFAULT 10
        )
    ''')
    
    # 课程章节表
    cursor.execute('''
        CREATE TABLE lessons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            content TEXT,
            type TEXT NOT NULL,
            order_index INTEGER DEFAULT 0,
            xp_reward INTEGER DEFAULT 5,
            duration INTEGER DEFAULT 10,
            FOREIGN KEY (course_id) REFERENCES courses (id)
        )
    ''')
    
    # 单词表
    cursor.execute('''
        CREATE TABLE vocabularies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            language TEXT NOT NULL,
            word TEXT NOT NULL,
            meaning TEXT NOT NULL,
            pronunciation TEXT,
            example TEXT,
            example_translation TEXT,
            level TEXT NOT NULL,
            category TEXT
        )
    ''')
    
    # 语法练习题
    cursor.execute('''
        CREATE TABLE grammar_exercises (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            language TEXT NOT NULL,
            question TEXT NOT NULL,
            options TEXT NOT NULL,
            correct_answer TEXT NOT NULL,
            explanation TEXT,
            level TEXT NOT NULL
        )
    ''')
    
    # 听力练习题
    cursor.execute('''
        CREATE TABLE listening_exercises (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            language TEXT NOT NULL,
            audio_text TEXT NOT NULL,
            question TEXT NOT NULL,
            options TEXT NOT NULL,
            correct_answer TEXT NOT NULL,
            level TEXT NOT NULL
        )
    ''')
    
    # 用户学习进度
    cursor.execute('''
        CREATE TABLE user_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            lesson_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            completed INTEGER DEFAULT 0,
            score INTEGER DEFAULT 0,
            time_spent INTEGER DEFAULT 0,
            completed_at TIMESTAMP,
            UNIQUE(user_id, lesson_id)
        )
    ''')
    
    # 成就表
    cursor.execute('''
        CREATE TABLE achievements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            icon TEXT,
            xp_reward INTEGER DEFAULT 0,
            condition_type TEXT NOT NULL,
            condition_value INTEGER DEFAULT 1
        )
    ''')
    
    # 用户成就关联
    cursor.execute('''
        CREATE TABLE user_achievements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            achievement_id INTEGER NOT NULL,
            earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, achievement_id)
        )
    ''')
    
    # 社区帖子
    cursor.execute('''
        CREATE TABLE posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            language TEXT,
            likes INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 评论表
    cursor.execute('''
        CREATE TABLE comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 学习活动记录
    cursor.execute('''
        CREATE TABLE study_activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            activity_type TEXT NOT NULL,
            language TEXT,
            details TEXT,
            xp_earned INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 初始化示例数据
    # 用户
    cursor.execute('''
        INSERT INTO users (username, email, password, target_languages, total_xp, level)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', ('demo_user', 'demo@example.com', generate_password_hash('password'), 'English,Japanese,Korean', 150, 3))
    
    # 英语课程
    courses_data = [
        ('English', '英语入门基础', '为零基础学习者打造的英语入门课程', 'beginner', '综合', 'english_beginner.jpg', 1, 20),
        ('English', '英语日常会话', '掌握日常生活场景中的英语表达', 'intermediate', '口语', 'english_conversation.jpg', 2, 30),
        ('English', '商务英语进阶', '职场英语沟通与商务写作技巧', 'advanced', '商务', 'english_business.jpg', 3, 40),
        ('Japanese', '日语五十音与基础', '从假名开始系统学习日语', 'beginner', '综合', 'japanese_beginner.jpg', 1, 20),
        ('Japanese', '日语N3能力考冲刺', '针对JLPT N3考试的专项训练', 'intermediate', '考试', 'japanese_n3.jpg', 2, 35),
        ('Japanese', '日语敬语与商务', '掌握日本职场敬语表达', 'advanced', '商务', 'japanese_business.jpg', 3, 40),
        ('Korean', '韩语入门与发音', '韩语字母与基础发音规则', 'beginner', '综合', 'korean_beginner.jpg', 1, 20),
        ('Korean', '韩语日常交流', '韩国生活场景对话练习', 'intermediate', '口语', 'korean_conversation.jpg', 2, 30),
        ('Korean', '韩语TOPIK备考', 'TOPIK考试语法与词汇强化', 'advanced', '考试', 'korean_topik.jpg', 3, 40),
    ]
    cursor.executemany('''
        INSERT INTO courses (language, title, description, level, category, image, order_index, xp_reward)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', courses_data)
    
    # 课程章节
    lessons_data = [
        # 英语入门
        (1, '字母与发音', '学习26个英文字母的标准发音', 'pronunciation', 1, 5, 10),
        (1, '基础问候语', 'Hello, Hi, Good morning等日常问候', 'vocabulary', 2, 5, 10),
        (1, '数字与时间', '1-100数字表达与时间说法', 'grammar', 3, 5, 15),
        (1, '自我介绍', '用简单句型介绍自己', 'speaking', 4, 10, 15),
        # 英语会话
        (2, '餐厅点餐', '在餐厅订餐的常用表达', 'speaking', 1, 10, 15),
        (2, '购物场景', '商场购物与讨价还价', 'vocabulary', 2, 10, 15),
        (2, '问路指路', '询问方向与地点', 'grammar', 3, 10, 15),
        (2, '电话沟通', '打电话的礼貌用语', 'listening', 4, 10, 15),
        # 日语入门
        (4, '平假名', 'あ行到ん行平假名学习', 'pronunciation', 1, 5, 10),
        (4, '片假名', 'ア行到ン行片假名学习', 'pronunciation', 2, 5, 10),
        (4, '基础问候', 'おはよう、こんにちは等', 'vocabulary', 3, 5, 10),
        (4, '自我介绍', '初めまして、～です', 'speaking', 4, 10, 15),
        # 韩语入门
        (7, '韩文字母', '14个基本辅音与10个基本元音', 'pronunciation', 1, 5, 10),
        (7, '双元音', '复合元音的发音规则', 'pronunciation', 2, 5, 10),
        (7, '基础问候', '안녕하세요、감사합니다', 'vocabulary', 3, 5, 10),
        (7, '自我介绍', '저는 ~입니다', 'speaking', 4, 10, 15),
    ]
    cursor.executemany('''
        INSERT INTO lessons (course_id, title, content, type, order_index, xp_reward, duration)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', lessons_data)
    
    # 单词数据
    vocab_data = [
        ('English', 'hello', '你好', '/həˈloʊ/', 'Hello, how are you?', '你好，你好吗？', 'beginner', '日常'),
        ('English', 'apple', '苹果', '/ˈæp.l/', 'I eat an apple every day.', '我每天吃一个苹果。', 'beginner', '食物'),
        ('English', 'beautiful', '美丽的', '/ˈbjuː.t̬ə.fəl/', 'You have a beautiful smile.', '你有一个美丽的微笑。', 'intermediate', '形容词'),
        ('English', 'conversation', '对话', '/ˌkɑːn.vɚˈseɪ.ʃən/', 'We had a long conversation.', '我们进行了一次长谈。', 'intermediate', '日常'),
        ('Japanese', 'こんにちは', '你好', 'konnichiwa', 'こんにちは、元気ですか。', '你好，你好吗？', 'beginner', '问候'),
        ('Japanese', 'ありがとう', '谢谢', 'arigatou', 'ありがとうございます。', '非常感谢。', 'beginner', '日常'),
        ('Japanese', '勉強', '学习', 'benkyou', '日本語を勉強しています。', '我正在学习日语。', 'beginner', '动词'),
        ('Korean', '안녕하세요', '你好', 'annyeonghaseyo', '안녕하세요, 만나서 반갑습니다.', '你好，很高兴见到你。', 'beginner', '问候'),
        ('Korean', '감사합니다', '谢谢', 'gamsahamnida', '도와주셔서 감사합니다.', '谢谢您的帮助。', 'beginner', '日常'),
        ('Korean', '사랑', '爱', 'sarang', '사랑은 아름답습니다.', '爱是美丽的。', 'beginner', '名词'),
    ]
    cursor.executemany('''
        INSERT INTO vocabularies (language, word, meaning, pronunciation, example, example_translation, level, category)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', vocab_data)
    
    # 语法练习
    grammar_data = [
        ('English', 'She ___ to school every day.', '["go", "goes", "going", "gone"]', 'goes', '第三人称单数动词要加-s', 'beginner'),
        ('English', 'I ___ a movie last night.', '["watch", "watched", "watching", "watches"]', 'watched', '过去时态动词用过去式', 'beginner'),
        ('English', 'If it rains, I ___ at home.', '["stay", "stayed", "will stay", "staying"]', 'will stay', '条件句主句用将来时', 'intermediate'),
        ('Japanese', '私___学生です。', '["は", "が", "を", "に"]', 'は', '主题用は提示', 'beginner'),
        ('Japanese', 'これ___本です。', '["は", "が", "を", "の"]', 'は', '主题用は提示', 'beginner'),
        ('Korean', '저는 한국어___공부해요.', '["를", "은", "이", "에"]', '를', '宾语用를/을标记', 'beginner'),
        ('Korean', '이것___책입니다.', '["은", "를", "이", "에"]', '은', '主题用은/이标记', 'beginner'),
    ]
    cursor.executemany('''
        INSERT INTO grammar_exercises (language, question, options, correct_answer, explanation, level)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', grammar_data)
    
    # 听力练习
    listening_data = [
        ('English', 'Hello, my name is John. I am from Canada and I teach English.', 'What does John do?', '["He is a doctor", "He is a teacher", "He is a student", "He is a chef"]', 'He is a teacher', 'beginner'),
        ('English', 'The weather today is sunny and warm. Perfect for a picnic in the park.', 'What is the weather like?', '["Rainy", "Cloudy", "Sunny", "Snowy"]', 'Sunny', 'beginner'),
        ('Japanese', 'すみません、駅はどこですか。まっすぐ行って、右に曲がってください。', '駅はどこですか。', '["左です", "右です", "まっすぐです", "後ろです"]', '右です', 'beginner'),
        ('Korean', '안녕하세요. 이 가방은 얼마예요? 삼만 원이에요.', '가방은 얼마예요?', '["이천 원", "삼만 원", "오만 원", "만 원"]', '삼만 원', 'beginner'),
    ]
    cursor.executemany('''
        INSERT INTO listening_exercises (language, audio_text, question, options, correct_answer, level)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', listening_data)
    
    # 成就
    achievements_data = [
        ('初次登录', '完成首次登录', 'login.png', 10, 'login', 1),
        ('单词初学者', '完成10个单词学习', 'vocab_beginner.png', 20, 'vocabulary', 10),
        ('语法达人', '完成5道语法练习', 'grammar_master.png', 30, 'grammar', 5),
        ('听力新手', '完成3个听力练习', 'listening_novice.png', 25, 'listening', 3),
        ('口语练习者', '完成首个口语练习', 'speaking_first.png', 20, 'speaking', 1),
        ('连续学习3天', '连续3天保持学习', 'streak_3.png', 50, 'streak', 3),
        ('课程完成者', '完成首个课程', 'course_complete.png', 100, 'course', 1),
        ('社区活跃者', '发布首个社区帖子', 'community_first.png', 15, 'post', 1),
    ]
    cursor.executemany('''
        INSERT INTO achievements (title, description, icon, xp_reward, condition_type, condition_value)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', achievements_data)
    
    # 社区帖子
    posts_data = [
        (1, '英语学习心得分享', '分享一下我学习英语的经验，每天坚持30分钟，效果很明显！', 'English', 12),
        (1, '日语五十音记忆技巧', '推荐大家用联想记忆法，あ像"安"，い像"以"...', 'Japanese', 8),
        (1, '韩语发音难点讨论', 'ㄹ的发音真的很难，有没有好办法？', 'Korean', 5),
    ]
    cursor.executemany('''
        INSERT INTO posts (user_id, title, content, language, likes)
        VALUES (?, ?, ?, ?, ?)
    ''', posts_data)
    
    conn.commit()
    conn.close()
    print('Database initialized successfully!')

if __name__ == '__main__':
    init_db()

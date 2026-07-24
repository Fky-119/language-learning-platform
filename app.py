from flask import Flask, render_template, request, jsonify, session, redirect, url_for, g
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os
import json
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = 'language_platform_secret_key_2024'

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'language_platform.db')

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

# 登录验证装饰器
from functools import wraps

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ==================== 页面路由 ====================

@app.route('/')
def index():
    user = None
    if 'user_id' in session:
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    return render_template('index.html', user=user)

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/courses')
def courses():
    user = None
    if 'user_id' in session:
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    return render_template('courses.html', user=user)

@app.route('/course/<int:course_id>')
def course_detail(course_id):
    user = None
    if 'user_id' in session:
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    return render_template('course_detail.html', user=user, course_id=course_id)

@app.route('/lesson/<int:lesson_id>')
@login_required
def lesson(lesson_id):
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    lesson = db.execute('SELECT * FROM lessons WHERE id = ?', (lesson_id,)).fetchone()
    return render_template('lesson.html', user=user, lesson=lesson)

@app.route('/vocabulary')
@login_required
def vocabulary():
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    return render_template('vocabulary.html', user=user)

@app.route('/grammar')
@login_required
def grammar():
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    return render_template('grammar.html', user=user)

@app.route('/listening')
@login_required
def listening():
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    return render_template('listening.html', user=user)

@app.route('/speaking')
@login_required
def speaking():
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    return render_template('speaking.html', user=user)

@app.route('/dashboard')
@login_required
def dashboard():
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    return render_template('dashboard.html', user=user)

@app.route('/community')
def community():
    user = None
    if 'user_id' in session:
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    return render_template('community.html', user=user)

@app.route('/profile')
@login_required
def profile():
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    return render_template('profile.html', user=user)

# ==================== API路由 ====================

# 用户注册
@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    target_languages = data.get('target_languages', 'English')
    
    if not username or not email or not password:
        return jsonify({'success': False, 'message': '请填写所有必填字段'})
    
    db = get_db()
    
    # 检查用户名或邮箱是否已存在
    existing = db.execute('SELECT id FROM users WHERE username = ? OR email = ?', (username, email)).fetchone()
    if existing:
        return jsonify({'success': False, 'message': '用户名或邮箱已存在'})
    
    hashed_password = generate_password_hash(password)
    cursor = db.execute('''
        INSERT INTO users (username, email, password, target_languages)
        VALUES (?, ?, ?, ?)
    ''', (username, email, hashed_password, target_languages))
    db.commit()
    
    user_id = cursor.lastrowid
    session['user_id'] = user_id
    
    # 记录初次登录成就
    check_achievement(user_id, 'login')
    
    return jsonify({'success': True, 'message': '注册成功', 'user_id': user_id})

# 用户登录
@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
    
    if user and check_password_hash(user['password'], password):
        session['user_id'] = user['id']
        
        # 检查连续学习天数
        update_streak(user['id'])
        
        # 记录登录成就
        check_achievement(user['id'], 'login')
        
        return jsonify({
            'success': True,
            'user': {
                'id': user['id'],
                'username': user['username'],
                'email': user['email'],
                'target_languages': user['target_languages'],
                'total_xp': user['total_xp'],
                'level': user['level'],
                'streak': user['streak']
            }
        })
    
    return jsonify({'success': False, 'message': '用户名或密码错误'})

# 用户登出
@app.route('/api/logout', methods=['POST'])
def api_logout():
    session.pop('user_id', None)
    return jsonify({'success': True})

# 获取当前用户信息
@app.route('/api/user')
def api_user():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': '未登录'})
    
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    
    if not user:
        return jsonify({'success': False, 'message': '用户不存在'})
    
    return jsonify({
        'success': True,
        'user': {
            'id': user['id'],
            'username': user['username'],
            'email': user['email'],
            'avatar': user['avatar'],
            'target_languages': user['target_languages'],
            'daily_goal': user['daily_goal'],
            'streak': user['streak'],
            'total_xp': user['total_xp'],
            'level': user['level']
        }
    })

# 获取课程列表
@app.route('/api/courses')
def api_courses():
    language = request.args.get('language', '')
    level = request.args.get('level', '')
    
    db = get_db()
    query = 'SELECT * FROM courses WHERE 1=1'
    params = []
    
    if language:
        query += ' AND language = ?'
        params.append(language)
    if level:
        query += ' AND level = ?'
        params.append(level)
    
    query += ' ORDER BY order_index'
    
    courses = db.execute(query, params).fetchall()
    
    # 如果用户登录，获取学习进度
    progress_map = {}
    if 'user_id' in session:
        progress = db.execute('''
            SELECT course_id, COUNT(*) as completed_lessons
            FROM user_progress
            WHERE user_id = ? AND completed = 1
            GROUP BY course_id
        ''', (session['user_id'],)).fetchall()
        for p in progress:
            progress_map[p['course_id']] = p['completed_lessons']
    
    result = []
    for course in courses:
        total_lessons = db.execute('SELECT COUNT(*) as count FROM lessons WHERE course_id = ?', (course['id'],)).fetchone()['count']
        completed = progress_map.get(course['id'], 0)
        result.append({
            'id': course['id'],
            'language': course['language'],
            'title': course['title'],
            'description': course['description'],
            'level': course['level'],
            'category': course['category'],
            'image': course['image'],
            'xp_reward': course['xp_reward'],
            'total_lessons': total_lessons,
            'completed_lessons': completed,
            'progress': round((completed / total_lessons * 100) if total_lessons > 0 else 0)
        })
    
    return jsonify({'success': True, 'courses': result})

# 获取课程详情
@app.route('/api/course/<int:course_id>')
def api_course_detail(course_id):
    db = get_db()
    course = db.execute('SELECT * FROM courses WHERE id = ?', (course_id,)).fetchone()
    
    if not course:
        return jsonify({'success': False, 'message': '课程不存在'})
    
    lessons = db.execute('SELECT * FROM lessons WHERE course_id = ? ORDER BY order_index', (course_id,)).fetchall()
    
    # 获取用户进度
    progress_map = {}
    if 'user_id' in session:
        progress = db.execute('SELECT lesson_id, completed, score FROM user_progress WHERE user_id = ? AND course_id = ?',
                             (session['user_id'], course_id)).fetchall()
        for p in progress:
            progress_map[p['lesson_id']] = {'completed': p['completed'], 'score': p['score']}
    
    lessons_list = []
    for lesson in lessons:
        lp = progress_map.get(lesson['id'], {'completed': 0, 'score': 0})
        lessons_list.append({
            'id': lesson['id'],
            'title': lesson['title'],
            'content': lesson['content'],
            'type': lesson['type'],
            'order_index': lesson['order_index'],
            'xp_reward': lesson['xp_reward'],
            'duration': lesson['duration'],
            'completed': lp['completed'],
            'score': lp['score']
        })
    
    return jsonify({
        'success': True,
        'course': {
            'id': course['id'],
            'language': course['language'],
            'title': course['title'],
            'description': course['description'],
            'level': course['level'],
            'xp_reward': course['xp_reward']
        },
        'lessons': lessons_list
    })

# 获取单词列表
@app.route('/api/vocabulary')
def api_vocabulary():
    language = request.args.get('language', 'English')
    level = request.args.get('level', '')
    category = request.args.get('category', '')
    
    db = get_db()
    query = 'SELECT * FROM vocabularies WHERE language = ?'
    params = [language]
    
    if level:
        query += ' AND level = ?'
        params.append(level)
    if category:
        query += ' AND category = ?'
        params.append(category)
    
    vocabularies = db.execute(query, params).fetchall()
    
    result = []
    for v in vocabularies:
        result.append({
            'id': v['id'],
            'word': v['word'],
            'meaning': v['meaning'],
            'pronunciation': v['pronunciation'],
            'example': v['example'],
            'example_translation': v['example_translation'],
            'level': v['level'],
            'category': v['category']
        })
    
    return jsonify({'success': True, 'vocabularies': result})

# 获取语法练习
@app.route('/api/grammar')
def api_grammar():
    language = request.args.get('language', 'English')
    level = request.args.get('level', '')
    
    db = get_db()
    query = 'SELECT * FROM grammar_exercises WHERE language = ?'
    params = [language]
    
    if level:
        query += ' AND level = ?'
        params.append(level)
    
    exercises = db.execute(query, params).fetchall()
    
    result = []
    for e in exercises:
        result.append({
            'id': e['id'],
            'question': e['question'],
            'options': json.loads(e['options']),
            'correct_answer': e['correct_answer'],
            'explanation': e['explanation'],
            'level': e['level']
        })
    
    return jsonify({'success': True, 'exercises': result})

# 获取听力练习
@app.route('/api/listening')
def api_listening():
    language = request.args.get('language', 'English')
    level = request.args.get('level', '')
    
    db = get_db()
    query = 'SELECT * FROM listening_exercises WHERE language = ?'
    params = [language]
    
    if level:
        query += ' AND level = ?'
        params.append(level)
    
    exercises = db.execute(query, params).fetchall()
    
    result = []
    for e in exercises:
        result.append({
            'id': e['id'],
            'audio_text': e['audio_text'],
            'question': e['question'],
            'options': json.loads(e['options']),
            'correct_answer': e['correct_answer'],
            'level': e['level']
        })
    
    return jsonify({'success': True, 'exercises': result})

# 提交学习进度
@app.route('/api/progress', methods=['POST'])
@login_required
def api_progress():
    data = request.get_json()
    lesson_id = data.get('lesson_id')
    course_id = data.get('course_id')
    score = data.get('score', 0)
    time_spent = data.get('time_spent', 0)
    activity_type = data.get('activity_type', 'lesson')
    
    db = get_db()
    user_id = session['user_id']
    
    # 检查是否已有进度
    existing = db.execute('SELECT id FROM user_progress WHERE user_id = ? AND lesson_id = ?',
                         (user_id, lesson_id)).fetchone()
    
    if existing:
        db.execute('''
            UPDATE user_progress
            SET completed = 1, score = ?, time_spent = time_spent + ?, completed_at = ?
            WHERE user_id = ? AND lesson_id = ?
        ''', (score, time_spent, datetime.now(), user_id, lesson_id))
    else:
        db.execute('''
            INSERT INTO user_progress (user_id, lesson_id, course_id, completed, score, time_spent, completed_at)
            VALUES (?, ?, ?, 1, ?, ?, ?)
        ''', (user_id, lesson_id, course_id, score, time_spent, datetime.now()))
    
    # 获取XP奖励
    lesson = db.execute('SELECT xp_reward FROM lessons WHERE id = ?', (lesson_id,)).fetchone()
    xp_earned = lesson['xp_reward'] if lesson else 5
    
    # 更新用户XP
    db.execute('UPDATE users SET total_xp = total_xp + ? WHERE id = ?', (xp_earned, user_id))
    
    # 检查等级提升
    user = db.execute('SELECT total_xp, level FROM users WHERE id = ?', (user_id,)).fetchone()
    new_level = (user['total_xp'] // 100) + 1
    if new_level > user['level']:
        db.execute('UPDATE users SET level = ? WHERE id = ?', (new_level, user_id))
    
    # 记录学习活动
    db.execute('''
        INSERT INTO study_activities (user_id, activity_type, details, xp_earned)
        VALUES (?, ?, ?, ?)
    ''', (user_id, activity_type, f'Completed lesson {lesson_id}', xp_earned))
    
    db.commit()
    
    # 检查成就
    check_achievement(user_id, activity_type)
    check_achievement(user_id, 'course')
    
    return jsonify({
        'success': True,
        'xp_earned': xp_earned,
        'total_xp': user['total_xp'] + xp_earned,
        'level': new_level
    })

# 获取学习进度
@app.route('/api/progress')
@login_required
def api_get_progress():
    db = get_db()
    user_id = session['user_id']
    
    # 总体统计
    total_lessons = db.execute('SELECT COUNT(*) as count FROM lessons').fetchone()['count']
    completed_lessons = db.execute('''
        SELECT COUNT(*) as count FROM user_progress WHERE user_id = ? AND completed = 1
    ''', (user_id,)).fetchone()['count']
    
    # 按语言统计
    language_stats = db.execute('''
        SELECT c.language, COUNT(*) as completed
        FROM user_progress up
        JOIN lessons l ON up.lesson_id = l.id
        JOIN courses c ON l.course_id = c.id
        WHERE up.user_id = ? AND up.completed = 1
        GROUP BY c.language
    ''', (user_id,)).fetchall()
    
    # 按类型统计
    type_stats = db.execute('''
        SELECT l.type, COUNT(*) as completed
        FROM user_progress up
        JOIN lessons l ON up.lesson_id = l.id
        WHERE up.user_id = ? AND up.completed = 1
        GROUP BY l.type
    ''', (user_id,)).fetchall()
    
    # 最近学习活动
    recent_activities = db.execute('''
        SELECT * FROM study_activities
        WHERE user_id = ?
        ORDER BY created_at DESC
        LIMIT 10
    ''', (user_id,)).fetchall()
    
    # 学习时长统计（最近7天）
    week_ago = datetime.now() - timedelta(days=7)
    daily_stats = db.execute('''
        SELECT DATE(completed_at) as date, SUM(time_spent) as total_time
        FROM user_progress
        WHERE user_id = ? AND completed_at > ?
        GROUP BY DATE(completed_at)
        ORDER BY date
    ''', (user_id, week_ago)).fetchall()
    
    return jsonify({
        'success': True,
        'overview': {
            'total_lessons': total_lessons,
            'completed_lessons': completed_lessons,
            'progress_percentage': round((completed_lessons / total_lessons * 100) if total_lessons > 0 else 0)
        },
        'language_stats': [{'language': s['language'], 'completed': s['completed']} for s in language_stats],
        'type_stats': [{'type': s['type'], 'completed': s['completed']} for s in type_stats],
        'recent_activities': [{
            'id': a['id'],
            'activity_type': a['activity_type'],
            'details': a['details'],
            'xp_earned': a['xp_earned'],
            'created_at': a['created_at']
        } for a in recent_activities],
        'daily_stats': [{'date': s['date'], 'total_time': s['total_time']} for s in daily_stats]
    })

# 个性化学习路径推荐
@app.route('/api/recommendations')
@login_required
def api_recommendations():
    db = get_db()
    user_id = session['user_id']
    user = db.execute('SELECT target_languages, level FROM users WHERE id = ?', (user_id,)).fetchone()
    
    languages = user['target_languages'].split(',') if user['target_languages'] else ['English']
    
    recommendations = []
    
    for lang in languages:
        lang = lang.strip()
        
        # 获取该语言的未完成课程
        unfinished_courses = db.execute('''
            SELECT c.* FROM courses c
            WHERE c.language = ? AND c.id NOT IN (
                SELECT DISTINCT l.course_id FROM lessons l
                JOIN user_progress up ON l.id = up.lesson_id
                WHERE up.user_id = ? AND up.completed = 1
            )
            ORDER BY c.order_index
            LIMIT 2
        ''', (lang, user_id)).fetchall()
        
        for course in unfinished_courses:
            # 获取下一节未完成的课
            next_lesson = db.execute('''
                SELECT * FROM lessons
                WHERE course_id = ? AND id NOT IN (
                    SELECT lesson_id FROM user_progress WHERE user_id = ? AND completed = 1
                )
                ORDER BY order_index
                LIMIT 1
            ''', (course['id'], user_id)).fetchone()
            
            if next_lesson:
                recommendations.append({
                    'course_id': course['id'],
                    'course_title': course['title'],
                    'lesson_id': next_lesson['id'],
                    'lesson_title': next_lesson['title'],
                    'language': lang,
                    'level': course['level'],
                    'type': next_lesson['type'],
                    'xp_reward': next_lesson['xp_reward'],
                    'reason': f'继续学习{course["title"]}'
                })
    
    # 如果没有推荐，推荐入门课程
    if not recommendations:
        for lang in languages:
            lang = lang.strip()
            beginner_course = db.execute('''
                SELECT * FROM courses WHERE language = ? AND level = 'beginner' ORDER BY order_index LIMIT 1
            ''', (lang,)).fetchone()
            
            if beginner_course:
                first_lesson = db.execute('''
                    SELECT * FROM lessons WHERE course_id = ? ORDER BY order_index LIMIT 1
                ''', (beginner_course['id'],)).fetchone()
                
                if first_lesson:
                    recommendations.append({
                        'course_id': beginner_course['id'],
                        'course_title': beginner_course['title'],
                        'lesson_id': first_lesson['id'],
                        'lesson_title': first_lesson['title'],
                        'language': lang,
                        'level': 'beginner',
                        'type': first_lesson['type'],
                        'xp_reward': first_lesson['xp_reward'],
                        'reason': f'开始{lang}入门学习'
                    })
    
    return jsonify({'success': True, 'recommendations': recommendations})

# 社区帖子
@app.route('/api/posts')
def api_posts():
    language = request.args.get('language', '')
    
    db = get_db()
    query = '''
        SELECT p.*, u.username, u.avatar
        FROM posts p
        JOIN users u ON p.user_id = u.id
        WHERE 1=1
    '''
    params = []
    
    if language:
        query += ' AND p.language = ?'
        params.append(language)
    
    query += ' ORDER BY p.created_at DESC'
    
    posts = db.execute(query, params).fetchall()
    
    result = []
    for post in posts:
        comment_count = db.execute('SELECT COUNT(*) as count FROM comments WHERE post_id = ?', (post['id'],)).fetchone()['count']
        result.append({
            'id': post['id'],
            'title': post['title'],
            'content': post['content'],
            'language': post['language'],
            'likes': post['likes'],
            'created_at': post['created_at'],
            'author': {
                'username': post['username'],
                'avatar': post['avatar']
            },
            'comment_count': comment_count
        })
    
    return jsonify({'success': True, 'posts': result})

# 创建帖子
@app.route('/api/posts', methods=['POST'])
@login_required
def api_create_post():
    data = request.get_json()
    title = data.get('title')
    content = data.get('content')
    language = data.get('language', '')
    
    if not title or not content:
        return jsonify({'success': False, 'message': '标题和内容不能为空'})
    
    db = get_db()
    cursor = db.execute('''
        INSERT INTO posts (user_id, title, content, language)
        VALUES (?, ?, ?, ?)
    ''', (session['user_id'], title, content, language))
    db.commit()
    
    # 检查成就
    check_achievement(session['user_id'], 'post')
    
    return jsonify({'success': True, 'post_id': cursor.lastrowid})

# 获取帖子详情和评论
@app.route('/api/post/<int:post_id>')
def api_post_detail(post_id):
    db = get_db()
    post = db.execute('''
        SELECT p.*, u.username, u.avatar
        FROM posts p
        JOIN users u ON p.user_id = u.id
        WHERE p.id = ?
    ''', (post_id,)).fetchone()
    
    if not post:
        return jsonify({'success': False, 'message': '帖子不存在'})
    
    comments = db.execute('''
        SELECT c.*, u.username, u.avatar
        FROM comments c
        JOIN users u ON c.user_id = u.id
        WHERE c.post_id = ?
        ORDER BY c.created_at
    ''', (post_id,)).fetchall()
    
    return jsonify({
        'success': True,
        'post': {
            'id': post['id'],
            'title': post['title'],
            'content': post['content'],
            'language': post['language'],
            'likes': post['likes'],
            'created_at': post['created_at'],
            'author': {
                'username': post['username'],
                'avatar': post['avatar']
            }
        },
        'comments': [{
            'id': c['id'],
            'content': c['content'],
            'created_at': c['created_at'],
            'author': {
                'username': c['username'],
                'avatar': c['avatar']
            }
        } for c in comments]
    })

# 添加评论
@app.route('/api/post/<int:post_id>/comment', methods=['POST'])
@login_required
def api_add_comment(post_id):
    data = request.get_json()
    content = data.get('content')
    
    if not content:
        return jsonify({'success': False, 'message': '评论内容不能为空'})
    
    db = get_db()
    db.execute('INSERT INTO comments (post_id, user_id, content) VALUES (?, ?, ?)',
               (post_id, session['user_id'], content))
    db.commit()
    
    return jsonify({'success': True})

# 点赞帖子
@app.route('/api/post/<int:post_id>/like', methods=['POST'])
@login_required
def api_like_post(post_id):
    db = get_db()
    db.execute('UPDATE posts SET likes = likes + 1 WHERE id = ?', (post_id,))
    db.commit()
    
    return jsonify({'success': True})

# 成就系统
@app.route('/api/achievements')
@login_required
def api_achievements():
    db = get_db()
    user_id = session['user_id']
    
    # 获取所有成就
    all_achievements = db.execute('SELECT * FROM achievements').fetchall()
    
    # 获取用户已获得的成就
    earned = db.execute('SELECT achievement_id FROM user_achievements WHERE user_id = ?', (user_id,)).fetchall()
    earned_ids = {e['achievement_id'] for e in earned}
    
    result = []
    for ach in all_achievements:
        result.append({
            'id': ach['id'],
            'title': ach['title'],
            'description': ach['description'],
            'icon': ach['icon'],
            'xp_reward': ach['xp_reward'],
            'earned': ach['id'] in earned_ids
        })
    
    return jsonify({'success': True, 'achievements': result})

# 检查并授予成就
def check_achievement(user_id, activity_type):
    db = get_db()
    
    # 查找相关成就
    achievements = db.execute('SELECT * FROM achievements WHERE condition_type = ?', (activity_type,)).fetchall()
    
    for ach in achievements:
        # 检查用户是否已获得
        already_earned = db.execute('''
            SELECT id FROM user_achievements WHERE user_id = ? AND achievement_id = ?
        ''', (user_id, ach['id'])).fetchone()
        
        if already_earned:
            continue
        
        # 检查条件是否满足
        condition_met = False
        
        if activity_type == 'login':
            condition_met = True
        elif activity_type == 'vocabulary':
            count = db.execute('''
                SELECT COUNT(*) as count FROM study_activities
                WHERE user_id = ? AND activity_type = 'vocabulary'
            ''', (user_id,)).fetchone()['count']
            condition_met = count >= ach['condition_value']
        elif activity_type == 'grammar':
            count = db.execute('''
                SELECT COUNT(*) as count FROM study_activities
                WHERE user_id = ? AND activity_type = 'grammar'
            ''', (user_id,)).fetchone()['count']
            condition_met = count >= ach['condition_value']
        elif activity_type == 'listening':
            count = db.execute('''
                SELECT COUNT(*) as count FROM study_activities
                WHERE user_id = ? AND activity_type = 'listening'
            ''', (user_id,)).fetchone()['count']
            condition_met = count >= ach['condition_value']
        elif activity_type == 'speaking':
            count = db.execute('''
                SELECT COUNT(*) as count FROM study_activities
                WHERE user_id = ? AND activity_type = 'speaking'
            ''', (user_id,)).fetchone()['count']
            condition_met = count >= ach['condition_value']
        elif activity_type == 'post':
            count = db.execute('SELECT COUNT(*) as count FROM posts WHERE user_id = ?', (user_id,)).fetchone()['count']
            condition_met = count >= ach['condition_value']
        elif activity_type == 'course':
            # 检查是否完成任何课程
            completed_courses = db.execute('''
                SELECT DISTINCT l.course_id FROM lessons l
                JOIN user_progress up ON l.id = up.lesson_id
                WHERE up.user_id = ? AND up.completed = 1
            ''', (user_id,)).fetchall()
            
            for c in completed_courses:
                total = db.execute('SELECT COUNT(*) as count FROM lessons WHERE course_id = ?', (c['course_id'],)).fetchone()['count']
                done = db.execute('''
                    SELECT COUNT(*) as count FROM user_progress up
                    JOIN lessons l ON up.lesson_id = l.id
                    WHERE up.user_id = ? AND l.course_id = ? AND up.completed = 1
                ''', (user_id, c['course_id'])).fetchone()['count']
                
                if total > 0 and total == done:
                    condition_met = True
                    break
        
        if condition_met:
            db.execute('''
                INSERT INTO user_achievements (user_id, achievement_id)
                VALUES (?, ?)
            ''', (user_id, ach['id']))
            
            # 增加XP
            db.execute('UPDATE users SET total_xp = total_xp + ? WHERE id = ?',
                      (ach['xp_reward'], user_id))
            db.commit()

# 更新连续学习天数
def update_streak(user_id):
    db = get_db()
    
    # 获取最后一次学习活动
    last_activity = db.execute('''
        SELECT created_at FROM study_activities
        WHERE user_id = ?
        ORDER BY created_at DESC
        LIMIT 1
    ''', (user_id,)).fetchone()
    
    if last_activity:
        last_date = datetime.strptime(last_activity['created_at'], '%Y-%m-%d %H:%M:%S').date()
        today = datetime.now().date()
        yesterday = today - timedelta(days=1)
        
        if last_date == yesterday:
            db.execute('UPDATE users SET streak = streak + 1 WHERE id = ?', (user_id,))
            db.commit()
            # 检查连续学习成就
            check_achievement(user_id, 'streak')
        elif last_date < yesterday:
            db.execute('UPDATE users SET streak = 0 WHERE id = ?', (user_id,))
            db.commit()

# 仪表盘数据
@app.route('/api/dashboard')
@login_required
def api_dashboard():
    db = get_db()
    user_id = session['user_id']
    user = db.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    
    # 今日XP
    today = datetime.now().strftime('%Y-%m-%d')
    today_xp = db.execute('''
        SELECT COALESCE(SUM(xp_earned), 0) as total
        FROM study_activities
        WHERE user_id = ? AND DATE(created_at) = ?
    ''', (user_id, today)).fetchone()['total']
    
    # 本周XP
    week_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
    weekly_xp = db.execute('''
        SELECT COALESCE(SUM(xp_earned), 0) as total
        FROM study_activities
        WHERE user_id = ? AND DATE(created_at) >= ?
    ''', (user_id, week_ago)).fetchone()['total']
    
    # 学习时长（分钟）
    total_time = db.execute('''
        SELECT COALESCE(SUM(time_spent), 0) as total
        FROM user_progress
        WHERE user_id = ?
    ''', (user_id,)).fetchone()['total']
    
    # 获取推荐
    recommendations = api_recommendations().get_json()['recommendations']
    
    # 获取成就
    achievements = api_achievements().get_json()['achievements']
    earned_count = sum(1 for a in achievements if a['earned'])
    
    return jsonify({
        'success': True,
        'user': {
            'username': user['username'],
            'avatar': user['avatar'],
            'level': user['level'],
            'total_xp': user['total_xp'],
            'streak': user['streak'],
            'daily_goal': user['daily_goal']
        },
        'stats': {
            'today_xp': today_xp,
            'weekly_xp': weekly_xp,
            'total_time': total_time,
            'earned_achievements': earned_count,
            'total_achievements': len(achievements)
        },
        'recommendations': recommendations,
        'achievements': [a for a in achievements if a['earned']][:5]
    })

# 口语评测（模拟）
@app.route('/api/speaking/evaluate', methods=['POST'])
@login_required
def api_speaking_evaluate():
    data = request.get_json()
    text = data.get('text', '')
    target_text = data.get('target_text', '')
    
    # 简单的相似度计算
    if not text or not target_text:
        return jsonify({'success': False, 'message': '缺少文本'})
    
    # 计算简单相似度（基于字符匹配）
    text_lower = text.lower().strip()
    target_lower = target_text.lower().strip()
    
    if text_lower == target_lower:
        score = 100
        feedback = '完美！发音非常准确。'
    elif len(text_lower) > 0 and target_lower.startswith(text_lower[:3]):
        score = 75
        feedback = '不错！接近目标发音，再练习一下。'
    else:
        score = 50
        feedback = '继续练习！注意听准目标发音。'
    
    # 记录活动
    db = get_db()
    xp_earned = 5
    db.execute('''
        INSERT INTO study_activities (user_id, activity_type, details, xp_earned)
        VALUES (?, ?, ?, ?)
    ''', (session['user_id'], 'speaking', f'Speaking practice: {target_text}', xp_earned))
    db.execute('UPDATE users SET total_xp = total_xp + ? WHERE id = ?', (xp_earned, session['user_id']))
    db.commit()
    
    check_achievement(session['user_id'], 'speaking')
    
    return jsonify({
        'success': True,
        'score': score,
        'feedback': feedback,
        'xp_earned': xp_earned
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)

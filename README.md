# 多语种在线教育平台 安装说明

## 系统要求

- Python 3.8 或更高版本
- 支持 Windows / macOS / Linux

## 快速启动（推荐）

### Windows 用户
双击 `start.bat` 即可自动完成安装并启动。

### macOS / Linux 用户
```bash
chmod +x start.sh
./start.sh
```

## 手动安装

```bash
# 1. 创建虚拟环境
python -m venv venv

# 2. 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 初始化数据库
python init_db.py

# 5. 启动服务
python app.py
```

启动后在浏览器中访问 **http://127.0.0.1:5000**

## 演示账号

- **用户名**: demo_user
- **密码**: password

## 功能介绍

- **分级课程体系**：英语、日语、韩语，每门语言含入门/中级/高级三级
- **互动式学习**：单词记忆、语法练习、口语跟读、听力训练
- **学习进度追踪**：XP统计、学习时长、完成度可视化
- **个性化推荐**：基于学习数据智能推荐下一节课
- **社区交流**：发帖、点赞、评论
- **成就系统**：8种成就徽章及奖励机制

## 常见问题

**Q: 启动后无法访问？**
A: 请确认端口5000未被占用，可尝试使用 `http://127.0.0.1:5000` 替代 `http://localhost:5000`。

**Q: 如何重置数据？**
A: 删除 `language_platform.db` 文件后重新运行 `python init_db.py` 即可。

**Q: 支持外部访问吗？**
A: 服务已绑定 0.0.0.0:5000，局域网内其他设备可通过本机IP地址访问。

# 🎙️ FlashNote - 闪记本地版

一个本地运行的音视频转文本及 AI 智能摘要工具。

## ✨ 核心功能

- 🎬 **音视频转文本**: 支持 mp4, mp3, m4a 等格式
- 🤖 **AI 智能摘要**: 自动生成会议纪要和关键要点
- ✅ **任务管理**: 看板式任务跟踪（待办/进行/完成）
- 📊 **数据统计**: 笔记数量和任务完成率可视化
- 💾 **本地存储**: 所有数据保存在本地，隐私安全

## 🛠️ 技术栈

- **后端**: FastAPI + Python
- **前端**: 原生 HTML/CSS/JavaScript
- **语音识别**: Faster-Whisper (本地运行)
- **AI 模型**: OpenRouter + DeepSeek-R1
- **数据库**: SQLite

## 📦 安装

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 下载 Whisper 模型

```bash
python download_model.py
```

### 3. 启动后端

```bash
python main.py
```

后端将运行在 `http://127.0.0.1:8011`

### 4. 打开前端

在浏览器中打开 `FlashNote_v2.html`

## 📖 使用说明

1. **发起闪记**: 点击"发起闪记"按钮，上传音视频文件
2. **查看转写**: 系统自动转写并显示文本
3. **AI 摘要**: 自动生成会议纪要和待办事项
4. **任务管理**: 在看板中拖拽管理任务状态

## 📁 项目结构

```
flash-note/
├── backend/
│   ├── main.py              # FastAPI 后端
│   ├── requirements.txt     # Python 依赖
│   ├── download_model.py    # 模型下载脚本
│   ├── models/              # Whisper 模型（不纳入版本管理）
│   ├── uploads/             # 上传文件（不纳入版本管理）
│   └── notes.db             # SQLite 数据库（不纳入版本管理）
├── FlashNote_v2.html        # 前端界面
├── PRD.md                   # 产品需求文档
└── README.md                # 项目说明
```

## 🔧 配置

在 `backend/main.py` 中可以配置：

- `OPENROUTER_API_KEY`: OpenRouter API 密钥
- `MODEL_NAME`: AI 模型名称
- `DB_PATH`: 数据库路径
- `UPLOAD_DIR`: 上传文件目录

## 📝 开发计划

- [ ] 支持实时录音转写
- [ ] 导出 Markdown 文件
- [ ] 多语言支持
- [ ] 主题切换
- [ ] 桌面应用打包

## 📄 License

MIT

## 👨‍💻 作者

Created with ❤️ by [Your Name]

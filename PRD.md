# 闪记本地版 (FlashNote-Local) PRD

## 1. 产品定义
一个本地运行的音视频转文本及 AI 智能摘要工具。

## 2. 核心功能 (MVP)
### Phase 1: 基础转写
- [ ] 视频/音频文件上传 (mp4, mp3, m4a)。
- [ ] 调用本地 Faster-Whisper 进行全文转写。
- [ ] 前端展示同步文稿，支持点击跳转播放进度。

### Phase 2: AI 智能增强
- [ ] 集成本地 Ollama，一键生成全文摘要。
- [ ] 自动提取关键词与待办事项。
- [ ] 导出为 Markdown 文件。

## 3. 技术架构
- **Frontend**: Next.js
- **Backend**: FastAPI
- **ASR**: Faster-Whisper
- **LLM**: Ollama (DeepSeek-R1)

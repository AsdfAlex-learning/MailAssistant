# MailAssistant - AI邮件助理

本地化运行的AI邮件分析工具，基于 `IDEA-CCNL/Wenzhong-GPT2-110M` 模型实现邮件内容总结、钓鱼邮件风险评估和垃圾邮件识别功能。

> 📦 安装与部署请查看 [INSTALL.md](./INSTALL.md)

## ✨ 功能特性

- **邮件内容解析**: 支持粘贴邮件文本或上传邮件文件（.txt/.eml）
- **AI智能总结**: 生成50字以内的邮件核心内容总结
- **风险检测**: 输出钓鱼邮件概率评分（0-100%）及垃圾邮件判定
- **历史记录**: 查看、筛选、删除历史检测记录
- **现代化界面**: 响应式Web界面，支持桌面端和移动端

## 🛠️ 技术栈

| 模块 | 技术 |
|------|------|
| 后端框架 | FastAPI + Uvicorn |
| AI模型 | Transformers + PyTorch |
| 数据库 | SQLite + SQLAlchemy |
| 前端 | HTML + CSS + JavaScript |

## 📝 待完成功能

- [ ] 模型微调训练
- [ ] 数据集准备和标注
- [ ] 模型量化优化
- [ ] 邮箱IMAP自动同步
- [ ] 更多模型支持（Qwen2-0.5B等）

## 📄 许可证

MIT License

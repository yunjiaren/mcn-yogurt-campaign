# 轻醒酸奶 MCN 商单脚本生成助手

品牌：轻醒（轻食酸奶）  
产品：0 蔗糖高蛋白希腊酸奶（原味、蓝莓、黄桃）  
平台：小红书短视频  
交付时间：2026-05-11

---

## 项目概述

本项目围绕 MCN 商单实际业务流程，完成从 **小红书达人调研 → 内容风格分析 → 脚本生成 → 风险质检 → 飞书文档写入** 的全流程 AI Agent 方案。

## 使用的 AI 工具

- **Claude Code**（Anthropic）：全程用于策略规划、Prompt 设计、内容分析与脚本生成
- **豆包**：用于测试题目分析、策略规划
- **Web Search**：用于小红书博主公开信息调研与内容风格分析
- **Feishu API（飞书开放平台）**：用于将最终脚本自动写入飞书文档

## 仓库结构

```
/
├── README.md                    # 项目说明、运行方式、飞书接入说明
├── report.md                    # 调研与方案报告
├── prompts/
│   ├── workflow-prompt.md       # Agent 工作流核心 Prompt
│   └── prompt-iterations.md     # Prompt 迭代记录
├── references/
│   ├── influencers.md           # 小红书达人完整调研
│   └── content-analysis.md      # 参考内容拆解
├── skills/
│   └── mcn-script-assistant/
│       └── SKILL.md             # 可复用 MCN 脚本助手 Skill
├── feishu/
│   ├── feishu-config.md         # 飞书接入配置说明
│   └── feishu-write.py          # 飞书文档写入脚本
└── output/
    ├── final-script.md           # 最终脚本
    ├── storyboard.md             # 分镜设计
    └── quality-check.md          # 风险质检结果
```

## 快速运行

### 前置条件

1. 安装 Python 3.8+
2. 安装依赖：`pip install requests`
3. 获取飞书 API 凭证（App ID / App Secret）

### 运行工作流

```bash
# 1. 配置飞书凭证
cp feishu/.env.example feishu/.env
# 编辑 .env 填入你的 FEISHU_APP_ID 和 FEISHU_APP_SECRET

# 2. 运行飞书文档写入脚本
python feishu/feishu-write.py
```

## 飞书文档接入方式

本项目通过飞书开放 API 实现自动化文档写入，**非手动复制粘贴**：

1. 使用飞书 **tenant_access_token** 进行身份认证
2. 通过 **创建文档** API 创建新文档
3. 通过 **添加块** API 写入脚本内容（标题、正文等）
4. 支持 **三种分享模式**：

| 模式 | 说明 | 适用场景 |
|------|------|---------|
| 公开链接 | 生成公开链接，任何人可查看 | 对外预览、快速分享 |
| 邮箱分享 | 添加邮箱协作者，文档出现在对方云文档 | 内部协作 |
| 手机号分享 | 通过手机号查找用户并添加协作者 | 无邮箱用户的云文档写入 |

详细配置、API 调用流程及踩坑记录见 [feishu/feishu-config.md](feishu/feishu-config.md)。

**最终飞书文档链接（v2.0 — 基于更新后达人信息重写）**：
- 盐汽水阿姨（叙事性晨间vlog）：https://www.feishu.cn/docx/IIKEd8CVAo7kd6xucl9cd7ran2b
- 柯爱林呀_（日常好物推荐）：https://www.feishu.cn/docx/VIyFd1LhZomwJYxmxlucYNVlnqc

## 注意事项

- 本方案不涉及任何功效承诺（减肥、治疗、降糖等）
- 所有脚本内容均符合小红书社区规范
- 达人内容参考基于公开信息，未照搬原创内容

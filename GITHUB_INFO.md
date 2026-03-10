# GitHub 仓库信息

## 仓库名称
```
invoice-manager-skill
```

## 仓库描述（简短）
```
🧾 Invoice Manager Skill for OpenClaw - 自动化发票下载、识别、分类和整理工具
Automatically download, recognize, classify and organize invoices from email
```

## 关于（About）
```
专为 OpenClaw AI 助手设计的发票管理 Skill，支持从 Mac Mail.app 自动下载、识别、分类和整理发票。支持 163 邮箱、京东、抖音小店等多种来源。

A Skill for OpenClaw AI assistant to automatically download, recognize, classify and organize invoices from Mac Mail.app. Supports 163 Mail, JD.com, Douyin and more.
```

## Topics / 标签
```
openclaw, skill, invoice, automation, macos, applescript, python, pdf, email
```

## 网站 URL（可选）
```
https://github.com/yourusername/invoice-manager-skill#readme
```

---

## 发布说明 (Release Notes)

### v1.0.0 - Initial Release

#### 🎉 新功能

- **自动下载** - 从 Mac Mail.app 自动下载发票附件（支持 163 邮箱、京东、抖音小店、iCloud+、餐饮发票等）
- **智能识别** - 使用 pdfplumber 提取发票金额、开票内容、购买方信息
- **自动分类** - 根据购买方自动分类到报销（华安鑫创）或个人（张龙）文件夹
- **去重处理** - 自动删除重复发票，保留最早版本
- **汇总报告** - 生成发票统计报告

#### 🔧 技术特性

- **macOS 15 Sequoia 兼容** - 使用 `POSIX file` 格式解决 AppleScript 附件保存问题
- **模块化设计** - 每个功能独立成脚本，便于维护和调试
- **一键处理** - `invoice_process.sh` 脚本完成全部流程
- **分步处理** - 支持单独执行下载、整理、去重、报告生成

#### 📁 文件结构

```
~/Desktop/发票文件夹/
├── 原始文件/          # 临时存放下载的发票
├── 报销/              # 公司报销发票
├── 个人/              # 个人发票
└── 发票汇总报告.txt
```

#### 🚀 快速开始

```bash
# 克隆仓库
git clone https://github.com/yourusername/invoice-manager-skill.git ~/.openclaw/workspace/skills/invoice-manager

# 安装依赖
pip3 install pdfplumber

# 一键处理发票
~/.openclaw/workspace/skills/invoice-manager/scripts/invoice_process.sh
```

#### 📋 使用方法

**方式1: 一键处理**
```bash
~/.openclaw/workspace/skills/invoice-manager/scripts/invoice_process.sh
```

**方式2: 分步处理**
```bash
# 1. 下载发票
python3 ~/.openclaw/workspace/skills/invoice-manager/scripts/download_invoices.py

# 2. 整理分类
python3 ~/.openclaw/workspace/skills/invoice-manager/scripts/organize_invoices.py

# 3. 删除重复
python3 ~/.openclaw/workspace/skills/invoice-manager/scripts/remove_duplicates.py

# 4. 生成报告
python3 ~/.openclaw/workspace/skills/invoice-manager/scripts/generate_report.py
```

#### ⚠️ 重要说明

**macOS 15 Sequoia 兼容性**

macOS 15+ 需要使用 `POSIX file` 格式保存附件：

```applescript
-- ✅ 正确
save attach in (POSIX file savePath)

-- ❌ 错误 (会报错"请尝试将文件保存到另一个宗卷")
save attach in file savePath
```

参考: https://forum.latenightsw.com/t/error-when-trying-to-save-a-mail-attachment/4581

#### 📦 依赖

- Python 3.8+
- pdfplumber
- macOS Mail.app

#### 📄 许可证

MIT License

#### 🙏 致谢

- 感谢 OpenClaw 团队提供的 Skill 框架
- 感谢 pdfplumber 项目提供的发票解析支持
- 感谢 Late Night Software 社区提供的 macOS 15 兼容性解决方案

---

## README.md 预览

```markdown
# Invoice Manager Skill for OpenClaw

🧾 自动化发票下载、识别、分类和整理工具

## 功能特性

- 📧 自动下载 - 从 Mac Mail.app 自动下载发票附件
- 🔍 智能识别 - 提取发票金额、开票内容、购买方信息
- 📂 自动分类 - 按报销/个人自动分类整理
- 🧹 去重处理 - 自动删除重复发票，保留最早版本
- 📊 汇总报告 - 生成发票统计报告

## 支持的邮件来源

- 163 邮箱
- 京东 (jd.com)
- 抖音小店 (jinritemai.com)
- iCloud+ (云上贵州)
- 餐饮发票 (票通、诺诺网)

## 安装

```bash
git clone https://github.com/yourusername/invoice-manager-skill.git ~/.openclaw/workspace/skills/invoice-manager
pip3 install pdfplumber
```

## 使用方法

### 一键处理

```bash
~/.openclaw/workspace/skills/invoice-manager/scripts/invoice_process.sh
```

### 分步处理

```bash
python3 ~/.openclaw/workspace/skills/invoice-manager/scripts/download_invoices.py
python3 ~/.openclaw/workspace/skills/invoice-manager/scripts/organize_invoices.py
python3 ~/.openclaw/workspace/skills/invoice-manager/scripts/remove_duplicates.py
python3 ~/.openclaw/workspace/skills/invoice-manager/scripts/generate_report.py
```

## 文件结构

```
~/Desktop/发票文件夹/
├── 原始文件/          # 临时存放下载的发票
├── 报销/              # 公司报销发票
├── 个人/              # 个人发票
└── 发票汇总报告.txt
```

## 许可证

MIT License
```

---

## 社交媒体分享文案

### 中文

🎉 新发布：Invoice Manager Skill for OpenClaw

自动化发票管理工具，支持从 Mac Mail.app 下载、识别、分类和整理发票。

✨ 特性：
- 自动下载 163/京东/抖音发票
- 智能识别金额和内容
- 自动分类报销/个人
- macOS 15 兼容

🔗 GitHub: https://github.com/yourusername/invoice-manager-skill

#OpenClaw #自动化 #发票管理 #macOS

### English

🎉 New Release: Invoice Manager Skill for OpenClaw

Automated invoice management tool for downloading, recognizing, classifying and organizing invoices from Mac Mail.app.

✨ Features:
- Auto-download from 163/JD/Douyin
- Smart amount & content recognition
- Auto-classify company/personal
- macOS 15 compatible

🔗 GitHub: https://github.com/yourusername/invoice-manager-skill

#OpenClaw #Automation #InvoiceManagement #macOS

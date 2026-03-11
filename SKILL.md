---
name: invoice-manager
description: |
  Manage invoice downloads and organization from email (163 Mail, JD.com, Douyin, etc.).
  Use when: user mentions invoices, 发票, downloading invoices from email, organizing invoices,
  processing 163 mail invoices, handling JD invoice emails, or weekly invoice tasks.
  Triggers: "发票", "invoice", "下载发票", "整理发票", "163邮箱发票", "京东发票", "抖音发票".
---

# 发票管理器 (Invoice Manager)

自动化发票下载、识别、分类和整理工具。

## 功能

1. **下载发票** - 从 Mac Mail.app 自动下载发票附件
2. **识别内容** - 提取发票金额、开票内容、购买方信息
3. **智能分类** - 自动分类到报销(目标公司)或个人文件夹
4. **去重处理** - 自动删除重复发票，保留最早版本
5. **汇总报告** - 生成发票统计报告

## 快速使用

### 方式一：IMAP 版本（推荐，支持多邮箱）

不依赖 Mail.app，直接连接邮件服务器，支持 163、QQ、Gmail、Outlook 等任何 IMAP 邮箱。

**首次使用配置：**
```bash
# 配置存储位置（可选，默认 ~/Desktop/发票文件夹）
python3 ~/.openclaw/workspace/skills/invoice-manager/scripts/config_manager.py

# 配置邮箱并下载发票
python3 ~/.openclaw/workspace/skills/invoice-manager/scripts/download_invoices_imap.py
```

**支持的邮箱：**
- 163 邮箱 (imap.163.com)
- QQ 邮箱 (imap.qq.com)
- Gmail (imap.gmail.com)
- Outlook (outlook.office365.com)
- 任何支持 IMAP 的邮箱

### 方式二：Mail.app 版本（macOS 专用）

使用 macOS 自带的邮件应用。

**一键处理：**
```bash
~/.openclaw/workspace/skills/invoice-manager/scripts/invoice_process.sh
```

**分步处理：**

**1. 下载发票:**
```bash
python3 ~/.openclaw/workspace/skills/invoice-manager/scripts/download_invoices.py
```

**2. 整理分类:**
```bash
python3 ~/.openclaw/workspace/skills/invoice-manager/scripts/organize_invoices.py
```

**3. 清理重复:**
```bash
python3 ~/.openclaw/workspace/skills/invoice-manager/scripts/remove_duplicates.py
```

## 文件结构

默认存储位置：`~/Desktop/发票文件夹/`

```
~/Desktop/发票文件夹/
├── 原始文件/          # 临时存放下载的发票
├── 报销/              # 目标公司报销发票
├── 个人/              # 个人发票
└── 发票汇总报告.txt
```

### 自定义存储位置

**方式 1：交互式配置**
```bash
python3 ~/.openclaw/workspace/skills/invoice-manager/scripts/config_manager.py
```

**方式 2：环境变量**
```bash
export INVOICE_TARGET_DIR="~/Documents/发票"
python3 ~/.openclaw/workspace/skills/invoice-manager/scripts/organize_invoices.py
```

**方式 3：配置文件**
编辑 `~/.invoice_manager/config.json`:
```json
{
  "target_dir": "~/Documents/发票",
  "folders": {
    "原始文件": "原始文件",
    "报销": "报销",
    "个人": "个人"
  }
}
```

## 命名格式

- 报销: `金额-内容-目标公司.pdf` (例如: `100-餐饮-目标公司.pdf`)
- 个人: `金额-内容-个人.pdf` (例如: `50-日用品-个人.pdf`)

## 支持的邮件来源

- 163 邮箱 (bassir@163.com)
- 京东 (jd.com) - PDF链接
- 抖音小店 (jinritemai.com)
- iCloud+ (云上贵州)
- 餐饮发票 (票通、诺诺网)

## 重要说明

### macOS 15 Sequoia 兼容性

macOS 15+ 需要使用 `POSIX file` 格式保存附件:

```applescript
-- ✅ 正确
save attach in (POSIX file savePath)

-- ❌ 错误 (会报错"请尝试将文件保存到另一个宗卷")
save attach in file savePath
```

参考: https://forum.latenightsw.com/t/error-when-trying-to-save-a-mail-attachment/4581

## 依赖

- Python 3
- pdfplumber: `pip3 install pdfplumber`
- **IMAP 版本**: 无需 Mail.app，直接连接邮件服务器
- **Mail.app 版本**: 需要配置 Mac 邮件应用

## 工作流程

1. 检查未读发票邮件
2. 下载附件到 `原始文件/`
3. 识别发票信息（金额、内容、购买方）
4. 重命名并分类到 `报销/` 或 `个人/`
5. 删除重复文件
6. 生成汇总报告

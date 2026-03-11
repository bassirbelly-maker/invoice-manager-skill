# Invoice Manager Skill for OpenClaw

自动化发票下载、识别、分类和整理工具，专为 OpenClaw AI 助手设计。

## 功能特性

- 📧 **自动下载** - 从 Mac Mail.app 自动下载发票附件
- 🔍 **智能识别** - 提取发票金额、开票内容、购买方信息
- 📂 **自动分类** - 按报销/个人自动分类整理
- 🧹 **去重处理** - 自动删除重复发票，保留最早版本
- 📊 **汇总报告** - 生成发票统计报告

## 支持的邮件来源

- 163 邮箱
- 京东 (jd.com)
- 抖音小店 (jinritemai.com)
- iCloud+ (云上贵州)
- 餐饮发票 (票通、诺诺网)

## 安装

```bash
# 克隆到 OpenClaw skills 目录
git clone https://github.com/yourusername/invoice-manager-skill.git ~/.openclaw/workspace/skills/invoice-manager

# 安装依赖
pip3 install pdfplumber
```

## 使用方法

### 一键处理

```bash
~/.openclaw/workspace/skills/invoice-manager/scripts/invoice_process.sh
```

### 分步处理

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

## 文件结构

```
~/Desktop/发票文件夹/
├── 原始文件/          # 临时存放下载的发票
├── 报销/              # 公司报销发票
├── 个人/              # 个人发票
└── 发票汇总报告.txt
```

## 命名格式

- 报销: `金额-内容-目标公司.pdf` (例如: `100-餐饮-目标公司.pdf`)
- 个人: `金额-内容-个人.pdf` (例如: `50-日用品-个人.pdf`)

## 配置

编辑脚本中的配置部分以适配你的环境：

```python
# 发票文件夹路径
TARGET_DIR = Path.home() / "Desktop" / "发票文件夹"

# 邮箱账户名称（Mail.app 中配置的账户名）
set theAccount to account "163"

# 购买方关键词
if '目标公司' in buyer_name:
    return "目标公司"
```

## 重要说明

### macOS 15 Sequoia 兼容性

macOS 15+ 需要使用 `POSIX file` 格式保存附件：

```applescript
-- ✅ 正确
save attach in (POSIX file savePath)

-- ❌ 错误 (会报错"请尝试将文件保存到另一个宗卷")
save attach in file savePath
```

参考: [Late Night Software Forum](https://forum.latenightsw.com/t/error-when-trying-to-save-a-mail-attachment/4581)

## 依赖

- Python 3.8+
- pdfplumber
- macOS Mail.app

## 工作流程

1. 检查未读发票邮件
2. 下载附件到 `原始文件/`
3. 识别发票信息（金额、内容、购买方）
4. 重命名并分类到 `报销/` 或 `个人/`
5. 删除重复文件
6. 生成汇总报告

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

## 致谢

- 感谢 OpenClaw 团队提供的 Skill 框架
- 感谢 pdfplumber 项目提供的发票解析支持

# GitHub 发布准备清单

## 发布前检查

### 代码检查
- [x] SKILL.md 完整且格式正确
- [x] 所有脚本可执行 (`chmod +x`)
- [x] 脚本功能测试通过
- [x] 依赖说明完整 (pdfplumber)

### 文档检查
- [x] README.md 包含安装说明
- [x] README.md 包含使用方法
- [x] README.md 包含配置说明
- [x] 许可证文件 (LICENSE)
- [x] .gitignore 文件

### 功能验证
- [x] 下载功能 (AppleScript POSIX file)
- [x] 整理功能 (Python pdfplumber)
- [x] 去重功能 (保留最早版本)
- [x] 报告功能 (汇总统计)

## 发布步骤

1. **创建 GitHub 仓库**
   ```bash
   git init
   git add .
   git commit -m "Initial commit: Invoice Manager Skill for OpenClaw"
   git branch -M main
   git remote add origin https://github.com/yourusername/invoice-manager-skill.git
   git push -u origin main
   ```

2. **创建 Release**
   - 版本号: v1.0.0
   - 标题: Invoice Manager Skill v1.0.0
   - 描述: 初始版本，支持 163 邮箱、京东、抖音等发票自动下载整理

3. **提交到 OpenClaw Skill Hub** (可选)
   - 按照 OpenClaw 社区指南提交

## 发布后维护

- 收集用户反馈
- 修复 bug
- 添加新功能 (如支持更多邮箱类型)
- 更新文档

## 已知问题

1. **macOS 15 Sequoia** - 必须使用 `POSIX file` 格式
2. **京东发票** - 需要手动点击 PDF 链接下载（非附件形式）
3. **OFD 格式** - 部分内容识别可能不准确

## 未来计划

- [ ] 支持更多邮箱类型 (QQ邮箱、Gmail等)
- [ ] 支持自动识别京东 PDF 链接
- [ ] 添加发票真伪验证
- [ ] 添加发票统计图表
- [ ] 支持导出 Excel 报表

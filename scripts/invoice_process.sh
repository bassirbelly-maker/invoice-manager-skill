#!/bin/bash
#
# 发票下载整理一键脚本
# 使用方法: ./invoice_process.sh
#

set -e

echo "=========================================="
echo "🚀 发票下载整理工作流程"
echo "=========================================="
echo ""

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 步骤 1: 下载发票
echo -e "${YELLOW}步骤 1/4: 下载发票...${NC}"

osascript << 'EOF'
tell application "Mail"
    set theAccount to account "163"
    set inboxFolder to mailbox "INBOX" of theAccount
    set allMessages to every message of inboxFolder
    
    set downloadCount to 0
    set targetDir to "/Users/macbookpro/Desktop/发票文件夹/原始文件/"
    
    repeat with theMessage in allMessages
        try
            set msgSubject to subject of theMessage
            set msgSender to sender of theMessage
            set isRead to read status of theMessage
            
            if not isRead and msgSubject contains "发票" then
                set msgDate to date received of theMessage
                set dateStr to (year of msgDate as string) & "-" & (month of msgDate as integer as string) & "-" & (day of msgDate as string)
                
                if msgSender contains "jinritemai" or msgSubject contains "抖音小店" then
                    set prefix to "抖音_"
                else if msgSender contains "iCloud" then
                    set prefix to "iCloud_"
                else if msgSender contains "vpiaotong" or msgSender contains "nuonuo" then
                    set prefix to "餐饮_"
                else if msgSender contains "jd.com" then
                    set prefix to "京东_"
                else
                    set prefix to "其他_"
                end if
                
                try
                    set attachList to mail attachments of theMessage
                    set attachCount to number of attachList
                    
                    if attachCount > 0 then
                        repeat with i from 1 to attachCount
                            try
                                set attach to item i of attachList
                                set attachName to name of attach
                                
                                if attachName ends with ".pdf" or attachName ends with ".ofd" then
                                    set fileName to prefix & dateStr & "_" & attachName
                                    set savePath to targetDir & fileName
                                    save attach in (POSIX file savePath)
                                    set downloadCount to downloadCount + 1
                                end if
                            on error
                            end try
                        end repeat
                    end if
                end try
                
                set read status of theMessage to true
            end if
        on error
        end try
    end repeat
    
    return "下载完成: " & downloadCount & " 个文件"
end tell
EOF

echo ""
echo -e "${YELLOW}步骤 2/4: 整理分类...${NC}"

python3 << 'PYEOF'
import os
import re
import shutil
from pathlib import Path

TARGET_DIR = Path.home() / "Desktop" / "发票文件夹"
原始_dir = TARGET_DIR / "原始文件"
报销_dir = TARGET_DIR / "报销"
个人_dir = TARGET_DIR / "个人"

for d in [报销_dir, 个人_dir]:
    d.mkdir(exist_ok=True)

def extract_invoice_info(pdf_path):
    try:
        import pdfplumber
        with pdfplumber.open(pdf_path) as pdf:
            text = ""
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text
    except:
        return ""

def parse_invoice_info(text):
    info = {"金额": "", "开票内容": "", "购买方": ""}
    if not text:
        return info
    
    amount_match = re.search(r'价税合计.*?([¥￥]\s*[\d,]+\.\d{2})', text, re.DOTALL)
    if not amount_match:
        amount_match = re.search(r'[¥￥]\s*([\d,]+\.\d{2})', text)
    if amount_match:
        amount_str = amount_match.group(1) if '¥' in amount_match.group(1) else amount_match.group(0)
        info["金额"] = amount_str.replace('¥', '').replace('￥', '').replace(',', '').strip()
    
    content_match = re.search(r'\*([^*]+)\*([^\n]+)', text)
    if content_match:
        category = content_match.group(1)
        if '餐饮' in category:
            info["开票内容"] = "餐饮"
        elif '日用' in category:
            info["开票内容"] = "日用品"
        elif '服装' in category:
            info["开票内容"] = "服装"
        elif '食品' in category:
            info["开票内容"] = "食品"
        elif '电子' in category:
            info["开票内容"] = "电子产品"
        else:
            info["开票内容"] = category[:10]
    
    patterns = [
        r'(?:购买方|买方|购方).*?名[称][：:]\s*([^\n]+)',
        r'买\s*方\s*名[称][：:]\s*([^\n]+)',
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.DOTALL)
        if match:
            buyer = match.group(1).strip().replace(' ', '').replace('\n', '')
            buyer = re.sub(r'统一社会信用代码.*', '', buyer)
            info["购买方"] = buyer[:30]
            break
    
    return info

def simplify_buyer(buyer_name):
    if not buyer_name:
        return "张龙"
    if '华安' in buyer_name:
        return "华安"
    return "张龙"

pdf_files = [f for f in 原始_dir.glob("*.pdf") if not f.name.startswith("_")]

for pdf_path in pdf_files:
    try:
        text = extract_invoice_info(pdf_path)
        info = parse_invoice_info(text)
        
        if not info["购买方"] and '华安鑫创' in pdf_path.name:
            info["购买方"] = "华安鑫创控股（北京）股份有限公司"
        
        simple_buyer = simplify_buyer(info["购买方"])
        
        try:
            amount_int = int(float(info["金额"])) if info["金额"] else 0
        except:
            amount_int = 0
        
        new_filename = f"{amount_int}-{info['开票内容']}-{simple_buyer}.pdf"
        new_filename = re.sub(r'[<>:"/\\|?*]', '_', new_filename)
        
        dst_dir = 报销_dir if simple_buyer == "华安" else 个人_dir
        dst_path = dst_dir / new_filename
        
        if dst_path.exists():
            pdf_path.unlink()
            continue
        
        counter = 1
        original_dst = dst_path
        while dst_path.exists():
            dst_path = dst_dir / f"{original_dst.stem}_{counter}{original_dst.suffix}"
            counter += 1
        
        shutil.move(pdf_path, dst_path)
        
    except Exception as e:
        print(f"错误: {pdf_path.name} - {e}")

print("整理完成!")
PYEOF

echo ""
echo -e "${YELLOW}步骤 3/4: 清理重复...${NC}"

python3 << 'PYEOF'
from pathlib import Path
from collections import defaultdict

个人_dir = Path.home() / "Desktop" / "发票文件夹" / "个人"

pdf_files = list(个人_dir.glob("*.pdf"))
file_groups = defaultdict(list)

for f in pdf_files:
    try:
        parts = f.stem.split('-')
        if len(parts) >= 2:
            base_name = f"{parts[0]}-{parts[1]}"
            file_groups[base_name].append(f)
    except:
        pass

deleted = 0

for base_name, files in file_groups.items():
    if len(files) > 1:
        files.sort(key=lambda x: x.stat().st_mtime)
        for dup in files[1:]:
            dup.unlink()
            deleted += 1

print(f"删除重复: {deleted} 个")
PYEOF

echo ""
echo -e "${YELLOW}步骤 4/4: 生成汇总...${NC}"

python3 << 'PYEOF'
from pathlib import Path

TARGET_DIR = Path.home() / "Desktop" / "发票文件夹"

def get_summary(directory):
    files = list(directory.glob("*.pdf")) + list(directory.glob("*.ofd"))
    files = [f for f in files if not f.name.startswith('_')]
    total = 0
    for f in files:
        try:
            amount = int(f.stem.split('-')[0])
            total += amount
        except:
            pass
    return len(files), total

报销_count, 报销_amount = get_summary(TARGET_DIR / "报销")
个人_count, 个人_amount = get_summary(TARGET_DIR / "个人")

print("=" * 60)
print("📊 发票汇总报告")
print("=" * 60)
print(f"📁 报销（华安）: {报销_count} 张, ¥{报销_amount:,}")
print(f"📁 个人（张龙）: {个人_count} 张, ¥{个人_amount:,}")
print("-" * 60)
print(f"📈 总计: {报销_count + 个人_count} 张, ¥{报销_amount + 个人_amount:,}")
print("=" * 60)
PYEOF

echo ""
echo -e "${GREEN}==========================================${NC}"
echo -e "${GREEN}✅ 发票处理完成!${NC}"
echo -e "${GREEN}==========================================${NC}"

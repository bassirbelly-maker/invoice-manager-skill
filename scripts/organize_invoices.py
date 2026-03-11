#!/usr/bin/env python3
"""
整理发票
识别发票内容并重命名分类
支持自定义存储位置
"""

import os
import re
import shutil
import sys
from pathlib import Path

# 添加脚本目录到路径，以便导入 config_manager
sys.path.insert(0, str(Path(__file__).parent))

try:
    from config_manager import load_config, get_target_dir, get_folders, setup_config_interactive, ensure_directories
except ImportError:
    # 如果 config_manager 不存在，使用默认配置
    def load_config():
        return {"target_dir": "~/Desktop/发票文件夹"}
    def get_target_dir(config=None):
        return Path.home() / "Desktop" / "发票文件夹"
    def get_folders(config=None):
        return {"原始文件": "原始文件", "报销": "报销", "个人": "个人"}
    def ensure_directories(config=None):
        target = get_target_dir(config)
        folders = get_folders(config)
        target.mkdir(parents=True, exist_ok=True)
        for name in folders.values():
            (target / name).mkdir(exist_ok=True)
        return target
    def setup_config_interactive():
        return load_config()

def extract_invoice_info(pdf_path):
    """提取发票PDF内容"""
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
    """解析发票信息"""
    info = {"金额": "", "开票内容": "", "购买方": ""}
    
    if not text:
        return info
    
    # 提取金额
    amount_match = re.search(r'价税合计.*?([¥￥]\s*[\d,]+\.\d{2})', text, re.DOTALL)
    if not amount_match:
        amount_match = re.search(r'[¥￥]\s*([\d,]+\.\d{2})', text)
    if amount_match:
        amount_str = amount_match.group(1) if '¥' in amount_match.group(1) else amount_match.group(0)
        info["金额"] = amount_str.replace('¥', '').replace('￥', '').replace(',', '').strip()
    
    # 提取开票内容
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
    
    # 提取购买方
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
    """简化购买方名称"""
    if not buyer_name:
        return "个人"
    if '目标公司' in buyer_name:
        return "目标公司"
    return "个人"

def organize_invoices():
    """整理发票主函数"""
    # 加载配置
    config = load_config()
    
    # 确保目录存在
    TARGET_DIR = ensure_directories(config)
    folders = get_folders(config)
    
    原始_dir = TARGET_DIR / folders["原始文件"]
    报销_dir = TARGET_DIR / folders["报销"]
    个人_dir = TARGET_DIR / folders["个人"]
    
    print(f"📁 目标目录: {TARGET_DIR}")
    print(f"📂 原始文件: {原始_dir}")
    print(f"📂 报销: {报销_dir}")
    print(f"📂 个人: {个人_dir}\n")
    
    if not 原始_dir.exists():
        print(f"❌ 原始文件目录不存在: {原始_dir}")
        return
    
    pdf_files = [f for f in 原始_dir.glob("*.pdf") if not f.name.startswith("_")]
    
    print(f"找到 {len(pdf_files)} 个待整理文件\n")
    
    for pdf_path in pdf_files:
        try:
            text = extract_invoice_info(pdf_path)
            info = parse_invoice_info(text)
            
            if not info["购买方"] and '目标公司' in pdf_path.name:
                info["购买方"] = "目标公司"
            
            simple_buyer = simplify_buyer(info["购买方"])
            
            try:
                amount_int = int(float(info["金额"])) if info["金额"] else 0
            except:
                amount_int = 0
            
            new_filename = f"{amount_int}-{info['开票内容']}-{simple_buyer}.pdf"
            new_filename = re.sub(r'[<>:"/\\|?*]', '_', new_filename)
            
            dst_dir = 报销_dir if simple_buyer == "目标公司" else 个人_dir
            dst_path = dst_dir / new_filename
            
            if dst_path.exists():
                print(f"🗑️  重复删除: {pdf_path.name}")
                pdf_path.unlink()
                continue
            
            counter = 1
            original_dst = dst_path
            while dst_path.exists():
                dst_path = dst_dir / f"{original_dst.stem}_{counter}{original_dst.suffix}"
                counter += 1
            
            shutil.move(pdf_path, dst_path)
            print(f"✅ {pdf_path.name[:40]:40} → {dst_path.name}")
            
        except Exception as e:
            print(f"❌ 失败: {pdf_path.name} - {e}")
    
    print("\n整理完成!")

if __name__ == "__main__":
    organize_invoices()

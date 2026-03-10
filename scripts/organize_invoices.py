#!/usr/bin/env python3
"""
整理发票
识别发票内容并重命名分类
"""

import os
import re
import shutil
from pathlib import Path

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
        return "张龙"
    if '华安' in buyer_name:
        return "华安"
    return "张龙"

def organize_invoices():
    TARGET_DIR = Path.home() / "Desktop" / "发票文件夹"
    原始_dir = TARGET_DIR / "原始文件"
    报销_dir = TARGET_DIR / "报销"
    个人_dir = TARGET_DIR / "个人"
    
    for d in [报销_dir, 个人_dir]:
        d.mkdir(exist_ok=True)
    
    pdf_files = [f for f in 原始_dir.glob("*.pdf") if not f.name.startswith("_")]
    
    print(f"找到 {len(pdf_files)} 个待整理文件\n")
    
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

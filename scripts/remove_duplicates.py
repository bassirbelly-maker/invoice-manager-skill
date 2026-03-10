#!/usr/bin/env python3
"""
删除重复发票
保留最早版本，删除重复文件
"""

from pathlib import Path
from collections import defaultdict

def remove_duplicates():
    个人_dir = Path.home() / "Desktop" / "发票文件夹" / "个人"
    
    pdf_files = list(个人_dir.glob("*.pdf"))
    file_groups = defaultdict(list)
    
    # 按金额-内容分组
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
                print(f"🗑️  删除重复: {dup.name}")
                dup.unlink()
                deleted += 1
    
    print(f"\n删除重复: {deleted} 个")

if __name__ == "__main__":
    remove_duplicates()

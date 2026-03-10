#!/usr/bin/env python3
"""
生成发票汇总报告
"""

from pathlib import Path

def generate_report():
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

if __name__ == "__main__":
    generate_report()

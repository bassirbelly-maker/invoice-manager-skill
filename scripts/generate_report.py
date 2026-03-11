#!/usr/bin/env python3
"""
生成发票汇总报告
支持自定义存储位置
"""

import sys
from pathlib import Path

# 添加脚本目录到路径
sys.path.insert(0, str(Path(__file__).parent))

try:
    from config_manager import load_config, get_target_dir, get_folders, ensure_directories
except ImportError:
    def load_config():
        return {"target_dir": "~/Desktop/发票文件夹"}
    def get_target_dir(config=None):
        return Path.home() / "Desktop" / "发票文件夹"
    def get_folders(config=None):
        return {"原始文件": "原始文件", "报销": "报销", "个人": "个人"}
    def ensure_directories(config=None):
        return get_target_dir(config)

def generate_report():
    """生成发票汇总报告"""
    # 加载配置
    config = load_config()
    TARGET_DIR = get_target_dir(config)
    folders = get_folders(config)
    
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
    
    报销_dir = TARGET_DIR / folders["报销"]
    个人_dir = TARGET_DIR / folders["个人"]
    
    报销_count, 报销_amount = get_summary(报销_dir)
    个人_count, 个人_amount = get_summary(个人_dir)
    
    print("=" * 60)
    print("📊 发票汇总报告")
    print(f"📁 位置: {TARGET_DIR}")
    print("=" * 60)
    print(f"📁 报销（目标公司）: {报销_count} 张, ¥{报销_amount:,}")
    print(f"📁 个人: {个人_count} 张, ¥{个人_amount:,}")
    print("-" * 60)
    print(f"📈 总计: {报销_count + 个人_count} 张, ¥{报销_amount + 个人_amount:,}")
    print("=" * 60)

if __name__ == "__main__":
    generate_report()

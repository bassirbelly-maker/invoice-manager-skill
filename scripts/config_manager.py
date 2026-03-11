#!/usr/bin/env python3
"""
配置管理模块
统一管理发票管理器的配置
"""

import os
import json
from pathlib import Path
from typing import Optional

# 配置目录和文件
CONFIG_DIR = Path.home() / ".invoice_manager"
CONFIG_FILE = CONFIG_DIR / "config.json"

# 默认配置
DEFAULT_CONFIG = {
    "target_dir": "~/Desktop/发票文件夹",
    "folders": {
        "原始文件": "原始文件",
        "报销": "报销",
        "个人": "个人"
    }
}


def get_config_path() -> Path:
    """获取配置文件路径"""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    return CONFIG_FILE


def load_config() -> dict:
    """加载配置，按优先级合并"""
    config = DEFAULT_CONFIG.copy()
    
    # 1. 从配置文件加载
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                file_config = json.load(f)
                config.update(file_config)
        except Exception as e:
            print(f"⚠️ 读取配置文件失败: {e}")
    
    # 2. 从环境变量加载（优先级最高）
    env_dir = os.getenv("INVOICE_TARGET_DIR")
    if env_dir:
        config["target_dir"] = env_dir
    
    return config


def save_config(config: dict):
    """保存配置到文件"""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    try:
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"❌ 保存配置失败: {e}")
        return False


def expand_path(path_str: str) -> Path:
    """展开路径（支持 ~ 和环境变量）"""
    if not path_str:
        path_str = DEFAULT_CONFIG["target_dir"]
    
    # 展开 ~ 为用户主目录
    expanded = os.path.expanduser(path_str)
    # 展开环境变量
    expanded = os.path.expandvars(expanded)
    
    return Path(expanded)


def get_target_dir(config: Optional[dict] = None) -> Path:
    """获取目标目录路径"""
    if config is None:
        config = load_config()
    
    target_dir = expand_path(config.get("target_dir", DEFAULT_CONFIG["target_dir"]))
    return target_dir


def get_folders(config: Optional[dict] = None) -> dict:
    """获取各子文件夹名称"""
    if config is None:
        config = load_config()
    
    return config.get("folders", DEFAULT_CONFIG["folders"])


def setup_config_interactive() -> dict:
    """交互式配置"""
    print("\n" + "="*50)
    print("⚙️  发票管理器配置")
    print("="*50)
    
    config = load_config()
    
    # 显示当前配置
    current_dir = get_target_dir(config)
    print(f"\n当前存储位置: {current_dir}")
    
    # 询问是否更改
    change = input("\n是否更改存储位置? (y/n): ").strip().lower()
    
    if change == 'y':
        print("\n请输入新的存储位置:")
        print("  支持格式:")
        print("  • 绝对路径: /Users/xxx/Documents/发票")
        print("  • 相对路径: Documents/发票")
        print("  • 使用 ~ : ~/Documents/发票")
        print()
        
        while True:
            new_path = input("存储位置: ").strip()
            if not new_path:
                print("❌ 路径不能为空")
                continue
            
            expanded = expand_path(new_path)
            
            # 测试创建目录
            try:
                expanded.mkdir(parents=True, exist_ok=True)
                config["target_dir"] = new_path
                print(f"✅ 已设置: {expanded}")
                break
            except Exception as e:
                print(f"❌ 无法创建目录: {e}")
                retry = input("是否重试? (y/n): ").strip().lower()
                if retry != 'y':
                    break
    
    # 保存配置
    if save_config(config):
        print(f"\n💾 配置已保存到: {CONFIG_FILE}")
    
    return config


def ensure_directories(config: Optional[dict] = None) -> Path:
    """确保所有必要的目录存在"""
    if config is None:
        config = load_config()
    
    target_dir = get_target_dir(config)
    folders = get_folders(config)
    
    # 创建主目录
    target_dir.mkdir(parents=True, exist_ok=True)
    
    # 创建子目录
    for folder_name in folders.values():
        (target_dir / folder_name).mkdir(exist_ok=True)
    
    return target_dir


if __name__ == "__main__":
    # 测试配置管理
    config = setup_config_interactive()
    print(f"\n目标目录: {get_target_dir(config)}")
    print(f"子文件夹: {get_folders(config)}")

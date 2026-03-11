#!/usr/bin/env python3
"""
IMAP 发票下载器
支持任何支持 IMAP 协议的邮箱（163、QQ、Gmail、Outlook 等）
不依赖任何邮件客户端，直接连接邮件服务器
"""

import os
import re
import sys
import imaplib
import email
from pathlib import Path
from email.header import decode_header
from datetime import datetime
from typing import List, Tuple, Optional

# 添加脚本目录到路径
sys.path.insert(0, str(Path(__file__).parent))

try:
    from config_manager import load_config, get_target_dir, get_folders, ensure_directories, setup_config_interactive
except ImportError:
    def load_config():
        return {"target_dir": "~/Desktop/发票文件夹"}
    def get_target_dir(config=None):
        return Path.home() / "Desktop" / "发票文件夹"
    def get_folders(config=None):
        return {"原始文件": "原始文件", "报销": "报销", "个人": "个人"}
    def ensure_directories(config=None):
        target = get_target_dir(config)
        target.mkdir(parents=True, exist_ok=True)
        return target
    def setup_config_interactive():
        return load_config()

# ============== 配置区域 ==============
# 用户可以在使用前先配置这些变量，或者通过环境变量传入

# 邮箱配置示例（使用时取消注释并填写）
EMAIL_CONFIGS = [
    # {
    #     "name": "163邮箱",
    #     "imap_server": "imap.163.com",
    #     "imap_port": 993,
    #     "username": "your_email@163.com",
    #     "password": "your_auth_code",  # 163 邮箱需要使用授权码，不是登录密码
    # },
    # {
    #     "name": "QQ邮箱",
    #     "imap_server": "imap.qq.com", 
    #     "imap_port": 993,
    #     "username": "your_qq@qq.com",
    #     "password": "your_auth_code",
    # },
    # {
    #     "name": "Gmail",
    #     "imap_server": "imap.gmail.com",
    #     "imap_port": 993,
    #     "username": "your_email@gmail.com",
    #     "password": "your_app_password",  # Gmail 需要使用应用专用密码
    # },
    # {
    #     "name": "Outlook",
    #     "imap_server": "outlook.office365.com",
    #     "imap_port": 993,
    #     "username": "your_email@outlook.com",
    #     "password": "your_password",
    # },
]

# 保存路径（从配置读取）
def get_target_dir_from_config():
    """从配置获取目标目录"""
    config = load_config()
    target = get_target_dir(config)
    folders = get_folders(config)
    return target / folders["原始文件"]

TARGET_DIR = get_target_dir_from_config()

# 发票关键词（邮件主题中包含这些词会被处理）
INVOICE_KEYWORDS = ["发票", "电子发票", "增值税", "invoice", "receipt"]

# 邮件来源识别前缀
SENDER_PATTERNS = {
    "jinritemai": "抖音_",
    "抖音小店": "抖音_",
    "iCloud": "iCloud_",
    "vpiaotong": "餐饮_",
    "nuonuo": "餐饮_",
    "jd.com": "京东_",
    "京东": "京东_",
}

# ============== IMAP 核心功能 ==============

class IMAPInvoiceDownloader:
    """IMAP 发票下载器"""
    
    def __init__(self, config: dict):
        self.name = config.get("name", "未命名邮箱")
        self.imap_server = config["imap_server"]
        self.imap_port = config.get("imap_port", 993)
        self.username = config["username"]
        self.password = config["password"]
        self.mail = None
        
    def connect(self) -> bool:
        """连接 IMAP 服务器"""
        try:
            print(f"📧 连接 {self.name} ({self.username})...")
            self.mail = imaplib.IMAP4_SSL(self.imap_server, self.imap_port)
            self.mail.login(self.username, self.password)
            print(f"✅ {self.name} 登录成功")
            return True
        except Exception as e:
            print(f"❌ {self.name} 连接失败: {e}")
            return False
    
    def disconnect(self):
        """断开连接"""
        if self.mail:
            try:
                self.mail.close()
                self.mail.logout()
            except:
                pass
    
    def decode_str(self, s: str) -> str:
        """解码邮件头中的编码字符串"""
        if not s:
            return ""
        try:
            decoded_parts = decode_header(s)
            result = []
            for part, charset in decoded_parts:
                if isinstance(part, bytes):
                    result.append(part.decode(charset or 'utf-8', errors='ignore'))
                else:
                    result.append(part)
            return ''.join(result)
        except:
            return s
    
    def get_sender_prefix(self, sender: str, subject: str) -> str:
        """根据发件人和主题识别前缀"""
        text = f"{sender} {subject}".lower()
        for pattern, prefix in SENDER_PATTERNS.items():
            if pattern.lower() in text:
                return prefix
        return "其他_"
    
    def is_invoice_email(self, subject: str) -> bool:
        """判断是否为发票邮件"""
        subject_lower = subject.lower()
        return any(keyword.lower() in subject_lower for keyword in INVOICE_KEYWORDS)
    
    def download_attachments(self, msg, date_str: str, prefix: str) -> int:
        """下载邮件附件，返回下载数量"""
        count = 0
        
        def process_part(part):
            nonlocal count
            content_disposition = part.get("Content-Disposition", "")
            
            # 检查是否是附件
            if "attachment" in content_disposition or part.get_filename():
                filename = part.get_filename()
                if not filename:
                    return
                
                # 解码文件名
                filename = self.decode_str(filename)
                
                # 只处理 PDF 和 OFD 文件
                if filename.lower().endswith(('.pdf', '.ofd')):
                    # 构建新文件名
                    new_filename = f"{prefix}{date_str}_{filename}"
                    save_path = TARGET_DIR / new_filename
                    
                    # 避免覆盖已有文件
                    counter = 1
                    original_path = save_path
                    while save_path.exists():
                        stem = original_path.stem
                        suffix = original_path.suffix
                        save_path = TARGET_DIR / f"{stem}_{counter}{suffix}"
                        counter += 1
                    
                    # 保存附件
                    payload = part.get_payload(decode=True)
                    if payload:
                        with open(save_path, 'wb') as f:
                            f.write(payload)
                        print(f"  📎 {new_filename}")
                        count += 1
        
        # 处理多部分邮件
        if msg.is_multipart():
            for part in msg.walk():
                process_part(part)
        else:
            process_part(msg)
        
        return count
    
    def fetch_invoices(self, mark_as_read: bool = True) -> int:
        """获取发票邮件并下载附件，返回下载总数"""
        total_downloaded = 0
        
        try:
            # 选择收件箱
            status, messages = self.mail.select("INBOX")
            if status != 'OK':
                print(f"❌ 无法打开收件箱")
                return 0
            
            # 搜索未读邮件（或所有邮件）
            # 使用 UNSEEN 只搜索未读邮件
            status, data = self.mail.search(None, 'UNSEEN')
            if status != 'OK':
                print(f"⚠️ 搜索邮件失败")
                return 0
            
            email_ids = data[0].split()
            if not email_ids:
                print(f"📭 {self.name} 没有未读邮件")
                return 0
            
            print(f"📬 {self.name} 找到 {len(email_ids)} 封未读邮件")
            
            for email_id in email_ids:
                try:
                    # 获取邮件内容
                    status, msg_data = self.mail.fetch(email_id, '(RFC822)')
                    if status != 'OK':
                        continue
                    
                    raw_email = msg_data[0][1]
                    msg = email.message_from_bytes(raw_email)
                    
                    # 解析邮件信息
                    subject = self.decode_str(msg.get("Subject", ""))
                    sender = self.decode_str(msg.get("From", ""))
                    date_str = ""
                    
                    # 解析日期
                    date_header = msg.get("Date", "")
                    try:
                        # 尝试解析日期
                        parsed_date = email.utils.parsedate_to_datetime(date_header)
                        date_str = parsed_date.strftime("%Y-%m-%d")
                    except:
                        date_str = datetime.now().strftime("%Y-%m-%d")
                    
                    # 检查是否是发票邮件
                    if not self.is_invoice_email(subject):
                        continue
                    
                    print(f"\n📧 [{self.name}] {subject[:50]}")
                    print(f"   发件人: {sender[:40]}")
                    
                    # 获取前缀
                    prefix = self.get_sender_prefix(sender, subject)
                    
                    # 下载附件
                    downloaded = self.download_attachments(msg, date_str, prefix)
                    total_downloaded += downloaded
                    
                    # 标记为已读
                    if mark_as_read and downloaded > 0:
                        self.mail.store(email_id, '+FLAGS', '\\Seen')
                    
                except Exception as e:
                    print(f"   ⚠️ 处理邮件失败: {e}")
                    continue
            
        except Exception as e:
            print(f"❌ {self.name} 获取发票失败: {e}")
        
        return total_downloaded


# ============== 主程序 ==============

def load_configs_from_env() -> List[dict]:
    """从环境变量加载配置"""
    configs = []
    
    # 支持多个邮箱配置，格式：INVOICE_EMAIL_1, INVOICE_EMAIL_2, ...
    for i in range(1, 10):
        prefix = f"INVOICE_EMAIL_{i}"
        server = os.getenv(f"{prefix}_SERVER")
        username = os.getenv(f"{prefix}_USER")
        password = os.getenv(f"{prefix}_PASS")
        
        if server and username and password:
            configs.append({
                "name": os.getenv(f"{prefix}_NAME", f"邮箱{i}"),
                "imap_server": server,
                "imap_port": int(os.getenv(f"{prefix}_PORT", "993")),
                "username": username,
                "password": password,
            })
    
    return configs


def setup_config_interactive() -> List[dict]:
    """交互式配置邮箱"""
    configs = []
    
    print("\n" + "="*50)
    print("📧 IMAP 邮箱配置")
    print("="*50)
    print("\n支持的邮箱：")
    print("  • 163 邮箱: imap.163.com (使用授权码)")
    print("  • QQ 邮箱: imap.qq.com (使用授权码)")
    print("  • Gmail: imap.gmail.com (使用应用密码)")
    print("  • Outlook: outlook.office365.com")
    print()
    
    while True:
        print(f"\n--- 配置邮箱 #{len(configs) + 1} ---")
        name = input("邮箱名称 (如: 163邮箱): ").strip()
        if not name:
            break
        
        server = input("IMAP 服务器 (如: imap.163.com): ").strip()
        if not server:
            print("❌ 服务器地址不能为空")
            continue
        
        port = input("IMAP 端口 [993]: ").strip() or "993"
        username = input("邮箱账号: ").strip()
        password = input("密码/授权码: ").strip()
        
        configs.append({
            "name": name,
            "imap_server": server,
            "imap_port": int(port),
            "username": username,
            "password": password,
        })
        
        more = input("\n是否继续添加邮箱? (y/n): ").strip().lower()
        if more != 'y':
            break
    
    return configs


def save_config_to_file(configs: List[dict], filepath: Path):
    """保存配置到文件"""
    import json
    # 保存时隐藏密码
    safe_configs = []
    for c in configs:
        safe_c = c.copy()
        safe_c["password"] = "***"
        safe_configs.append(safe_c)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(safe_configs, f, ensure_ascii=False, indent=2)
    print(f"\n💾 配置已保存到: {filepath}")


def main():
    """主程序"""
    print("="*60)
    print("📧 IMAP 发票下载器")
    print("="*60)
    
    # 确保目标目录存在
    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    
    # 加载配置
    configs = []
    
    # 1. 尝试从环境变量加载
    configs = load_configs_from_env()
    
    # 2. 尝试从配置文件加载
    config_file = Path.home() / ".invoice_manager" / "email_config.json"
    if not configs and config_file.exists():
        import json
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                stored = json.load(f)
                # 需要重新输入密码
                print(f"\n📂 发现配置文件: {config_file}")
                for c in stored:
                    c["password"] = input(f"请输入 {c['name']} ({c['username']}) 的密码: ")
                configs = stored
        except Exception as e:
            print(f"⚠️ 读取配置文件失败: {e}")
    
    # 3. 使用内置配置（如果已填写）
    if not configs and EMAIL_CONFIGS and EMAIL_CONFIGS[0].get("username"):
        configs = EMAIL_CONFIGS
    
    # 4. 交互式配置
    if not configs:
        configs = setup_config_interactive()
        if not configs:
            print("❌ 没有配置邮箱，退出")
            return 1
        
        # 询问是否保存配置
        save = input("\n是否保存配置到文件? (y/n): ").strip().lower()
        if save == 'y':
            config_file.parent.mkdir(parents=True, exist_ok=True)
            save_config_to_file(configs, config_file)
    
    # 下载发票
    print(f"\n{'='*60}")
    print("📥 开始下载发票...")
    print(f"{'='*60}\n")
    
    total_downloaded = 0
    
    for config in configs:
        downloader = IMAPInvoiceDownloader(config)
        if downloader.connect():
            count = downloader.fetch_invoices(mark_as_read=True)
            total_downloaded += count
            downloader.disconnect()
            print(f"\n✅ {config['name']}: 下载 {count} 个附件")
        print()
    
    print(f"{'='*60}")
    print(f"📊 总计下载: {total_downloaded} 个发票附件")
    print(f"📁 保存位置: {TARGET_DIR}")
    print(f"{'='*60}")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

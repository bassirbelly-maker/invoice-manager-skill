#!/usr/bin/env python3
"""
下载发票附件
从 Mac Mail.app 下载未读发票邮件的附件
"""

import subprocess
import sys

def download_invoices():
    script = '''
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
'''
    
    result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True)
    print(result.stdout if result.stdout else "无输出")
    if result.stderr:
        print(f"错误: {result.stderr}", file=sys.stderr)
    
    return result.returncode == 0

if __name__ == "__main__":
    success = download_invoices()
    sys.exit(0 if success else 1)

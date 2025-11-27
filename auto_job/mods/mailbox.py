# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, '../')

import imaplib
import email
import os
import datetime
from email.header import decode_header
from email.utils import parsedate_to_datetime

class Mailbox:
    def __init__(self, email_address, password,imap_server='imap.163.com',imap_port=993):
        self.email_address = email_address
        self.password = password
        self.imap_server = imap_server
        self.imap_port = imap_port
        self.connection = None
    
    def connect(self):
        try:
            self.connection = imaplib.IMAP4_SSL(self.imap_server, self.imap_port)
            self.connection.login(self.email_address, self.password)
            print(f'connect to {self.imap_server} success')
            return True
        except imaplib.IMAP4.error as e:
            print(f'connect to {self.imap_server} failed: {e}')
            return False
    
    def disconnect(self):
        if self.connection:
            try:
                self.connection.logout()
            except:
                pass
            self.connection = None
    
    def get_today_emails(self,mailbox='INBOX'):
        if not self.connection:
            if not self.connect():
                return []
        try:
            self.connection.select(mailbox)
            # 获取今天的日期并格式化为IMAP搜索格式(DD-MM-YYYY)
            today = datetime.date.today()
            date_str = today.strftime('%d-%b-%Y')
            # 搜索当天收到的邮件
            status, email_ids = self.connection.search(None,f'(ON {date_str})')
            if status != 'OK':
                print(f'search email failed: {status}')
                return []
            # 将邮件ID从字节转换为列表
            email_id_list = email_ids[0].split()
            return email_id_list
        except imaplib.IMAP4.error as e:
            print(f'get today email failed: {e}')
            return []
    
    def find_emails_by_subject(self,subject_keyword,mailbox='INBOX',today_only=True):
        if not self.connection:
            if not self.connect():
                return []
        try:
            self.connection.select(mailbox)
            search_criteria = f'SUBJECT "{subject_keyword}"'
            if today_only:
                today = datetime.date.today()
                date_str = today.strftime('%d-%b-%Y')
                search_criteria = f'(ON {date_str} {search_criteria})'
            # 搜索当天收到的邮件
            status, email_ids = self.connection.search(None,search_criteria)
            if status != 'OK':
                print(f'search email failed: {status}')
                return []
            # 将邮件ID从字节转换为列表
            email_id_list = email_ids[0].split()
            return email_id_list
        except imaplib.IMAP4.error as e:
            print(f'get today email failed: {e}')
            return []
    
    def download_attachments(self,email_id,download_dir="./attachments"):
        """
        下载指定邮件的所有附件
        参数:
            email_id: 邮件ID
            download_dir: 附件保存目录
        返回:
            下载的附件文件路径列表
        """
        if not self.connection:
            if not self.connect():
                return []
        downloaded_files = []
        try:
            os.makedirs(download_dir, exist_ok=True)
            # 获取邮件内容
            status,email_data = self.connection.fetch(email_id,'(RFC822)')
            if status != 'OK':
                print(f'fetch email failed: {status}')
                return []
            # 解析邮件内容
            raw_email = email_data[0][1]
            msg = email.message_from_bytes(raw_email)
            # 解码邮件主题
            subject, encoding = decode_header(msg['Subject'])[0]
            if isinstance(subject, bytes):
                subject = subject.decode(encoding or 'utf-8')
            # 处理附件
            for part in msg.walk():
                if part.get_content_maintype() == 'multipart':
                    continue
                # 检查是否为附件
                if part.get('Content-Disposition') is None:
                    continue
                filename = part.get_filename()
                if not filename:
                    continue
                # 解码文件名
                filename_parts = decode_header(filename)
                filename = ""
                for part_filename,encoding in filename_parts:
                    if isinstance(part_filename, bytes):
                        part_filename = part_filename.decode(encoding or 'utf-8')
                    filename += part_filename
                # 保存附件
                filepath = os.path.join(download_dir,filename)
                with open(filepath, 'wb') as f:
                    f.write(part.get_payload(decode=True))
                downloaded_files.append(filepath)
                print(f'下载附件: {filename} -> {filepath}')
            return downloaded_files
        except Exception as e:
            print(f'download attachment failed: {e}')
            return []
    
    def get_email_info(self, email_id):
        """
        获取邮件的基本信息
        参数：
            email_id: 邮件ID
        返回：
            包含邮件基本信息的字典
        """
        if not self.connection:
            if not self.connect():
                return {}
        try:
            status,email_data = self.connection.fetch(email_id,'(RFC822)')
            if status != 'OK':
                print(f"fetch email failed: {status}")
                return None
            # 解析邮件信息
            subject, encoding = decode_header(msg['Subject'])[0]
            if isinstance(subject, bytes):
                subject = subject.decode(encoding or 'utf-8')
            from_, encoding = decode_header(msg.get("From",""))[0]
            if isinstance(from_,bytes):
                from_ = from_.decode(encoding or 'utf-8')
            date_str = msg.get("Date","")
            date = None
            if date_str:
                try:
                    date = parsedate_to_datetime(date_str)
                except:
                    pass
            
            # 获取邮件正文
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    content_type = part.get_content_type()
                    content_disposition = str(part.get("Content-Disposition"))

                    # 跳过附件
                    if "attachment" in content_disposition:
                        continue
                    if content_type == "text/plain":
                        payload = part.get_payload(decode=True)
                        if payload:
                            charser = part.get_content_charset() or 'utf-8'
                            body = payload.decode(charser,errors='replace')
                            break
            else:
                payload = msg.get_payload(decode=True)
                if payload:
                    charser = msg.get_content_charset() or 'utf-8'
                    body = payload.decode(charser,errors='replace')
            return {
                "subject":subject,
                "from":from_,
                "date":date,
                "body":body,
                "has_attachment":any(part.get_filename() for part in msg.walk() if part.get_content_maintype() == 'multipart')
            }
        except Exception as e:
            print(f"get email info failed: {e}")
            return None

# 使用示例
if __name__ == '__main__':
    email_address = "13067802137@163.com"
    password = "STTkrGQuR3YPkPxP"

    # 创建邮箱对象
    mailbox = Mailbox(email_address,password)

    # 连接到邮箱
    if mailbox.connect():
        print("成功连接到邮箱")
        # 获取当天的所有邮件
        today_emails = mailbox.get_today_emails()
        print(f"jin today_emails: {len(today_emails)}")
        # 查找特定主题的邮件
        subject_keyword = "测试"
        subject_emails = mailbox.find_emails_by_subject(subject_keyword)
        print(f"jin subject_emails: {len(subject_emails)}")
        # 下载附件
        for email_id in subject_emails:
            email_info = mailbox.download_attachments(email_id)
            if email_info and email_info["has_attachment"]:
                print(f"下载附件: {email_info['subject']} -> {downloaded_files}")
                downloaded_files = mailbox.download_attachments(email_id)
                print(f'共下载了{len(downloaded_files)}个附件')
        # 断开链接
        mailbox.disconnect()
        print("成功断开与邮箱的连接")
    else:
        print("连接邮箱失败")




        
            
# - * - coding: utf-8 - * -

import os
import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

class BarkBot():
    def __init__(self,default_url='')-> None:
        self.url = default_url
    
    def set_url(self,new_url):
        self.url = new_url
    
    def send_txt(self, one_txt):
        requests.get(self.url + one_txt)
    
    def test(self):
        self,send_txt('测试测试')

class FeishuBot():
    def __init__(self,default_url='default')-> None:
        bot1 = 'https://open.feishu.cn/open-apis/bot/v2/hook/68cafaf7-30c3-4077-a8db-c154bb8d887c'
        if default_url == 'selfshare':
            self.url = bot1
    
    def send_txt(self,txt_params):
        requests.post(self.url,json=txt_params)

    def test(self, test_type = None):
        if test_type == 'readsend':
            params = {
                "msg_type": "text",
                "content": {"text": '养鸡日报20220807' + '\n' + 'some'}
            }
        elif test_type =='datac':
            params = {
                "msg_type": "text",
                "title":"title",
                "content": '养鸡日报20220807' +'\n' + 'some words.',
            }
        elif test_type =='etl':
            params = {
                "msg_type": "text",
                "content": {"text": '养鸡日报20220807' +'\n' + 'some words.'},
            }
        else:
            params = {
                "msg_type": "text",
                "title":"title",
                "content": '养鸡日报20220807' +'\n' + 'some words.',
            }
        self.send_txt(params)
        
class MailBot():
    def __init__(self,server = 'smtp.163.com',port = 25,user = "13067802137@163.com", pw = "STTkrGQuR3YPkPxP"):
        self.server = server
        self.port = port
        self.user = user
        self.pw = pw
    
    def mailee(self, tos, ccs):
        self.tos = tos
        self.ccs = ccs
    
    def send_txt(self, mail_sub,mail_content, file_path = None):
        msg = MIMEMultipart()
        msg['From'] = self.user
        msg['To'] = ','.join(self.tos)
        if self.ccs:
            msg['Cc'] = ','.join(self.ccs)
        msg['Subject'] = mail_sub
        msg.attach(MIMEText(mail_content, 'plain'))
        if file_path:
            with open(file_path, 'rb') as f:
                attachment = MIMEText(f.read(), 'base64', 'utf-8')
                attachment['Content-Type'] = 'application/octet-stream'
                filename = os.path.basename(file_path)
                attachment.add_header('Content-Disposition', 'attachment', filename=('utf-8','',filename))
                msg.attach(attachment)
        with smtplib.SMTP(self.server, self.port) as server:
            server.starttls()
            server.login(self.user, self.pw)
            server.sendmail(self.user, self.tos + self.ccs, msg.as_string())
            print('邮件发送成功')

if __name__ == '__main__':
    mailbot = MailBot()
    mailbot.mailee(['cjgao@cupdata.com'],[])
    mailbot.send_txt('测试邮件','这是一封测试邮件','/Users/xrzhou/Documents/粥粥的仓库/ais.py')
                

    



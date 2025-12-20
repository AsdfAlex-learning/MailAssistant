"""
邮件解析服务
"""
import email
from email import policy
from email.parser import BytesParser
from typing import Union


class MailParser:
    """邮件内容解析器"""
    
    def parse(self, content: Union[bytes, str], file_ext: str) -> str:
        """
        解析邮件内容
        
        Args:
            content: 文件内容（bytes）
            file_ext: 文件扩展名（.txt 或 .eml）
            
        Returns:
            解析后的邮件文本
        """
        if file_ext == ".txt":
            return self._parse_txt(content)
        elif file_ext == ".eml":
            return self._parse_eml(content)
        else:
            raise ValueError(f"不支持的文件格式: {file_ext}")
    
    def _parse_txt(self, content: Union[bytes, str]) -> str:
        """解析TXT格式邮件"""
        # 如果已经是 str，直接返回
        if isinstance(content, str):
            return content.strip()

        # 尝试多种编码
        encodings = ["utf-8", "gbk", "gb2312", "latin-1"]

        for encoding in encodings:
            try:
                return content.decode(encoding).strip()
            except (UnicodeDecodeError, AttributeError):
                continue

        # 最后尝试忽略错误
        return content.decode("utf-8", errors="ignore").strip()
    
    def _parse_eml(self, content: Union[bytes, str]) -> str:
        """解析EML格式邮件"""
        if isinstance(content, str):
            content = content.encode("utf-8")

        parser = BytesParser(policy=policy.default)
        msg = parser.parsebytes(content)
        
        # 提取邮件信息
        parts = []
        
        # 邮件主题
        subject = msg.get("Subject", "")
        if subject:
            parts.append(f"主题: {subject}")
        
        # 发件人
        from_addr = msg.get("From", "")
        if from_addr:
            parts.append(f"发件人: {from_addr}")
        
        # 收件人
        to_addr = msg.get("To", "")
        if to_addr:
            parts.append(f"收件人: {to_addr}")
        
        # 日期
        date = msg.get("Date", "")
        if date:
            parts.append(f"日期: {date}")
        
        # 邮件正文
        body = self._extract_body(msg)
        if body:
            parts.append(f"\n正文:\n{body}")
        
        return "\n".join(parts)
    
    def _extract_body(self, msg: email.message.Message) -> str:
        """提取邮件正文"""
        body_parts = []
        
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition", ""))
                
                # 跳过附件
                if "attachment" in content_disposition:
                    continue
                
                # 优先提取纯文本
                if content_type == "text/plain":
                    payload = part.get_payload(decode=True)
                    if payload:
                        charset = part.get_content_charset() or "utf-8"
                        try:
                            body_parts.append(payload.decode(charset))
                        except UnicodeDecodeError:
                            body_parts.append(payload.decode("utf-8", errors="ignore"))
        else:
            # 非多部分邮件
            payload = msg.get_payload(decode=True)
            if payload:
                charset = msg.get_content_charset() or "utf-8"
                try:
                    body_parts.append(payload.decode(charset))
                except UnicodeDecodeError:
                    body_parts.append(payload.decode("utf-8", errors="ignore"))
        
        return "\n".join(body_parts).strip()


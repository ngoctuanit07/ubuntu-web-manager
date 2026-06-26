"""Các hàm xác thực dữ liệu đầu vào."""
import validators
from app.core.exceptions import ValidationError

def validate_domain(domain: str) -> bool:
    if not validators.domain(domain):
        raise ValidationError(f"Tên miền không hợp lệ: {domain}")
    return True

def validate_ip(ip: str) -> bool:
    if not validators.ipv4(ip) and not validators.ipv6(ip):
        raise ValidationError(f"Địa chỉ IP không hợp lệ: {ip}")
    return True
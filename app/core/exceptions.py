"""Định nghĩa các Exception tùy chỉnh cho toàn bộ ứng dụng."""

class UWMBaseException(Exception):
    """Lớp Exception cơ sở cho Ubuntu Web Manager."""
    pass

class ConfigurationError(UWMBaseException):
    """Lỗi liên quan đến việc đọc/ghi cấu hình hoặc thiếu biến môi trường."""
    pass

class ShellExecutionError(UWMBaseException):
    """Lỗi khi thực thi một lệnh shell trên hệ điều hành."""
    pass

class ValidationError(UWMBaseException):
    """Lỗi khi dữ liệu đầu vào (IP, Domain, Text) không hợp lệ."""
    pass
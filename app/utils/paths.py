"""Quản lý đường dẫn tập trung."""
import os
from pathlib import Path

# Thư mục gốc dự án (lùi 3 cấp từ app/utils/paths.py)
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Các thư mục dữ liệu
LOGS_DIR = BASE_DIR / "logs"
STORAGE_DIR = BASE_DIR / "storage"
BACKUP_DIR = BASE_DIR / "backup"
TEMPLATES_DIR = BASE_DIR / "templates"

def init_directories():
    """Khởi tạo các thư mục cần thiết nếu chưa tồn tại."""
    for directory in [LOGS_DIR, STORAGE_DIR, BACKUP_DIR, TEMPLATES_DIR]:
        directory.mkdir(parents=True, exist_ok=True)
#!/usr/bin/env python3
import sys
from pathlib import Path

# Thêm đường dẫn project vào sys.path để tránh lỗi import
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.cli import cli

def main() -> int:
    try:
        cli()
    except KeyboardInterrupt:
        print("\nĐã hủy bởi người dùng.")
        return 130
    except Exception as exc:
        print(f"Lỗi hệ thống: {exc}")
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
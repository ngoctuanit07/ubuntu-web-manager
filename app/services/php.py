"""Dịch vụ quản lý đa phiên bản PHP & PHP-FPM."""
import re
from loguru import logger
from typing import List
from app.core.container import Container
from app.core.shell import ShellService

class PHPService:
    def __init__(self):
        self.shell = Container.resolve(ShellService)
        # Khai báo các module extension cơ bản thường dùng cho web
        self.common_extensions = [
            "cli", "fpm", "mysql", "curl", "gd", "mbstring", 
            "xml", "zip", "bcmath", "intl", "readline"
        ]

    def is_installed(self) -> bool:
        return self.shell.is_installed("php")

    def get_installed_versions(self) -> List[str]:
        """Quét các phiên bản PHP hiện đang cài đặt trên máy."""
        code, stdout, _ = self.shell.execute("ls /etc/php/")
        if code != 0 or not stdout:
            return []
        # Lấy danh sách thư mục (ví dụ: 7.4, 8.1, 8.3)
        return [v for v in stdout.split('\n') if re.match(r'^\d+\.\d+$', v)]

    def install_version(self, version: str) -> bool:
        """Cài đặt một phiên bản PHP cụ thể (VD: 8.2)."""
        logger.info(f"Bắt đầu cài đặt PHP {version}...")
        try:
            # Add ppa:ondrej/php để lấy được mọi version PHP mới nhất
            if not self.shell.is_installed("add-apt-repository"):
                self.shell.run("sudo apt-get install software-properties-common -y")
            
            self.shell.run("sudo add-apt-repository ppa:ondrej/php -y")
            self.shell.run("sudo apt-get update -y")

            # Xây dựng danh sách các gói cần cài (php8.2-fpm, php8.2-mysql...)
            packages = " ".join([f"php{version}-{ext}" for ext in self.common_extensions])
            
            self.shell.run(f"sudo apt-get install {packages} -y", timeout=900)
            
            # Khởi động service FPM
            service_name = f"php{version}-fpm"
            self.shell.systemctl("enable", service_name)
            self.shell.systemctl("start", service_name)
            
            return True
        except Exception as e:
            logger.error(f"Lỗi cài đặt PHP {version}: {e}")
            return False

    def restart_fpm(self, version: str) -> bool:
        """Khởi động lại PHP-FPM của một phiên bản."""
        try:
            self.shell.systemctl("restart", f"php{version}-fpm")
            return True
        except Exception:
            return False
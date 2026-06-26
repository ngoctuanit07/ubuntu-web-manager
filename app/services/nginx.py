"""Dịch vụ quản lý máy chủ web Nginx."""
from loguru import logger
from app.core.container import Container
from app.core.shell import ShellService

class NginxService:
    def __init__(self):
        self.shell = Container.resolve(ShellService)
        self.service_name = "nginx"

    def is_installed(self) -> bool:
        return self.shell.is_installed("nginx")

    def get_status(self) -> str:
        if not self.is_installed():
            return "Chưa cài đặt"
        try:
            return self.shell.systemctl("is-active", self.service_name)
        except Exception:
            return "Lỗi/Không hoạt động"

    def install(self) -> bool:
        logger.info("Bắt đầu cài đặt Nginx...")
        try:
            self.shell.run("sudo apt-get update -y")
            self.shell.run("sudo apt-get install nginx -y", timeout=300)
            self.shell.systemctl("enable", self.service_name)
            self.shell.systemctl("start", self.service_name)
            return True
        except Exception as e:
            logger.error(f"Lỗi cài đặt Nginx: {e}")
            return False

    def check_config(self) -> bool:
        """Chạy `nginx -t` để kiểm tra lỗi cú pháp file cấu hình trước khi reload."""
        code, _, stderr = self.shell.execute("sudo nginx -t")
        if code != 0:
            logger.error(f"Lỗi cấu hình Nginx: {stderr}")
            return False
        return True

    def reload(self) -> bool:
        if not self.check_config():
            return False
        try:
            self.shell.systemctl("reload", self.service_name)
            return True
        except Exception:
            return False
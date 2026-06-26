"""
Module Service quản lý MySQL/MariaDB.
"""
from loguru import logger
from app.core.container import Container
from app.core.shell import ShellService
from app.core.exceptions import ShellExecutionError

class MySQLService:
    def __init__(self):
        # Lấy ShellService từ Container để giao tiếp với hệ điều hành
        self.shell = Container.resolve(ShellService)
        # Tên service trong Ubuntu có thể là mysql hoặc mariadb
        self.service_name = "mysql" 

    def is_installed(self) -> bool:
        """Kiểm tra MySQL đã được cài đặt chưa."""
        return self.shell.is_installed("mysql")

    def get_status(self) -> str:
        """Lấy trạng thái hiện tại của MySQL."""
        if not self.is_installed():
            return "Chưa cài đặt"
        try:
            return self.shell.systemctl("is-active", self.service_name)
        except Exception:
            return "Lỗi không xác định"

    def install(self) -> bool:
        """Cài đặt MySQL Server."""
        logger.info("Bắt đầu cài đặt MySQL Server...")
        try:
            # Chạy lệnh cài đặt
            self.shell.run("sudo apt-get update -y")
            self.shell.run("sudo apt-get install mysql-server -y", timeout=600)
            
            # Kích hoạt khởi động cùng OS
            self.shell.systemctl("enable", self.service_name)
            self.shell.systemctl("start", self.service_name)
            
            logger.info("Cài đặt MySQL thành công.")
            return True
        except ShellExecutionError as e:
            logger.error(f"Lỗi cài đặt MySQL: {e}")
            return False

    def secure_installation(self, root_password: str) -> None:
        """Thiết lập bảo mật và đặt mật khẩu Root cho MySQL."""
        logger.info("Đang thiết lập bảo mật MySQL...")
        # Ở đây bạn có thể dùng shell để chạy mysql_secure_installation
        # hoặc chạy các câu lệnh SQL trực tiếp qua lệnh bash
        query = f"ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY '{root_password}'; FLUSH PRIVILEGES;"
        command = f'sudo mysql -e "{query}"'
        self.shell.run(command)
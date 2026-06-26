"""
Dịch vụ cài đặt và cấu hình phpMyAdmin.
Hỗ trợ cài đặt tự động không cần tương tác (non-interactive) và liên kết ra Web Root.
"""
import os
from loguru import logger
from app.core.container import Container
from app.core.shell import ShellService

class PhpMyAdminService:
    def __init__(self):
        self.shell = Container.resolve(ShellService)

    def is_installed(self) -> bool:
        """Kiểm tra xem mã nguồn phpMyAdmin đã được tải về máy chưa."""
        # Thư mục mặc định khi apt install phpmyadmin
        return os.path.exists("/usr/share/phpmyadmin")

    def install(self) -> bool:
        """
        Cài đặt phpMyAdmin ở chế độ tự động (không hiện bảng hỏi màu hồng của Ubuntu).
        """
        logger.info("Bắt đầu cài đặt phpMyAdmin (Chế độ tự động)...")
        try:
            # Dùng DEBIAN_FRONTEND=noninteractive để bỏ qua các prompt tương tác
            env_vars = "DEBIAN_FRONTEND=noninteractive"
            command = f"sudo {env_vars} apt-get install phpmyadmin -y"
            
            self.shell.run(command, timeout=600)
            logger.info("Đã cài đặt phpMyAdmin thành công vào /usr/share/phpmyadmin.")
            return True
            
        except Exception as e:
            logger.error(f"Lỗi cài đặt phpMyAdmin: {e}")
            return False

    def link_to_webroot(self, web_root_path: str = "/var/www/html/phpmyadmin") -> bool:
        """
        Tạo Symlink (liên kết mềm) đưa thư mục phpMyAdmin ẩn ra thư mục public của Web Server.
        Thường dùng cho cả Apache và Nginx.
        
        Args:
            web_root_path: Đường dẫn bạn muốn truy cập (VD: /var/www/html/pma)
        """
        logger.info(f"Đang tạo Symlink phpMyAdmin ra: {web_root_path}")
        try:
            if not self.is_installed():
                logger.warning("phpMyAdmin chưa được cài đặt trên hệ thống.")
                return False
                
            # Xóa symlink hoặc thư mục cũ nếu bị trùng tên
            if os.path.exists(web_root_path) or os.path.islink(web_root_path):
                self.shell.run(f"sudo rm -rf {web_root_path}")
                
            # Tạo liên kết mềm
            self.shell.run(f"sudo ln -s /usr/share/phpmyadmin {web_root_path}")
            
            # Đảm bảo quyền sở hữu phù hợp để Web Server có thể đọc được
            self.shell.run(f"sudo chown -h www-data:www-data {web_root_path}")
            
            logger.info("Đã tạo Symlink phpMyAdmin thành công.")
            return True
            
        except Exception as e:
            logger.error(f"Lỗi khi tạo Symlink phpMyAdmin: {e}")
            return False
            
    def remove(self) -> bool:
        """Gỡ bỏ hoàn toàn phpMyAdmin khỏi hệ thống."""
        logger.info("Đang gỡ bỏ phpMyAdmin...")
        try:
            self.shell.run("sudo apt-get purge phpmyadmin -y")
            self.shell.run("sudo apt-get autoremove -y")
            return True
        except Exception as e:
            logger.error(f"Lỗi gỡ bỏ phpMyAdmin: {e}")
            return False
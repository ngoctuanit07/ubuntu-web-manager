"""
Dịch vụ quản lý máy chủ web Apache2.
Cung cấp các hàm cài đặt, quản lý service và cấu hình Virtual Host.
"""
from loguru import logger
from app.core.container import Container
from app.core.shell import ShellService

class ApacheService:
    def __init__(self):
        self.shell = Container.resolve(ShellService)
        self.service_name = "apache2"

    def is_installed(self) -> bool:
        """Kiểm tra Apache2 đã được cài đặt chưa."""
        return self.shell.is_installed("apache2")

    def get_status(self) -> str:
        """Lấy trạng thái hoạt động của service Apache2."""
        if not self.is_installed():
            return "Chưa cài đặt"
        try:
            return self.shell.systemctl("is-active", self.service_name)
        except Exception:
            return "Lỗi/Không hoạt động"

    def install(self) -> bool:
        """Cài đặt Apache2 và bật các module cơ bản."""
        logger.info("Bắt đầu cài đặt Apache2...")
        try:
            self.shell.run("sudo apt-get update -y")
            self.shell.run("sudo apt-get install apache2 -y", timeout=300)
            
            # Kích hoạt module rewrite (Bắt buộc cho WordPress, Laravel...)
            self.shell.run("sudo a2enmod rewrite")
            
            self.shell.systemctl("enable", self.service_name)
            self.shell.systemctl("restart", self.service_name)
            logger.info("Đã cài đặt Apache2 thành công.")
            return True
        except Exception as e:
            logger.error(f"Lỗi cài đặt Apache2: {e}")
            return False

    def reload(self) -> bool:
        """Tải lại cấu hình không làm gián đoạn service (Graceful reload)."""
        logger.info("Đang tải lại cấu hình Apache2...")
        try:
            # Kiểm tra cú pháp trước khi reload để tránh sập web
            code, _, stderr = self.shell.execute("sudo apache2ctl configtest")
            if code != 0:
                logger.error(f"Lỗi cú pháp Apache2: {stderr}")
                return False
                
            self.shell.systemctl("reload", self.service_name)
            return True
        except Exception as e:
            logger.error(f"Lỗi reload Apache2: {e}")
            return False

    def create_vhost(self, domain: str, document_root: str) -> bool:
        """
        Tạo và kích hoạt một Virtual Host mới cho Apache.
        """
        logger.info(f"Đang tạo Virtual Host cho tên miền: {domain}")
        vhost_content = f"""<VirtualHost *:80>
    ServerName {domain}
    ServerAlias www.{domain}
    DocumentRoot {document_root}

    <Directory {document_root}>
        Options Indexes FollowSymLinks
        AllowOverride All
        Require all granted
    </Directory>

    ErrorLog ${{APACHE_LOG_DIR}}/{domain}_error.log
    CustomLog ${{APACHE_LOG_DIR}}/{domain}_access.log combined
</VirtualHost>
"""
        try:
            # 1. Tạo thư mục DocumentRoot nếu chưa có
            self.shell.run(f"sudo mkdir -p {document_root}")
            self.shell.run(f"sudo chown -R $USER:www-data {document_root}")
            self.shell.run(f"sudo chmod -R 755 {document_root}")

            # 2. Ghi file cấu hình .conf vào sites-available
            conf_path = f"/etc/apache2/sites-available/{domain}.conf"
            # Dùng thủ thuật echo truyền vào sudo tee để ghi file với quyền root
            self.shell.run(f"echo '{vhost_content}' | sudo tee {conf_path} > /dev/null")

            # 3. Kích hoạt site và tải lại Apache
            self.shell.run(f"sudo a2ensite {domain}.conf")
            return self.reload()
            
        except Exception as e:
            logger.error(f"Lỗi khi tạo Virtual Host Apache cho {domain}: {e}")
            return False
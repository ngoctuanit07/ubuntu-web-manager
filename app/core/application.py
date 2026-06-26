"""Module khởi tạo Ứng dụng (Application Bootstrap)."""
import os
import platform
from loguru import logger

try:
    import distro
except ImportError:
    distro = None

from app.core.container import Container
from app.core.config import AppConfig
from app.core.logger import AppLogger
from app.core.shell import ShellService
from app.utils.ui import UIHelper

# Import các Service Nghiệp vụ để đăng ký
from app.services.mysql import MySQLService
from app.services.php import PHPService
from app.services.apache import ApacheService
from app.services.phpmyadmin import PhpMyAdminService
from app.services.nginx import NginxService

class ApplicationBootstrapper:
    @classmethod
    def boot(cls, debug_override: bool = False) -> None:
        """Thực thi chuỗi khởi động ứng dụng."""
        cls._register_core(debug_override)
        cls._register_business_services()
        cls._check_environment()
        logger.debug("Hệ thống Ubuntu Web Manager (UWM) đã khởi động thành công.")

    @staticmethod
    def _register_core(debug_override: bool) -> None:
        """Đăng ký các thành phần nền tảng hệ thống."""
        # Config
        config = AppConfig()
        if debug_override:
            config.debug = True
        config.setup_directories()
        Container.register(AppConfig, config)

        # Logger
        app_logger = AppLogger(config)
        Container.register(AppLogger, app_logger)

        # UI & Shell
        Container.register(UIHelper, UIHelper())
        Container.register(ShellService, ShellService())

    @staticmethod
    def _register_business_services() -> None:
        """Đăng ký các dịch vụ nghiệp vụ sử dụng Factory (Lazy Loading)."""
        Container.register_factory(MySQLService, lambda: MySQLService())
        Container.register_factory(PHPService, lambda: PHPService())
        Container.register_factory(ApacheService, lambda: ApacheService())
        Container.register_factory(PhpMyAdminService, lambda: PhpMyAdminService())
        Container.register_factory(NginxService, lambda: NginxService())

    @staticmethod
    def _check_environment() -> None:
        """Kiểm tra điều kiện môi trường hệ điều hành và quyền Root."""
        ui = Container.resolve(UIHelper)
        
        # Kiểm tra OS
        current_os = platform.system().lower()
        if current_os != "linux":
            ui.print_warning(f"Cảnh báo: Bạn đang chạy trên {current_os}. Phần mềm này được thiết kế cho Linux.")
        elif distro:
            if distro.id().lower() not in ["ubuntu", "debian"]:
                ui.print_warning(f"Cảnh báo: Hệ điều hành hiện tại là '{distro.name()}'. Có thể xảy ra lỗi tương thích.")

        # Kiểm tra quyền Root
        if hasattr(os, 'geteuid') and os.geteuid() != 0:
            logger.warning("Tiến trình khởi chạy thiếu quyền Root.")
            ui.print_warning("Chú ý: Bạn đang chạy công cụ không có quyền Root (sudo). Một số tác vụ hệ thống sẽ bị từ chối.")

def bootstrap_app(debug_override: bool = False) -> None:
    """Facade function - Được gọi trực tiếp từ app/cli.py."""
    ApplicationBootstrapper.boot(debug_override=debug_override)
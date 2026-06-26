"""Quản lý cấu hình toàn cục (Configuration)."""
import os
import yaml
from pathlib import Path
from dotenv import load_dotenv
from typing import Any, Dict, List

class AppConfig:
    def __init__(self):
        self.base_dir = Path(__file__).resolve().parent.parent.parent
        load_dotenv(self.base_dir / ".env")
        
        # Cấu hình cơ bản
        self.app_name = os.getenv("APP_NAME", "Ubuntu Web Manager")
        self.version = os.getenv("APP_VERSION", "1.0.0")
        self.env = os.getenv("APP_ENV", "production")
        
        debug_env = str(os.getenv("DEBUG", "False")).strip().lower()
        self.debug = debug_env in ("true", "1", "yes", "t", "on")
        
        # Thư mục hệ thống
        self.logs_dir = self.base_dir / "logs"
        self.storage_dir = self.base_dir / "storage"
        self.backup_dir = self.base_dir / "backup"
        self.templates_dir = self.base_dir / "templates"
        
        # Cấu hình từ file YAML (nếu có)
        self._yaml_config: Dict[str, Any] = self._load_yaml_config()
        
        # Cấu hình Service (Mặc định cho Ubuntu)
        self.nginx_config_dir = self._get_yaml_value("nginx.config_dir", "/etc/nginx")
        self.apache_config_dir = self._get_yaml_value("apache.config_dir", "/etc/apache2")
        self.mysql_config_dir = self._get_yaml_value("mysql.config_dir", "/etc/mysql")

    def _load_yaml_config(self) -> Dict[str, Any]:
        yaml_path = self.base_dir / "config.yaml"
        if yaml_path.exists():
            try:
                with open(yaml_path, "r", encoding="utf-8") as file:
                    parsed = yaml.safe_load(file)
                    return parsed if parsed else {}
            except Exception:
                pass
        return {}

    def _get_yaml_value(self, key_path: str, default: Any = None) -> Any:
        keys = key_path.split(".")
        data = self._yaml_config
        for key in keys:
            if isinstance(data, dict) and key in data:
                data = data[key]
            else:
                return default
        return data

    def setup_directories(self) -> None:
        """Tự động tạo các thư mục lưu trữ nếu chưa tồn tại."""
        for directory in [self.logs_dir, self.storage_dir, self.backup_dir, self.templates_dir]:
            directory.mkdir(parents=True, exist_ok=True)
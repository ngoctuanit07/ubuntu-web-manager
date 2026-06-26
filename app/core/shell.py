"""Dịch vụ Shell - Giao tiếp an toàn với hệ điều hành Ubuntu."""
import subprocess
import shutil
import sys
from typing import Tuple, Optional
from loguru import logger
from app.core.exceptions import ShellExecutionError

class ShellService:
    def run(self, command: str, check: bool = True, timeout: int = 300, cwd: Optional[str] = None) -> str:
        """Thực thi lệnh shell cơ bản và trả về stdout."""
        logger.debug(f"Executing: {command}")
        try:
            result = subprocess.run(
                command, shell=True, check=check, timeout=timeout,
                cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
            )
            return result.stdout.strip()
        except subprocess.TimeoutExpired:
            logger.error(f"Timeout ({timeout}s): {command}")
            raise ShellExecutionError(f"Lệnh vượt quá thời gian cho phép: {command}")
        except subprocess.CalledProcessError as e:
            logger.error(f"Lệnh thất bại (Code {e.returncode}): {command}\nLỗi: {e.stderr.strip()}")
            if check:
                raise ShellExecutionError(f"Lỗi khi chạy lệnh: {e.stderr.strip()}")
            return e.stderr.strip()

    def execute(self, command: str, timeout: int = 300, cwd: Optional[str] = None) -> Tuple[int, str, str]:
        """Thực thi lệnh và trả về (Return Code, Stdout, Stderr) mà không văng Exception."""
        logger.debug(f"Executing (No-check): {command}")
        try:
            result = subprocess.run(
                command, shell=True, timeout=timeout, cwd=cwd,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
            )
            return result.returncode, result.stdout.strip(), result.stderr.strip()
        except subprocess.TimeoutExpired:
            return 124, "", "Lệnh bị hủy do Timeout."

    def run_interactive(self, command: str, cwd: Optional[str] = None) -> int:
        """Chạy lệnh tương tác trực tiếp với Terminal (nano, vim, htop)."""
        logger.debug(f"Bắt đầu phiên tương tác: {command}")
        try:
            result = subprocess.run(
                command, shell=True, cwd=cwd,
                stdout=sys.stdout, stderr=sys.stderr, stdin=sys.stdin
            )
            return result.returncode
        except Exception as e:
            raise ShellExecutionError(f"Không thể khởi chạy phiên tương tác: {str(e)}")

    def is_installed(self, command_name: str) -> bool:
        """Kiểm tra một gói phần mềm đã có trong PATH hay chưa."""
        return shutil.which(command_name) is not None

    def systemctl(self, action: str, service: str) -> str:
        """Hàm tiện ích tương tác với systemd."""
        valid_actions = ["start", "stop", "restart", "reload", "status", "enable", "disable", "is-active"]
        if action not in valid_actions:
            raise ValueError(f"Hành động '{action}' không hợp lệ đối với systemctl.")
        
        command = f"sudo systemctl {action} {service}"
        if action == "is-active":
            code, stdout, _ = self.execute(command)
            return stdout
        return self.run(command)
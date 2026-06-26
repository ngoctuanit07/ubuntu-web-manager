"""
Module Quản lý Menu Tương tác Chính của Ubuntu Web Manager.
"""
import sys
import questionary
from loguru import logger
from app.core.container import Container
from app.utils.ui import UIHelper
from app.core.shell import ShellService

def show_main_menu():
    """Hiển thị menu điều hướng chính của hệ thống."""
    # Lấy UIHelper từ Container để vẽ giao diện
    ui = Container.resolve(UIHelper)
    
    while True:
        ui.console.clear()
        ui.print_header("UBUNTU WEB MANAGER - BẢNG ĐIỀU KHIỂN CHÍNH")
        
        choice = questionary.select(
            "Vui lòng chọn danh mục quản lý:",
            choices=[
                "1. 🌐 Quản lý Web Server (Nginx)",
                "2. 🗄️ Quản lý Database (MySQL)",
                "3. 🐘 Quản lý PHP",
                "4. 💻 Thông tin & Trạng thái Hệ thống",
                "5. 🔄 Cập nhật Hệ điều hành (apt update)",
                questionary.Separator(),
                "0. ❌ Thoát chương trình"
            ],
            instruction="(Sử dụng phím mũi tên để di chuyển, Enter để chọn)"
        ).ask()

        # Xử lý khi người dùng ấn Ctrl+C hoặc chọn Thoát
        if choice is None or choice.startswith("0"):
            ui.print_warning("Đang đóng các tiến trình và thoát hệ thống. Hẹn gặp lại!")
            sys.exit(0)
            
        elif choice.startswith("1"):
            _show_nginx_menu(ui)
            
        elif choice.startswith("2"):
            _show_mysql_menu(ui)
            
        elif choice.startswith("3"):
            ui.print_warning("Tính năng Quản lý PHP đang được xây dựng.")
            _pause()
            
        elif choice.startswith("4"):
            _show_system_menu(ui)
            
        elif choice.startswith("5"):
            _execute_system_update(ui)

# ==========================================
# CÁC HÀM XỬ LÝ MENU CON (SUB-MENUS)
# ==========================================

def _show_nginx_menu(ui: UIHelper):
    """Sub-menu dành riêng cho việc quản lý Nginx."""
    shell = Container.resolve(ShellService)
    
    while True:
        ui.console.clear()
        ui.print_header("QUẢN LÝ WEB SERVER (NGINX)")
        
        choice = questionary.select(
            "Chọn thao tác với Nginx:",
            choices=[
                "1. Kiểm tra trạng thái Nginx",
                "2. Khởi động lại (Restart)",
                "3. Tải lại cấu hình (Reload)",
                "4. Tạo Virtual Host mới",
                questionary.Separator(),
                "0. Quay lại Menu Chính"
            ]
        ).ask()

        if choice is None or choice.startswith("0"):
            break  # Thoát khỏi vòng lặp sub-menu để quay lại menu chính
            
        try:
            if choice.startswith("1"):
                status = shell.systemctl("status", "nginx")
                ui.console.print(status)
            elif choice.startswith("2"):
                shell.systemctl("restart", "nginx")
                ui.print_success("Đã khởi động lại Nginx thành công!")
            elif choice.startswith("3"):
                shell.systemctl("reload", "nginx")
                ui.print_success("Đã tải lại cấu hình Nginx thành công!")
            elif choice.startswith("4"):
                ui.print_warning("Tính năng tạo Virtual Host đang được phát triển.")
        except Exception as e:
            ui.print_error(f"Đã xảy ra lỗi: {str(e)}")
            
        _pause()

def _show_mysql_menu(ui: UIHelper):
    """Sub-menu dành riêng cho việc quản lý MySQL/MariaDB."""
    while True:
        ui.console.clear()
        ui.print_header("QUẢN LÝ DATABASE (MYSQL)")
        
        choice = questionary.select(
            "Chọn thao tác với Database:",
            choices=[
                "1. Kiểm tra trạng thái MySQL",
                "2. Tạo Database mới",
                "3. Đổi mật khẩu Root",
                questionary.Separator(),
                "0. Quay lại Menu Chính"
            ]
        ).ask()

        if choice is None or choice.startswith("0"):
            break
            
        ui.print_warning(f"Bạn đã chọn: {choice}. Tính năng này đang được gắn logic nghiệp vụ.")
        _pause()

def _show_system_menu(ui: UIHelper):
    """Sub-menu hiển thị thông tin hệ thống trực tiếp."""
    shell = Container.resolve(ShellService)
    ui.console.clear()
    ui.print_header("THÔNG TIN TRẠNG THÁI HỆ THỐNG")
    
    try:
        # Lấy thông tin thực tế từ hệ điều hành qua ShellService
        uptime = shell.run("uptime -p")
        # Lấy RAM (Tổng / Đã dùng)
        ram_info = shell.run("free -h | awk '/^Mem:/ {print $3 \" / \" $2}'")
        # Lấy dung lượng ổ cứng Root (Đã dùng / Tổng / Phần trăm)
        disk_info = shell.run("df -h / | awk 'NR==2 {print $3 \" / \" $2 \" (\" $5 \")\"}'")
        
        # In ra dưới dạng bảng (Table) thông qua UIHelper
        ui.render_table(
            title="System Resources",
            columns=["Thành phần", "Trạng thái / Thông số"],
            rows=[
                ["Thời gian hoạt động (Uptime)", uptime],
                ["Bộ nhớ RAM (Đã dùng / Tổng)", ram_info],
                ["Ổ đĩa Root (Đã dùng / Tổng)", disk_info]
            ]
        )
    except Exception as e:
        ui.print_error(f"Không thể lấy thông tin hệ thống: {str(e)}")
        logger.error(f"Lỗi khi lấy thông tin hệ thống: {str(e)}")
        
    _pause()

def _execute_system_update(ui: UIHelper):
    """Hàm chạy tiến trình cập nhật hệ thống (có thanh loading)."""
    shell = Container.resolve(ShellService)
    ui.console.clear()
    ui.print_header("CẬP NHẬT HỆ ĐIỀU HÀNH")
    
    ui.print_warning("Quá trình này có thể mất vài phút tùy thuộc vào tốc độ mạng...")
    
    try:
        # Sử dụng alive_bar từ UIHelper để hiển thị hiệu ứng tải
        with ui.show_spinner("Đang chạy 'apt-get update'...", total=100) as bar:
            # Lưu ý: Chạy thực tế có thể cần quyền sudo ko password hoặc xử lý prompt
            shell.run("sudo apt-get update -y", timeout=600)
            bar(100)  # Kéo thanh tiến trình lên 100% khi xong
            
        ui.print_success("Đã cập nhật danh sách gói phần mềm thành công!")
    except Exception as e:
        ui.print_error(f"Lỗi cập nhật: {str(e)}")
        logger.error(f"Lỗi apt-get update: {str(e)}")
        
    _pause()

# ==========================================
# CÁC HÀM TIỆN ÍCH HỖ TRỢ MENU
# ==========================================

def _pause():
    """Hàm tiện ích giúp tạm dừng màn hình chờ người dùng đọc thông báo."""
    questionary.press_any_key_to_continue("Nhấn phím bất kỳ để tiếp tục...").ask()
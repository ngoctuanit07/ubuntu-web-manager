"""Điểm neo của Click CLI."""
import click
from app.core.application import bootstrap_app
from app.menu.main import show_main_menu

@click.group(invoke_without_command=True)
@click.option('--debug', is_flag=True, help="Bật chế độ xuất lỗi chi tiết (Debug Mode).")
@click.pass_context
def cli(ctx, debug):
    """Công cụ CLI quản lý máy chủ Ubuntu chuyên nghiệp."""
    # Bootstrap hệ thống: tạo thư mục, khởi tạo log,...
    bootstrap_app(debug_override=debug)
    
    # Nếu không có lệnh con nào được gọi (chỉ gõ `python uwm.py`)
    if ctx.invoked_subcommand is None:
        show_main_menu()

@cli.command()
def version():
    """Hiển thị phiên bản hiện tại."""
    from app.utils.constants import APP_NAME, APP_VERSION
    click.echo(f"{APP_NAME} v{APP_VERSION}")
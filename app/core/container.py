"""Service Container - Quản lý Dependency Injection (DI) với Thread-Safe và Lazy Loading."""
import threading
from typing import TypeVar, Type, Any, Dict, Callable

T = TypeVar('T')

class Container:
    _instances: Dict[Type, Any] = {}
    _factories: Dict[Type, Callable[[], Any]] = {}
    _lock = threading.Lock()

    @classmethod
    def register(cls, interface: Type[T], implementation: T) -> None:
        """Đăng ký một instance (Singleton) trực tiếp vào Container."""
        with cls._lock:
            cls._instances[interface] = implementation

    @classmethod
    def register_factory(cls, interface: Type[T], factory_function: Callable[[], T]) -> None:
        """Đăng ký một Factory (Lazy Loading). Service chỉ được khởi tạo khi có lời gọi resolve()."""
        with cls._lock:
            cls._factories[interface] = factory_function

    @classmethod
    def resolve(cls, interface: Type[T]) -> T:
        """Lấy một instance của dịch vụ đã đăng ký."""
        with cls._lock:
            if interface in cls._instances:
                return cls._instances[interface]

            if interface in cls._factories:
                try:
                    instance = cls._factories[interface]()
                    cls._instances[interface] = instance
                    return instance
                except Exception as e:
                    raise RuntimeError(f"Lỗi khởi tạo dịch vụ '{interface.__name__}': {str(e)}")

        raise ValueError(f"Dịch vụ '{interface.__name__}' chưa được đăng ký trong Container.")

    @classmethod
    def clear(cls) -> None:
        """Xóa toàn bộ service (Thường dùng trong Unit Test)."""
        with cls._lock:
            cls._instances.clear()
            cls._factories.clear()
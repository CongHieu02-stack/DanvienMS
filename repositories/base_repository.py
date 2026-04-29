from abc import ABC, abstractmethod
from entities.nhan_su import NhanSu
from typing import List


class NhanSuRepository(ABC):

    @abstractmethod
    def add(self, ns: NhanSu) -> None:
        """Thêm một nhân sự mới vào kho lưu trữ"""
        pass

    @abstractmethod
    def get_all(self, search_name: str = "") -> List[NhanSu]:
        """Lấy danh sách nhân sự, có hỗ trợ lọc theo tên"""
        pass

    @abstractmethod
    def update(self, ns: NhanSu) -> None:
        """Cập nhật thông tin nhân sự đã tồn tại"""
        pass

    @abstractmethod
    def delete(self, id: int) -> None:
        """Xóa nhân sự theo ID"""
        pass
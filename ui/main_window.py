import customtkinter as ctk
from CTkMessagebox import CTkMessagebox
from CTkTable import CTkTable
from PIL import Image, ImageTk
import os
from utils import get_resource_path, format_date_from_db, format_date_to_db
from entities.nhan_su import NhanSu
from ui.components import SidebarItem
from ui.forms import NhanSuForm
from config import COLORS


class MainWindow(ctk.CTk):
    """Main window với CustomTkinter UI hiện đại"""
    def __init__(self, usecase):
        super().__init__()
        self.usecase = usecase
        self.title("Hệ thống Quản lý Nhân sự Đan Viện An Phước")
        self.geometry("1400x800")
        self.configure(fg_color="#f0f2f5")

        # Cấu hình grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.setup_layout()
        self.show_list_view()

    def setup_layout(self):
        # Sidebar
        self.sidebar = ctk.CTkFrame(
            self,
            fg_color=COLORS["primary"],
            width=240,
            corner_radius=0
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(3, weight=1)

        # Logo/Title
        ctk.CTkLabel(
            self.sidebar,
            text=" AN PHƯỚC MS",
            font=("Segoe UI", 18, "bold"),
            text_color="white"
        ).grid(row=0, column=0, pady=(30, 40), padx=20)

        # Menu items
        SidebarItem(
            self.sidebar,
            text="Danh sách nhân sự",
            icon=" ",
            command=self.show_list_view
        ).grid(row=1, column=0, sticky="ew", padx=15, pady=5)

        SidebarItem(
            self.sidebar,
            text="Thêm nhân sự mới",
            icon="",
            command=self.show_add_view
        ).grid(row=2, column=0, sticky="ew", padx=15, pady=5)

        # Theme switcher at bottom
        theme_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        theme_frame.grid(row=4, column=0, sticky="ew", padx=15, pady=20)

        ctk.CTkLabel(
            theme_frame,
            text="Giao diện:",
            font=("Segoe UI", 11),
            text_color="white"
        ).pack(side="left")

        self.theme_switch = ctk.CTkSwitch(
            theme_frame,
            text="Dark",
            command=self.toggle_theme,
            font=("Segoe UI", 11)
        )
        self.theme_switch.pack(side="right")

        # Main container
        self.container = ctk.CTkFrame(self, fg_color="#f0f2f5", corner_radius=0)
        self.container.grid(row=0, column=1, sticky="nsew")

    def toggle_theme(self):
        mode = "dark" if self.theme_switch.get() else "light"
        ctk.set_appearance_mode(mode)

    def clear_container(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    def show_list_view(self):
        self.clear_container()

        # Header
        header = ctk.CTkFrame(self.container, fg_color="transparent", height=60)
        header.pack(fill="x", padx=25, pady=(20, 10))
        header.pack_propagate(False)

        ctk.CTkLabel(
            header,
            text="Danh sách Nhân sự",
            font=("Segoe UI", 24, "bold"),
            text_color=COLORS["primary"]
        ).pack(side="left")

        # Search và Refresh
        ctk.CTkButton(
            header,
            text=" Làm mới",
            command=self.refresh_table,
            font=("Segoe UI", 12),
            width=100,
            height=35,
            corner_radius=8,
            fg_color=COLORS["secondary"]
        ).pack(side="right", padx=5)

        # Content area
        content = ctk.CTkFrame(self.container, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=25, pady=10)

        # Left: Table
        left_frame = ctk.CTkFrame(content, fg_color="white", corner_radius=12)
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 15))

        # Table header
        cols = ["ID", "Tên Thánh", "Tên", "Chức vụ", "Ngày Sinh", "Thỉnh Sinh", "Khấn Tạm", "Khấn Trọn"]

        # Custom table với CTkScrollableFrame
        from CTkTable import CTkTable

        table_frame = ctk.CTkScrollableFrame(left_frame, fg_color="white")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Header row
        col_widths = [50, 120, 150, 100, 100, 100, 100, 100]
        header_row = ctk.CTkFrame(table_frame, fg_color=COLORS["primary"], height=40)
        header_row.pack(fill="x")
        for i, col in enumerate(cols):
            ctk.CTkLabel(
                header_row,
                text=col,
                font=("Segoe UI", 11, "bold"),
                text_color="white",
                width=col_widths[i]
            ).pack(side="left", padx=5)

        self.table_rows = []
        self.refresh_table_widget(table_frame)

        # Right: Detail panel
        self.right_frame = ctk.CTkFrame(content, fg_color="white", width=300, corner_radius=12)
        self.right_frame.pack(side="right", fill="y")
        self.right_frame.pack_propagate(False)

        self.show_empty_detail()

    def refresh_table_widget(self, parent):
        self.all_data = self.usecase.get_list()

        for row_frame in self.table_rows:
            row_frame.destroy()
        self.table_rows = []

        for ns in self.all_data:
            # Xác định màu dựa trên chức vụ
            text_color = "black"
            if ns.chuc_vu == "Viện phó":
                text_color = "#e74c3c"  # Đỏ
            elif ns.chuc_vu == "Viện phụ":
                text_color = "#d4af37"  # Vàng

            row_frame = ctk.CTkFrame(parent, fg_color="#f8f9fa", height=45, corner_radius=6)
            row_frame.pack(fill="x", pady=2)
            row_frame.pack_propagate(False)
            row_frame.bind("<Button-1>", lambda e, n=ns: self.show_detail(n))

            values = [
                str(ns.id),
                ns.ten_thanh,
                ns.ten,
                ns.chuc_vu,
                format_date_from_db(ns.ngay_sinh),
                format_date_from_db(ns.ngay_thinh_sinh),
                format_date_from_db(ns.khan_tam),
                format_date_from_db(ns.khan_tron)
            ]

            col_widths = [50, 120, 150, 100, 100, 100, 100, 100]
            for i, val in enumerate(values):
                display_val = val if val else "—"
                lbl = ctk.CTkLabel(
                    row_frame,
                    text=display_val,
                    font=("Segoe UI", 11),
                    text_color=text_color if i == 3 else "black",
                    width=col_widths[i]
                )
                lbl.pack(side="left", padx=5)
                lbl.bind("<Button-1>", lambda e, n=ns: self.show_detail(n))

            self.table_rows.append(row_frame)

    def show_empty_detail(self):
        for widget in self.right_frame.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            self.right_frame,
            text="Chọn một nhân sự\ndể xem chi tiết",
            font=("Segoe UI", 14),
            text_color="#95a5a6"
        ).pack(expand=True)

    def show_detail(self, ns):
        for widget in self.right_frame.winfo_children():
            widget.destroy()

        # Photo
        photo_frame = ctk.CTkFrame(
            self.right_frame,
            fg_color="#ecf0f1",
            width=180,
            height=220,
            corner_radius=10
        )
        photo_frame.pack(pady=(25, 15))
        photo_frame.pack_propagate(False)

        img_path = os.path.join(get_resource_path("assets/images"), ns.hinh_anh) if ns.hinh_anh else None
        if img_path and os.path.exists(img_path):
            img = Image.open(img_path).resize((180, 220), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            lbl_photo = ctk.CTkLabel(photo_frame, image=photo, text="")
            lbl_photo.image = photo
            lbl_photo.pack(fill="both", expand=True)
        else:
            ctk.CTkLabel(
                photo_frame,
                text="Không có ảnh",
                font=("Segoe UI", 14),
                text_color="#95a5a6"
            ).pack(expand=True)

        # Name
        ctk.CTkLabel(
            self.right_frame,
            text=f"{ns.ten_thanh} {ns.ten}",
            font=("Segoe UI", 16, "bold"),
            text_color=COLORS["primary"]
        ).pack(pady=(10, 20))

        # Info
        info_frame = ctk.CTkFrame(self.right_frame, fg_color="transparent")
        info_frame.pack(fill="x", padx=20)

        info_items = [
            ("Chức vụ:", ns.chuc_vu),
            ("Ngày sinh:", format_date_from_db(ns.ngay_sinh)),
            ("Thỉnh sinh:", format_date_from_db(ns.ngay_thinh_sinh)),
            ("Khấn tạm:", format_date_from_db(ns.khan_tam)),
            ("Khấn trọn:", format_date_from_db(ns.khan_tron))
        ]

        for label, value in info_items:
            row = ctk.CTkFrame(info_frame, fg_color="transparent")
            row.pack(fill="x", pady=4)
            ctk.CTkLabel(row, text=label, font=("Segoe UI", 11), text_color="#7f8c8d", width=90).pack(side="left")
            ctk.CTkLabel(row, text=value or "—", font=("Segoe UI", 11, "bold"), text_color=COLORS["secondary"]).pack(side="left")

        # Buttons
        btn_frame = ctk.CTkFrame(self.right_frame, fg_color="transparent")
        btn_frame.pack(pady=(30, 20))

        ctk.CTkButton(
            btn_frame,
            text="Sửa",
            command=lambda: self.show_edit_view(ns),
            font=("Segoe UI", 12, "bold"),
            width=100,
            height=40,
            corner_radius=8,
            fg_color="#f39c12",
            hover_color="#e67e22"
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            btn_frame,
            text="Xóa",
            command=lambda: self.confirm_delete(ns.id),
            font=("Segoe UI", 12, "bold"),
            width=100,
            height=40,
            corner_radius=8,
            fg_color=COLORS["danger"],
            hover_color="#c0392b"
        ).pack(side="left", padx=5)

    def refresh_table(self):
        # Refresh và giữ nguyên view
        for widget in self.container.winfo_children():
            if isinstance(widget, ctk.CTkFrame) and widget != self.sidebar:
                for child in widget.winfo_children():
                    if isinstance(child, ctk.CTkFrame):
                        for sub in child.winfo_children():
                            if isinstance(sub, ctk.CTkScrollableFrame):
                                self.refresh_table_widget(sub)
                                return

    def on_item_selected(self, _event):
        pass  # Không dùng nữa

    def show_add_view(self):
        self.clear_container()

        # Header
        header = ctk.CTkFrame(self.container, fg_color="transparent", height=60)
        header.pack(fill="x", padx=25, pady=(20, 10))
        header.pack_propagate(False)

        ctk.CTkButton(
            header,
            text="Quay lại",
            command=self.show_list_view,
            font=("Segoe UI", 12),
            width=100,
            height=35,
            corner_radius=8,
            fg_color=COLORS["secondary"]
        ).pack(side="left")

        # Form
        form = NhanSuForm(self.container, self.save_data)
        form.pack(fill="both", expand=True, padx=25, pady=10)

    def show_edit_view(self, ns):
        self.clear_container()

        # Header
        header = ctk.CTkFrame(self.container, fg_color="transparent", height=60)
        header.pack(fill="x", padx=25, pady=(20, 10))
        header.pack_propagate(False)

        ctk.CTkButton(
            header,
            text="Quay lại",
            command=self.show_list_view,
            font=("Segoe UI", 12),
            width=100,
            height=35,
            corner_radius=8,
            fg_color=COLORS["secondary"]
        ).pack(side="left")

        # Form
        form = NhanSuForm(self.container, lambda d, i: self.update_data(ns, d, i), current_ns=ns)
        form.pack(fill="both", expand=True, padx=25, pady=10)

    def save_data(self, data, img_path):
        try:
            new_ns = NhanSu(
                ten_thanh=data["Tên Thánh:"],
                ten=data["Họ và Tên:"],
                ngay_sinh=format_date_to_db(data["Ngày sinh:"]),
                ngay_thinh_sinh=format_date_to_db(data["Ngày thỉnh sinh:"]),
                khan_tam=format_date_to_db(data["Khấn tạm:"]),
                khan_tron=format_date_to_db(data["Khấn trọn:"]),
                chuc_vu=data["Chức vụ:"]
            )
            self.usecase.add_nhan_su(new_ns, img_path)
            CTkMessagebox(title="Thành công", message="Đã thêm nhân sự mới!")
            self.show_list_view()
        except Exception as e:
            CTkMessagebox(title="Lỗi", message=str(e), icon="cancel")

    def update_data(self, ns, data, img_path):
        try:
            ns.ten_thanh = data["Tên Thánh:"]
            ns.ten, ns.chuc_vu = data["Họ và Tên:"], data["Chức vụ:"]
            ns.ngay_sinh = format_date_to_db(data["Ngày sinh:"])
            ns.ngay_thinh_sinh = format_date_to_db(data["Ngày thỉnh sinh:"])
            ns.khan_tam = format_date_to_db(data["Khấn tạm:"])
            ns.khan_tron = format_date_to_db(data["Khấn trọn:"])
            self.usecase.update_nhan_su(ns, img_path)
            CTkMessagebox(title="Thành công", message="Đã cập nhật thông tin!")
            self.show_list_view()
        except Exception as e:
            CTkMessagebox(title="Lỗi", message=str(e), icon="cancel")

    def confirm_delete(self, ns_id):
        msg = CTkMessagebox(
            title="Xác nhận xóa",
            message="Bạn có chắc chắn muốn xóa nhân sự này?",
            icon="warning",
            option_1="Hủy",
            option_2="Xóa"
        )
        if msg.get() == "Xóa":
            self.usecase.delete_nhan_su(ns_id)
            self.show_list_view()
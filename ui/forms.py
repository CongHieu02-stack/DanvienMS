import customtkinter as ctk
from tkinter import filedialog
from PIL import Image, ImageTk
import os
from datetime import datetime
from config import CHUC_VU_LIST, COLORS
from utils import get_resource_path, format_date_from_db


class NhanSuForm(ctk.CTkFrame):
    """Form nhập nhân sự với UI hiện đại"""
    def __init__(self, master, on_save_callback, current_ns=None):
        super().__init__(master, fg_color="transparent")
        self.on_save = on_save_callback
        self.current_ns = current_ns
        self.temp_img_path = current_ns.hinh_anh if current_ns else None
        self.entries = {}
        self.setup_form()
        if self.current_ns:
            self.fill_data()

    def setup_form(self):
        # Container chính
        main_container = ctk.CTkFrame(self, fg_color="white", corner_radius=16)
        main_container.pack(fill="both", expand=True, padx=20, pady=20)

        # Title
        title_text = "CẬP NHẬT NHÂN SỰ" if self.current_ns else "THÊM NHÂN SỰ MỚI"
        ctk.CTkLabel(
            main_container,
            text=title_text,
            font=("Segoe UI", 20, "bold"),
            text_color=COLORS["primary"]
        ).pack(pady=(20, 20))

        # Content frame
        content_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=30)

        # Left: Form fields
        left_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        left_frame.pack(side="left", fill="both", expand=True)

        # CTkTabview for Tabbed Layout
        self.tabview = ctk.CTkTabview(left_frame, corner_radius=12)
        self.tabview.pack(fill="both", expand=True)
        
        self.tabview.add("Thông tin cơ bản")
        self.tabview.add("Tiến trình Tu trì")
        
        tab_basic = self.tabview.tab("Thông tin cơ bản")
        tab_progress = self.tabview.tab("Tiến trình Tu trì")

        # Define fields per tab
        basic_fields = [
            ("Tên Thánh:", "ten_thanh", "VD: Gioan Baotixita"),
            ("Họ và Tên:", "ten", "VD: Nguyễn Văn A"),
            ("Ngày sinh:", "ngay_sinh", "DD-MM-YYYY"),
            ("Chức vụ:", "chuc_vu", None)
        ]

        progress_fields = [
            ("Ngày thỉnh sinh:", "ngay_thinh_sinh", "DD-MM-YYYY"),
            ("Ngày tập sinh:", "ngay_tap_sinh", "DD-MM-YYYY"),
            ("Khấn tạm:", "ngay_khan_tam", "DD-MM-YYYY"),
            ("Khấn trọng:", "ngay_khan_trong", "DD-MM-YYYY"),
            ("Ngày chức năm:", "ngay_chuc_nam", "DD-MM-YYYY"),
            ("Ngày phó tế:", "ngay_pho_te", "DD-MM-YYYY"),
            ("Ngày linh mục:", "ngay_linh_muc", "DD-MM-YYYY")
        ]

        # Create fields helper
        def create_fields(fields_list, container):
            date_fields_list = ["ngay_sinh", "ngay_thinh_sinh", "ngay_tap_sinh", 
                                "ngay_khan_tam", "ngay_khan_trong", "ngay_chuc_nam", 
                                "ngay_pho_te", "ngay_linh_muc"]
            
            for label, key, placeholder in fields_list:
                row_frame = ctk.CTkFrame(container, fg_color="transparent")
                row_frame.pack(fill="x", pady=6)

                ctk.CTkLabel(
                    row_frame,
                    text=label,
                    font=("Segoe UI", 12),
                    text_color=COLORS["secondary"],
                    width=120,
                    anchor="w"
                ).pack(side="left")

                if key == "chuc_vu":
                    ent = ctk.CTkOptionMenu(
                        row_frame,
                        values=CHUC_VU_LIST,
                        font=("Segoe UI", 12),
                        dropdown_font=("Segoe UI", 11),
                        width=280,
                        height=32,
                        corner_radius=8
                    )
                    ent.pack(side="left", padx=(10, 0))
                    self.entries[label] = ent
                elif key in date_fields_list:
                    ent = self.create_date_picker(row_frame, label)
                else:
                    ent = ctk.CTkEntry(
                        row_frame,
                        placeholder_text=placeholder or "",
                        font=("Segoe UI", 12),
                        width=280,
                        height=32,
                        corner_radius=8,
                        border_color="#e0e0e0"
                    )
                    ent.pack(side="left", padx=(10, 0))
                    self.entries[label] = ent

        create_fields(basic_fields, tab_basic)
        create_fields(progress_fields, tab_progress)

        # Right: Image
        right_frame = ctk.CTkFrame(content_frame, fg_color="#f5f6fa", width=200, corner_radius=12)
        right_frame.pack(side="right", fill="y", padx=(30, 0))
        right_frame.pack_propagate(False)

        self.img_label = ctk.CTkLabel(
            right_frame,
            text="📷\nChưa có ảnh",
            font=("Segoe UI", 14),
            text_color="#95a5a6",
            fg_color="transparent",
            width=180,
            height=220
        )
        self.img_label.pack(pady=(20, 10))

        ctk.CTkButton(
            right_frame,
            text="Chọn ảnh",
            command=self.pick_image,
            font=("Segoe UI", 11),
            width=120,
            height=32,
            corner_radius=8,
            fg_color=COLORS["secondary"],
            hover_color=COLORS["primary"]
        ).pack(pady=(0, 20))

        # Save button
        btn_color = COLORS["accent"] if not self.current_ns else "#f39c12"
        btn_text = "💾 LƯU MỚI" if not self.current_ns else "🔄 CẬP NHẬT"

        ctk.CTkButton(
            main_container,
            text=btn_text,
            command=self.handle_save,
            font=("Segoe UI", 14, "bold"),
            width=200,
            height=45,
            corner_radius=10,
            fg_color=btn_color,
            hover_color=COLORS["primary"]
        ).pack(pady=(20, 20))

    def pick_image(self):
        path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif *.bmp")]
        )
        if path:
            self.temp_img_path = path
            img = Image.open(path).resize((180, 220), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self.img_label.configure(image=photo, text="")
            self.img_label.image = photo

    def fill_data(self):
        ns = self.current_ns
        self.entries["Tên Thánh:"].insert(0, ns.ten_thanh)
        self.entries["Họ và Tên:"].insert(0, ns.ten)
        self.entries["Chức vụ:"].set(ns.chuc_vu)

        date_fields = {
            "Ngày sinh:": ns.ngay_sinh,
            "Ngày thỉnh sinh:": ns.ngay_thinh_sinh,
            "Ngày tập sinh:": ns.ngay_tap_sinh,
            "Khấn tạm:": ns.ngay_khan_tam,
            "Khấn trọng:": ns.ngay_khan_trong,
            "Ngày chức năm:": ns.ngay_chuc_nam,
            "Ngày phó tế:": ns.ngay_pho_te,
            "Ngày linh mục:": ns.ngay_linh_muc
        }

        for label, value in date_fields.items():
            if value and label in self.entries:
                self.entries[label].delete(0, "end")
                self.entries[label].insert(0, format_date_from_db(value))

        if ns.hinh_anh:
            path = os.path.join(get_resource_path("assets/images"), ns.hinh_anh)
            if os.path.exists(path):
                img = Image.open(path).resize((180, 220), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.img_label.configure(image=photo, text="")
                self.img_label.image = photo

    def create_date_picker(self, parent, label):
        """Tạo widget date picker với entry và nút calendar"""
        import calendar

        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(side="left", padx=(10, 0))

        # Entry hiển thị ngày
        entry = ctk.CTkEntry(
            frame,
            placeholder_text="DD-MM-YYYY",
            font=("Segoe UI", 12),
            width=220,
            height=35,
            corner_radius=8,
            border_color="#e0e0e0"
        )
        entry.pack(side="left")

        # Nút mở calendar
        def open_calendar():
            # Lấy ngày hiện tại từ entry hoặc dùng ngày hiện tại
            current = entry.get()
            try:
                if current and "-" in current:
                    day, month, year = map(int, current.split("-"))
                elif current and "/" in current:
                    day, month, year = map(int, current.split("/"))
                else:
                    now = datetime.now()
                    day, month, year = now.day, now.month, now.year
            except:
                now = datetime.now()
                day, month, year = now.day, now.month, now.year

            # Tạo popup calendar
            popup = ctk.CTkToplevel(self)
            popup.title("Chọn ngày")
            popup.geometry("320x350")
            popup.resizable(False, False)
            popup.transient(self)
            popup.grab_set()

            # Tiêu đề
            ctk.CTkLabel(
                popup,
                text=f"{label.replace(':', '')}",
                font=("Segoe UI", 14, "bold"),
                text_color=COLORS["primary"]
            ).pack(pady=(15, 10))

            # Frame chứa calendar
            cal_frame = ctk.CTkFrame(popup, fg_color="transparent")
            cal_frame.pack(pady=5)

            # Tháng và năm selector
            nav_frame = ctk.CTkFrame(cal_frame, fg_color="transparent")
            nav_frame.pack(fill="x", pady=5)

            month_var = ctk.StringVar(value=f"{month:02d}")
            year_var = ctk.StringVar(value=str(year))

            months = [f"{i:02d}" for i in range(1, 13)]
            years = [str(y) for y in range(1950, 2031)]

            ctk.CTkOptionMenu(
                nav_frame,
                values=months,
                variable=month_var,
                width=70,
                font=("Segoe UI", 11)
            ).pack(side="left", padx=5)

            ctk.CTkOptionMenu(
                nav_frame,
                values=years,
                variable=year_var,
                width=80,
                font=("Segoe UI", 11)
            ).pack(side="left", padx=5)

            # Frame chứa các ngày
            days_frame = ctk.CTkFrame(cal_frame, fg_color="transparent")
            days_frame.pack(pady=10)

            # Header thứ
            weekdays = ["CN", "T2", "T3", "T4", "T5", "T6", "T7"]
            for i, wd in enumerate(weekdays):
                ctk.CTkLabel(
                    days_frame,
                    text=wd,
                    font=("Segoe UI", 10, "bold"),
                    width=35,
                    text_color=COLORS["secondary"]
                ).grid(row=0, column=i, padx=2, pady=2)

            def update_calendar():
                # Xóa các nút cũ (giữ lại 7 header labels)
                for widget in days_frame.winfo_children()[7:]:
                    widget.destroy()

                m = int(month_var.get())
                y = int(year_var.get())

                # Tính ngày đầu tháng là thứ mấy
                first_weekday, days_in_month = calendar.monthrange(y, m)

                # Tạo các nút ngày
                row = 1
                col = first_weekday
                current_sel = int(selected_day.get()) if selected_day.get().isdigit() else day

                for d in range(1, days_in_month + 1):
                    def make_callback(d=d, m=m, y=y):
                        def callback():
                            entry.delete(0, "end")
                            entry.insert(0, f"{d:02d}-{m:02d}-{y}")
                            popup.destroy()
                        return callback

                    is_selected = (d == current_sel)
                    btn = ctk.CTkButton(
                        days_frame,
                        text=str(d),
                        width=35,
                        height=30,
                        font=("Segoe UI", 10),
                        corner_radius=4,
                        fg_color=COLORS["accent"] if is_selected else "#e8e8e8",
                        text_color="white" if is_selected else "black",
                        hover_color=COLORS["primary"],
                        command=make_callback()
                    )
                    btn.grid(row=row, column=col, padx=2, pady=2)

                    col += 1
                    if col > 6:
                        col = 0
                        row += 1

            selected_day = ctk.StringVar(value=str(day))

            # Nút cập nhật calendar
            ctk.CTkButton(
                cal_frame,
                text="Xem lịch",
                command=update_calendar,
                width=80,
                height=28,
                font=("Segoe UI", 10),
                fg_color=COLORS["secondary"]
            ).pack(pady=8)

            update_calendar()

            # Nút đóng
            ctk.CTkButton(
                popup,
                text="Đóng",
                command=popup.destroy,
                width=100,
                fg_color=COLORS["secondary"],
                hover_color=COLORS["primary"]
            ).pack(pady=10)

        calendar_btn = ctk.CTkButton(
            frame,
            text="📅",
            width=50,
            height=35,
            corner_radius=8,
            font=("Segoe UI", 14),
            fg_color=COLORS["secondary"],
            hover_color=COLORS["primary"],
            command=open_calendar
        )
        calendar_btn.pack(side="left", padx=(5, 0))

        self.entries[label] = entry
        return entry

    def handle_save(self):
        data = {k: v.get() for k, v in self.entries.items()}
        self.on_save(data, self.temp_img_path)
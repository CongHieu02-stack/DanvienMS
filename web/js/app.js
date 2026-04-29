/**
 * An Phước MS - Vue 3 Composition API
 * Desktop Web App with Eel Bridge to Python Backend
 */
const { createApp, ref, computed, onMounted } = Vue;

createApp({
    setup() {
        // ==================== STATE ====================
        const currentView = ref('list');
        const isDark = ref(false);
        const isLoading = ref(false);
        const isSaving = ref(false);
        const searchQuery = ref('');
        const searchTimeout = ref(null);
        const chucVuFilter = ref('');
        const nhanSuList = ref([]);
        const selectedNhanSu = ref(null);
        const isEditing = ref(false);
        const editingId = ref(null);
        const imagePreview = ref('');
        const imageBase64 = ref('');

        const chucVuList = [
            "Viện phụ",
            "Viện phó",
            "Linh mục",
            "Đan sĩ",
            "Thỉnh sinh",
            "Tập sinh"
        ];

        // Thứ tự chức vụ từ cao đến thấp để sắp xếp
        const chucVuOrder = {
            "Viện phụ": 1,
            "Viện phó": 2,
            "Linh mục": 3,
            "Đan sĩ": 4,
            "Thỉnh sinh": 5,
            "Tập sinh": 6
        };

        const formData = ref({
            ten_thanh: '',
            ho: '',
            ten: '',
            chuc_vu: '',
            ngay_sinh: '',
            ngay_thinh_sinh: '',
            khan_tam: '',
            khan_tron: ''
        });

        // ==================== COMPUTED ====================
        // Tháng hiện tại
        const currentMonth = computed(() => {
            return new Date().getMonth() + 1;
        });

        // Danh sách sinh nhật trong tháng
        const birthdayList = computed(() => {
            const month = currentMonth.value;
            return nhanSuList.value.filter(ns => {
                if (!ns.ngay_sinh) return false;
                const dateParts = ns.ngay_sinh.split('-');
                if (dateParts.length !== 3) return false;
                const birthMonth = parseInt(dateParts[1]);
                return birthMonth === month;
            });
        });

        // Hàm bỏ dấu tiếng Việt để tìm kiếm
        const removeDiacritics = (str) => {
            if (!str) return '';
            return str.normalize('NFD')
                .replace(/[\u0300-\u036f]/g, '')
                .replace(/đ/g, 'd')
                .replace(/Đ/g, 'D')
                .toLowerCase();
        };

        const filteredNhanSuList = computed(() => {
            let result = [...nhanSuList.value];
            const searchTerm = removeDiacritics(searchQuery.value.trim());
            if (searchTerm) {
                result = result.filter(ns =>
                    (ns.ten && removeDiacritics(ns.ten).includes(searchTerm)) ||
                    (ns.ho && removeDiacritics(ns.ho).includes(searchTerm)) ||
                    (ns.ten_thanh && removeDiacritics(ns.ten_thanh).includes(searchTerm))
                );
            }
            if (chucVuFilter.value) {
                result = result.filter(ns => ns.chuc_vu === chucVuFilter.value);
            }
            // Sắp xếp theo chức vụ từ cao đến thấp
            result.sort((a, b) => {
                const orderA = chucVuOrder[a.chuc_vu] || 999;
                const orderB = chucVuOrder[b.chuc_vu] || 999;
                return orderA - orderB;
            });
            return result;
        });

        const countByChucVu = (chucVu) => {
            return nhanSuList.value.filter(ns => ns.chuc_vu === chucVu).length;
        };

        /**
         * Text color class cho chức vụ trong thống kê
         */
        const getChucVuTextClass = (chucVu) => {
            const normalized = (chucVu || '').trim();
            const classes = {
                'Viện phụ': 'text-red-600',
                'Viện phó': 'text-rose-600',
                'Linh mục': 'text-amber-600',
                'Đan sĩ': 'text-emerald-600',
                'Thỉnh sinh': 'text-blue-600',
                'Tập sinh': 'text-purple-600'
            };
            return classes[normalized] || 'text-slate-600';
        };

        // ==================== METHODS ====================

        /**
         * Lấy danh sách nhân sự từ Python Backend
         * Đây là ví dụ mẫu: Frontend (Vue) gọi Backend (Python) qua Eel
         */
        const fetchNhanSuList = async () => {
            isLoading.value = true;
            try {
                // Kiểm tra cache trước
                const cachedData = localStorage.getItem('nhanSuList');
                const cachedTime = localStorage.getItem('nhanSuListTime');
                const now = Date.now();
                const CACHE_DURATION = 5 * 60 * 1000; // 5 phút

                // Nếu cache còn hiệu quả (< 5 phút), load từ cache trước
                if (cachedData && cachedTime && (now - parseInt(cachedTime)) < CACHE_DURATION) {
                    nhanSuList.value = JSON.parse(cachedData);
                    console.log('Đã load từ cache', nhanSuList.value.length, 'nhân sự');
                    isLoading.value = false;
                }

                // Gọi Python function qua Eel bridge để lấy dữ liệu mới nhất
                const result = await eel.get_nhan_su_list(searchQuery.value.trim())();

                if (result.success) {
                    nhanSuList.value = result.data;
                    // Lưu vào cache
                    localStorage.setItem('nhanSuList', JSON.stringify(result.data));
                    localStorage.setItem('nhanSuListTime', now.toString());
                    console.log('Đã load từ backend', result.data.length, 'nhân sự');
                } else {
                    console.error('Lỗi:', result.error);
                    alert('Lỗi: ' + result.error);
                }
            } catch (error) {
                console.error('Lỗi kết nối:', error);
                // Nếu lỗi, thử load từ cache
                const cachedData = localStorage.getItem('nhanSuList');
                if (cachedData) {
                    nhanSuList.value = JSON.parse(cachedData);
                    console.log('Đã load từ cache do lỗi kết nối');
                    alert('Không thể kết nối đến backend, đang dùng dữ liệu cache');
                } else {
                    alert('Không thể kết nối đến backend và không có dữ liệu cache');
                }
            } finally {
                isLoading.value = false;
            }
        };

        /**
         * Lưu nhân sự (thêm hoặc cập nhật)
         */
        const saveNhanSu = async () => {
            // Validate bắt buộc nhập
            if (!formData.value.ten_thanh.trim()) {
                alert('Vui lòng nhập Tên Thánh!');
                return;
            }
            if (!formData.value.ho.trim()) {
                alert('Vui lòng nhập Tên họ đệm!');
                return;
            }
            if (!formData.value.ten.trim()) {
                alert('Vui lòng nhập Tên!');
                return;
            }
            if (!formData.value.ngay_sinh.trim()) {
                alert('Vui lòng nhập Ngày sinh!');
                return;
            }

            // Validate ngày logic
            if (!validateDateLogic()) return;

            isSaving.value = true;

            // Xử lý ảnh nếu có upload mới
            if (imageBase64.value) {
                try {
                    const filename = `nhan_su_${Date.now()}.jpg`;
                    const result = await eel.save_image_base64(imageBase64.value, filename)();
                    if (result.success) {
                        formData.value.temp_img_path = result.path;
                    }
                } catch (error) {
                    console.error('Lỗi lưu ảnh:', error);
                }
            }
            try {
                let result;

                if (isEditing.value) {
                    // Gọi Python update
                    result = await eel.update_nhan_su(editingId.value, formData.value)();
                } else {
                    // Gọi Python add
                    result = await eel.add_nhan_su(formData.value)();
                }

                if (result.success) {
                    alert(result.message);
                    resetForm();
                    currentView.value = 'list';
                    await fetchNhanSuList();
                } else {
                    alert('Lỗi: ' + result.error);
                }
            } catch (error) {
                console.error('Lỗi:', error);
                alert('Có lỗi xảy ra');
            } finally {
                isSaving.value = false;
            }
        };

        /**
         * Xóa nhân sự
         */
        const confirmDelete = async (ns) => {
            if (!confirm(`Bạn có chắc muốn xóa ${ns.ten_thanh} ${ns.ten}?`)) {
                return;
            }

            try {
                const result = await eel.delete_nhan_su(ns.id)();
                if (result.success) {
                    alert(result.message);
                    await fetchNhanSuList();
                } else {
                    alert('Lỗi: ' + result.error);
                }
            } catch (error) {
                console.error('Lỗi:', error);
                alert('Có lỗi xảy ra');
            }
        };

        /**
         * Chỉnh sửa nhân sự
         */
        const editNhanSu = (ns) => {
            isEditing.value = true;
            editingId.value = ns.id;
            formData.value = {
                ten_thanh: ns.ten_thanh,
                ho: ns.ho,
                ten: ns.ten,
                chuc_vu: ns.chuc_vu,
                ngay_sinh: ns.ngay_sinh,
                ngay_thinh_sinh: ns.ngay_thinh_sinh,
                khan_tam: ns.khan_tam,
                khan_tron: ns.khan_tron,
                temp_img_path: ns.hinh_anh
            };
            imagePreview.value = ns.hinh_anh ? `assets/images/${ns.hinh_anh}` : '';
            imageBase64.value = '';
            currentView.value = 'add';
        };

        /**
         * Xem chi tiết
         */
        const viewDetail = (ns) => {
            selectedNhanSu.value = ns;
        };

        /**
         * In báo cáo nhân sự
         */
        const printNhanSu = (ns) => {
            const printWindow = window.open('', '_blank');
            const printContent = `
                <!DOCTYPE html>
                <html>
                <head>
                    <title>Báo Cáo Nhân Sự - ${ns.ten_thanh} ${ns.ho} ${ns.ten}</title>
                    <style>
                        body { font-family: 'Segoe UI', sans-serif; padding: 40px; }
                        .header { text-align: center; margin-bottom: 30px; border-bottom: 2px solid #333; padding-bottom: 20px; }
                        .header h1 { margin: 0; color: #1e3a8a; }
                        .header p { margin: 5px 0; color: #666; }
                        .info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin: 30px 0; }
                        .info-item { margin-bottom: 15px; }
                        .label { font-weight: bold; color: #333; }
                        .value { color: #666; margin-top: 5px; }
                        .photo { float: right; width: 150px; height: 150px; object-fit: cover; border: 2px solid #ddd; border-radius: 8px; }
                        .footer { margin-top: 40px; text-align: center; color: #999; font-size: 12px; }
                    </style>
                </head>
                <body>
                    <div class="header">
                        <h1>ĐAN VIỆN AN PHƯỚC</h1>
                        <p>Hệ thống Quản lý Nhân sự</p>
                        <p>Báo Cáo Thông Tin Nhân Sự</p>
                    </div>
                    ${ns.hinh_anh && ns.hinh_anh !== 'default.png' ? `<img src="assets/images/${ns.hinh_anh}" class="photo">` : ''}
                    <div class="info-grid">
                        <div class="info-item">
                            <div class="label">Tên Thánh</div>
                            <div class="value">${ns.ten_thanh || '—'}</div>
                        </div>
                        <div class="info-item">
                            <div class="label">Tên Họ Đệm</div>
                            <div class="value">${ns.ho || '—'}</div>
                        </div>
                        <div class="info-item">
                            <div class="label">Tên</div>
                            <div class="value">${ns.ten || '—'}</div>
                        </div>
                        <div class="info-item">
                            <div class="label">Chức Vụ</div>
                            <div class="value">${ns.chuc_vu || '—'}</div>
                        </div>
                        <div class="info-item">
                            <div class="label">Ngày Sinh</div>
                            <div class="value">${ns.ngay_sinh || '—'}</div>
                        </div>
                        <div class="info-item">
                            <div class="label">Ngày Thỉnh Sinh</div>
                            <div class="value">${ns.ngay_thinh_sinh || '—'}</div>
                        </div>
                        <div class="info-item">
                            <div class="label">Ngày Khấn Tạm</div>
                            <div class="value">${ns.khan_tam || '—'}</div>
                        </div>
                        <div class="info-item">
                            <div class="label">Ngày Khấn Trọn</div>
                            <div class="value">${ns.khan_tron || '—'}</div>
                        </div>
                    </div>
                    <div class="footer">
                        <p>Ngày in: ${new Date().toLocaleDateString('vi-VN')}</p>
                        <p>Đan Viện An Phước - Hệ thống Quản lý Nhân sự</p>
                    </div>
                </body>
                </html>
            `;
            printWindow.document.write(printContent);
            printWindow.document.close();
            printWindow.print();
        };

        /**
         * Xử lý upload ảnh
         */
        const handleImageUpload = (event) => {
            const file = event.target.files[0];
            if (!file) return;

            const reader = new FileReader();
            reader.onload = (e) => {
                imagePreview.value = e.target.result;
                imageBase64.value = e.target.result;
            };
            reader.readAsDataURL(file);
        };

        /**
         * Parse date từ DD-MM-YYYY sang Date object
         */
        const parseDateDMY = (dateStr) => {
            if (!dateStr) return null;
            const parts = dateStr.split('-');
            if (parts.length !== 3) return null;
            return new Date(parseInt(parts[2]), parseInt(parts[1]) - 1, parseInt(parts[0]));
        };

        /**
         * Lấy ngày sinh nhật từ chuỗi ngày DD-MM-YYYY
         */
        const getBirthdayDay = (dateStr) => {
            if (!dateStr) return '';
            const parts = dateStr.split('-');
            if (parts.length !== 3) return '';
            return parts[0]; // Trả về ngày
        };

        /**
         * Validate logic ngày: Sinh < Thỉnh < Tạm < Trọn
         */
        const validateDateLogic = () => {
            const ngaySinh = parseDateDMY(formData.value.ngay_sinh);
            const ngayThinhSinh = parseDateDMY(formData.value.ngay_thinh_sinh);
            const khanTam = parseDateDMY(formData.value.khan_tam);
            const khanTron = parseDateDMY(formData.value.khan_tron);

            if (ngayThinhSinh && ngaySinh && ngayThinhSinh <= ngaySinh) {
                alert('Ngày thỉnh sinh phải sau ngày sinh!');
                return false;
            }
            if (khanTam && ngayThinhSinh && khanTam <= ngayThinhSinh) {
                alert('Ngày khấn tạm phải sau ngày thỉnh sinh!');
                return false;
            }
            if (khanTron && khanTam && khanTron <= khanTam) {
                alert('Ngày khấn trọn phải sau ngày khấn tạm!');
                return false;
            }
            if (khanTron && !khanTam) {
                alert('Phải có ngày khấn tạm trước khi khấn trọn!');
                return false;
            }
            return true;
        };

        /**
         * Format text: tự động in hoa chữ cái đầu mỗi từ
         */
        const formatProperCase = (str) => {
            if (!str) return str;
            return str.toLowerCase().split(' ').map(word =>
                word.charAt(0).toUpperCase() + word.slice(1)
            ).join(' ');
        };

        /**
         * Format ngày: tự động thêm dấu - (DD-MM-YYYY)
         */
        const formatDate = (str) => {
            if (!str) return str;
            // Chỉ giữ lại số
            const digits = str.replace(/\D/g, '');
            // Format DD-MM-YYYY
            if (digits.length <= 2) return digits;
            if (digits.length <= 4) return digits.slice(0, 2) + '-' + digits.slice(2);
            return digits.slice(0, 2) + '-' + digits.slice(2, 4) + '-' + digits.slice(4, 8);
        };

        /**
         * Reset form
         */
        const resetForm = () => {
            formData.value = {
                ten_thanh: '',
                ho: '',
                ten: '',
                chuc_vu: '',
                ngay_sinh: '',
                ngay_thinh_sinh: '',
                khan_tam: '',
                khan_tron: ''
            };
            // Reset ảnh preview và base64
            imagePreview.value = '';
            imageBase64.value = '';
            isEditing.value = false;
            editingId.value = null;
        };

        /**
         * Làm mới dữ liệu
         */
        const refreshData = () => {
            fetchNhanSuList();
        };

        /**
         * Search debounce
         */
        const debounceSearch = () => {
            clearTimeout(searchTimeout.value);
            searchTimeout.value = setTimeout(() => {
                fetchNhanSuList();
            }, 300);
        };

        /**
         * Toggle theme
         */
        const toggleTheme = () => {
            isDark.value = !isDark.value;
        };

        /**
         * Badge class theo chức vụ
         */
        const getChucVuBadgeClass = (chucVu) => {
            const normalized = (chucVu || '').trim();
            const classes = {
                'Viện phụ': 'bg-red-600 text-yellow-300 border border-red-800 font-bold',
                'Viện phó': 'bg-rose-100 text-rose-700 border border-rose-200',
                'Linh mục': 'bg-amber-100 text-amber-700 border border-amber-200',
                'Đan sĩ': 'bg-emerald-100 text-emerald-700 border border-emerald-200',
                'Thỉnh sinh': 'bg-blue-100 text-blue-700 border border-blue-200',
                'Tập sinh': 'bg-purple-100 text-purple-700 border border-purple-200'
            };
            return classes[normalized] || 'bg-slate-100 text-slate-700 border border-slate-200';
        };

        // ==================== LIFECYCLE ====================
        onMounted(() => {
            fetchNhanSuList();
        });

        // ==================== RETURN ====================
        return {
            // State
            currentView,
            isDark,
            isLoading,
            isSaving,
            searchQuery,
            chucVuFilter,
            nhanSuList,
            filteredNhanSuList,
            selectedNhanSu,
            isEditing,
            chucVuList,
            formData,
            imagePreview,
            imageBase64,
            currentMonth,
            birthdayList,

            // Methods
            fetchNhanSuList,
            saveNhanSu,
            confirmDelete,
            editNhanSu,
            viewDetail,
            printNhanSu,
            resetForm,
            refreshData,
            debounceSearch,
            toggleTheme,
            getChucVuBadgeClass,
            getChucVuTextClass,
            countByChucVu,
            formatProperCase,
            formatDate,
            handleImageUpload,
            getBirthdayDay
        };
    }
}).mount('#app');

/**
 * An Phước MS - Vue 3 Composition API
 * Desktop Web App with Eel Bridge to Python Backend
 */
const { createApp, ref, computed, onMounted } = Vue;

createApp({
    setup() {
        // ==================== STATE ====================
        const currentView = ref('dashboard');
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
        const sidebarCollapsed = ref(false);

        // --- LEGAL DOCUMENTS STATE ---
        const categoriesList = ref([]);
        const documentsList = ref([]);
        const selectedCategoryId = ref(null);
        const docSearchQuery = ref('');
        const isDocLoading = ref(false);
        const isSavingDoc = ref(false);

        const showCategoryModal = ref(false);
        const isEditingCategory = ref(false);
        const editingCategoryId = ref(null);
        const categoryFormData = ref({
            ten_danh_muc: '',
            mo_ta: '',
            thu_tu: 0
        });

        const showDocumentModal = ref(false);
        const isEditingDocument = ref(false);
        const editingDocumentId = ref(null);
        const selectedDocument = ref(null);
        const docImagesPreview = ref([]);

        const documentFormData = ref({
            danh_muc_id: null,
            tieu_de: '',
            so_hieu: '',
            ngay_ban_hanh: '',
            co_quan_ban_hanh: '',
            noi_dung: '',
            ghi_chu: '',
            is_quan_trong: true
        });

        // --- LỊCH SỬ & TRI ÂN & REMINDERS STATE ---
        const eventFilterType = ref('all');

        const lichSuList = ref([]);
        const lichSuSearchQuery = ref('');
        const showLichSuModal = ref(false);
        const isEditingLichSu = ref(false);
        const editingLichSuId = ref(null);
        const isSavingLichSu = ref(false);
        const lichSuImagesPreview = ref([]);
        const lichSuFormData = ref({
            tieu_de: '',
            ngay_su_kien: '',
            noi_dung: ''
        });

        const triAnList = ref([]);
        const showTriAnModal = ref(false);
        const isEditingTriAn = ref(false);
        const editingTriAnId = ref(null);
        const isSavingTriAn = ref(false);
        const triAnImagePreview = ref('');
        const triAnImageBase64 = ref('');
        const triAnFormData = ref({
            ten_thanh_ho_ten: '',
            chuc_vi: '',
            nhiem_ky: '',
            tieu_su_mo_ta: ''
        });

        // Lightbox
        const lightboxImage = ref('');
        const lightboxImagesList = ref([]);
        const lightboxIndex = ref(0);

        // --- TOAST & CONFIRM POPUP SYSTEM ---
        const toastList = ref([]);
        const confirmDialog = ref({
            show: false,
            title: '',
            message: '',
            confirmText: 'Đồng ý',
            cancelText: 'Hủy bỏ',
            type: 'danger',
            onConfirm: null,
            onCancel: null
        });

        const showToast = (message, type = 'info', duration = 3500) => {
            const id = Date.now() + Math.random();
            toastList.value.push({ id, message, type });
            setTimeout(() => {
                removeToast(id);
            }, duration);
        };

        const removeToast = (id) => {
            toastList.value = toastList.value.filter(t => t.id !== id);
        };

        const showConfirm = (message, options = {}) => {
            return new Promise((resolve) => {
                confirmDialog.value = {
                    show: true,
                    title: options.title || 'Xác nhận thao tác',
                    message: message,
                    confirmText: options.confirmText || 'Đồng ý',
                    cancelText: options.cancelText || 'Hủy bỏ',
                    type: options.type || 'danger',
                    onConfirm: () => {
                        confirmDialog.value.show = false;
                        resolve(true);
                    },
                    onCancel: () => {
                        confirmDialog.value.show = false;
                        resolve(false);
                    }
                };
            });
        };

        const acceptConfirm = () => {
            if (confirmDialog.value.onConfirm) confirmDialog.value.onConfirm();
        };

        const cancelConfirm = () => {
            if (confirmDialog.value.onCancel) confirmDialog.value.onCancel();
        };

        // ==================== HEARTBEAT & CONNECTION MONITOR ====================
        const isConnected = ref(true);
        let _heartbeatTimer = null;
        let _failCount = 0;
        const MAX_FAILS = 5;

        /**
         * Gọi eel function an toàn — không bao giờ treo vĩnh viễn.
         */
        const safeEelCall = (eelPromise, timeoutMs = 20000) => {
            return new Promise((resolve, reject) => {
                let timer = setTimeout(() => {
                    reject(new Error('Thao tác quá thời gian chờ (Timeout). Vui lòng thử lại.'));
                }, timeoutMs);

                Promise.resolve(eelPromise)
                    .then((res) => {
                        clearTimeout(timer);
                        resolve(res);
                    })
                    .catch((err) => {
                        clearTimeout(timer);
                        reject(err);
                    });
            });
        };

        /**
         * Gọi eel với retry 1 lần nếu timeout/lỗi WebSocket
         * Dùng cho các thao tác quan trọng như lưu thư mục, bản văn
         */
        const safeEelCallWithRetry = async (eelFactory, timeoutMs = 20000) => {
            try {
                return await safeEelCall(eelFactory(), timeoutMs);
            } catch (err) {
                const msg = (err && err.message) ? err.message.toLowerCase() : '';
                const isRetryable = msg.includes('timeout') || msg.includes('websocket') || msg.includes('closing');
                if (isRetryable) {
                    // Đợi 1.5s rồi thử lại 1 lần
                    await new Promise(r => setTimeout(r, 1500));
                    return await safeEelCall(eelFactory(), timeoutMs);
                }
                throw err;
            }
        };

        const _heartbeat = async () => {
            // Bỏ qua kiểm tra heartbeat khi người dùng đang chuyển tab/cửa sổ khác (tránh Chrome background throttling)
            if (document.hidden) {
                _failCount = 0;
                return;
            }

            try {
                const res = await Promise.race([
                    eel.ping()(),
                    new Promise((_, reject) => setTimeout(() => reject('timeout'), 10000))
                ]);
                if (res === 'pong') {
                    _failCount = 0;
                    if (!isConnected.value) {
                        isConnected.value = true;
                    }
                    return;
                }
            } catch {
                if (document.hidden) {
                    _failCount = 0;
                    return;
                }
                _failCount++;
            }

            if (_failCount >= MAX_FAILS) {
                isConnected.value = false;
                _scheduleReload();
            }
        };

        let _reloadScheduled = false;
        const _scheduleReload = () => {
            if (_reloadScheduled) return;
            _reloadScheduled = true;
            if (_heartbeatTimer) { clearInterval(_heartbeatTimer); _heartbeatTimer = null; }
            setTimeout(() => { window.location.reload(); }, 3000);
        };

        const startHeartbeat = () => {
            _heartbeatTimer = setInterval(_heartbeat, 5000);
            _heartbeat(); // kiểm tra ngay lần đầu

            // Khi người dùng focus quay lại app -> reset đếm lỗi ngay lập tức
            document.addEventListener('visibilitychange', () => {
                if (!document.hidden) {
                    _failCount = 0;
                    if (!isConnected.value) {
                        _heartbeat();
                    }
                }
            });
        };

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
            ngay_tap_sinh: '',
            ngay_khan_tam: '',
            ngay_khan_trong: '',
            ngay_chuc_nam: '',
            ngay_pho_te: '',
            ngay_linh_muc: '',
            is_da_mat: false,
            ngay_qua_doi: '',
            ghi_chu_qua_doi: ''
        });

        // ==================== COMPUTED ====================
        const currentMonth = computed(() => {
            return new Date().getMonth() + 1;
        });

        // Danh sách nhân sự còn sống (đang phục vụ)
        const livingNhanSuList = computed(() => {
            return nhanSuList.value.filter(ns => !ns.is_da_mat);
        });

        // Danh sách nhân sự đã qua đời (Tưởng nhớ)
        const deceasedNhanSuList = computed(() => {
            return nhanSuList.value.filter(ns => ns.is_da_mat === 1 || ns.is_da_mat === true);
        });

        const countDeceasedLinhMuc = computed(() => {
            return deceasedNhanSuList.value.filter(ns => ['Viện phụ', 'Viện phó', 'Linh mục'].includes(ns.chuc_vu)).length;
        });

        const avgAgeDeceased = computed(() => {
            const list = deceasedNhanSuList.value;
            if (list.length === 0) return 0;
            let totalAge = 0;
            let validCount = 0;
            list.forEach(ns => {
                if (ns.ngay_sinh && ns.ngay_qua_doi) {
                    const b = ns.ngay_sinh.split('-');
                    const d = ns.ngay_qua_doi.split('-');
                    if (b.length === 3 && d.length === 3) {
                        const age = parseInt(d[2]) - parseInt(b[2]);
                        if (age > 0 && age < 120) {
                            totalAge += age;
                            validCount++;
                        }
                    }
                }
            });
            return validCount > 0 ? Math.round(totalAge / validCount) : 0;
        });

        // Tổng hợp tất cả sự kiện trong tháng hiện tại
        const allEventsList = computed(() => {
            const m = currentMonth.value;
            const currentYear = new Date().getFullYear();
            const events = [];

            nhanSuList.value.forEach(ns => {
                // 1. Sinh nhật
                if (ns.ngay_sinh) {
                    const p = ns.ngay_sinh.split('-');
                    if (p.length === 3 && parseInt(p[1]) === m) {
                        events.push({
                            id: ns.id,
                            type: 'birthday',
                            title: '🎂 Sinh nhật',
                            icon: '🎂',
                            bgColor: '#fef3c7',
                            day: p[0],
                            years: null,
                            ns: ns
                        });
                    }
                }

                // 2. Khấn tạm / Khấn trọn
                if (ns.ngay_khan_tam) {
                    const p = ns.ngay_khan_tam.split('-');
                    if (p.length === 3 && parseInt(p[1]) === m) {
                        const years = currentYear - parseInt(p[2]);
                        events.push({
                            id: ns.id,
                            type: 'vow',
                            title: '✝️ Kỷ niệm Tuyên Khấn Tạm',
                            icon: '✝️',
                            bgColor: '#e0e7ff',
                            day: p[0],
                            years: years > 0 ? years : null,
                            ns: ns
                        });
                    }
                }
                if (ns.ngay_khan_trong) {
                    const p = ns.ngay_khan_trong.split('-');
                    if (p.length === 3 && parseInt(p[1]) === m) {
                        const years = currentYear - parseInt(p[2]);
                        events.push({
                            id: ns.id,
                            type: 'vow',
                            title: '✝️ Kỷ niệm Tuyên Khấn Trọn',
                            icon: '✝️',
                            bgColor: '#c7d2fe',
                            day: p[0],
                            years: years > 0 ? years : null,
                            ns: ns
                        });
                    }
                }

                // 3. Phó tế / Linh mục
                if (ns.ngay_pho_te) {
                    const p = ns.ngay_pho_te.split('-');
                    if (p.length === 3 && parseInt(p[1]) === m) {
                        const years = currentYear - parseInt(p[2]);
                        events.push({
                            id: ns.id,
                            type: 'priesthood',
                            title: '🕊️ Kỷ niệm Thụ Phong Phó Tế',
                            icon: '🕊️',
                            bgColor: '#dbeafe',
                            day: p[0],
                            years: years > 0 ? years : null,
                            ns: ns
                        });
                    }
                }
                if (ns.ngay_linh_muc) {
                    const p = ns.ngay_linh_muc.split('-');
                    if (p.length === 3 && parseInt(p[1]) === m) {
                        const years = currentYear - parseInt(p[2]);
                        events.push({
                            id: ns.id,
                            type: 'priesthood',
                            title: '🕊️ Kỷ niệm Thụ Phong Linh Mục',
                            icon: '🕊️',
                            bgColor: '#fef08a',
                            day: p[0],
                            years: years > 0 ? years : null,
                            ns: ns
                        });
                    }
                }

                // 4. Lễ giỗ (Ngày qua đời)
                if (ns.is_da_mat && ns.ngay_qua_doi) {
                    const p = ns.ngay_qua_doi.split('-');
                    if (p.length === 3 && parseInt(p[1]) === m) {
                        const years = currentYear - parseInt(p[2]);
                        events.push({
                            id: ns.id,
                            type: 'memorial',
                            title: '🕯️ Lễ Giỗ Qua Đời',
                            icon: '🕯️',
                            bgColor: '#f3f4f6',
                            day: p[0],
                            years: years > 0 ? years : null,
                            ns: ns
                        });
                    }
                }
            });

            // Sắp xếp sự kiện theo ngày tăng dần trong tháng
            events.sort((a, b) => parseInt(a.day) - parseInt(b.day));
            return events;
        });

        const filteredEventsList = computed(() => {
            if (eventFilterType.value === 'all') return allEventsList.value;
            return allEventsList.value.filter(e => e.type === eventFilterType.value);
        });

        const birthdayList = computed(() => {
            return allEventsList.value.filter(e => e.type === 'birthday').map(e => e.ns);
        });

        const clergyCount = computed(() => {
            return livingNhanSuList.value.filter(ns => 
                ['Viện phụ', 'Viện phó', 'Linh mục', 'Đan sĩ'].includes(ns.chuc_vu)
            ).length;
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
            let result = [...livingNhanSuList.value];
            const searchTerm = removeDiacritics(searchQuery.value.trim());
            if (searchTerm) {
                result = result.filter(ns =>
                    (ns.ten && removeDiacritics(ns.ten).includes(searchTerm)) ||
                    (ns.ho && removeDiacritics(ns.ho).includes(searchTerm)) ||
                    (ns.ten_thanh && removeDiacritics(ns.ten_thanh).includes(searchTerm))
                );
            }
            result.sort((a, b) => {
                const orderA = chucVuOrder[a.chuc_vu] || 999;
                const orderB = chucVuOrder[b.chuc_vu] || 999;
                return orderA - orderB;
            });
            return result;
        });

        const countByChucVu = (chucVu) => {
            return livingNhanSuList.value.filter(ns => ns.chuc_vu === chucVu).length;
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
         * Vue (Frontend) → Eel bridge → Python (Backend) → SQLite
         */
        const fetchNhanSuList = async () => {
            isLoading.value = true;
            try {
                const result = await safeEelCall(eel.get_nhan_su_list(searchQuery.value.trim())());
                if (result && result.success) {
                    nhanSuList.value = result.data;
                } else if (result) {
                    showToast('Lỗi tải dữ liệu: ' + result.error, 'error');
                }
            } catch (error) {
                console.error('Connection error:', error);
                showToast('Kết nối đến máy chủ bị gián đoạn. Đang thử lại...', 'warning');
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
                showToast('Vui lòng nhập Tên Thánh!', 'warning');
                return;
            }
            if (!formData.value.ho.trim()) {
                showToast('Vui lòng nhập Tên họ đệm!', 'warning');
                return;
            }
            if (!formData.value.ten.trim()) {
                showToast('Vui lòng nhập Tên!', 'warning');
                return;
            }
            if (!formData.value.ngay_sinh.trim()) {
                showToast('Vui lòng nhập Ngày sinh!', 'warning');
                return;
            }

            // Validate ngày logic
            if (!validateDateLogic()) return;

            isSaving.value = true;

            // Xử lý ảnh nếu có upload mới
            if (imageBase64.value) {
                try {
                    const filename = `nhan_su_${Date.now()}.jpg`;
                    const result = await safeEelCall(eel.save_image_base64(imageBase64.value, filename)());
                    if (result && result.success) {
                        formData.value.temp_img_path = result.path;
                    }
                } catch (error) {
                    console.error('Lỗi lưu ảnh:', error);
                }
            }
            try {
                let result;
                if (isEditing.value) {
                    result = await safeEelCall(eel.update_nhan_su(editingId.value, JSON.parse(JSON.stringify(formData.value)))());
                } else {
                    result = await safeEelCall(eel.add_nhan_su(JSON.parse(JSON.stringify(formData.value)))());
                }

                if (result && result.success) {
                    showToast(result.message, 'success');
                    resetForm();
                    currentView.value = 'list';
                    await fetchNhanSuList();
                } else {
                    showToast('Lỗi: ' + (result?.error || 'Có lỗi xảy ra'), 'error');
                }
            } catch (error) {
                console.error('Lỗi:', error);
                showToast('Thao tác không thành công: ' + error.message, 'error');
            } finally {
                isSaving.value = false;
            }
        };

        /**
         * Xóa nhân sự
         */
        const confirmDelete = async (ns) => {
            const ok = await showConfirm(`Bạn có chắc muốn xóa ${ns.ten_thanh} ${ns.ten}?`, {
                title: 'Xóa Hồ sơ Nhân sự',
                type: 'danger'
            });
            if (!ok) return;

            try {
                const result = await safeEelCall(eel.delete_nhan_su(ns.id)());
                if (result && result.success) {
                    showToast(result.message, 'success');
                    await fetchNhanSuList();
                } else {
                    showToast('Lỗi: ' + (result?.error || 'Có lỗi xảy ra'), 'error');
                }
            } catch (error) {
                console.error('Lỗi:', error);
                showToast('Thao tác thất bại: ' + error.message, 'error');
            }
        };

        /**
         * Chỉnh sửa nhân sự
         */
        const editNhanSu = (ns) => {
            isEditing.value = true;
            editingId.value = ns.id;
            formData.value = {
                ten_thanh: ns.ten_thanh || '',
                ho: ns.ho || '',
                ten: ns.ten || '',
                chuc_vu: ns.chuc_vu || '',
                ngay_sinh: ns.ngay_sinh || '',
                ngay_thinh_sinh: ns.ngay_thinh_sinh || '',
                ngay_tap_sinh: ns.ngay_tap_sinh || '',
                ngay_khan_tam: ns.ngay_khan_tam || '',
                ngay_khan_trong: ns.ngay_khan_trong || '',
                ngay_chuc_nam: ns.ngay_chuc_nam || '',
                ngay_pho_te: ns.ngay_pho_te || '',
                ngay_linh_muc: ns.ngay_linh_muc || '',
                is_da_mat: Boolean(ns.is_da_mat),
                ngay_qua_doi: ns.ngay_qua_doi || '',
                ghi_chu_qua_doi: ns.ghi_chu_qua_doi || '',
                temp_img_path: ns.hinh_anh
            };
            imagePreview.value = ns.hinh_anh_base64 || '';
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
                    ${ns.hinh_anh_base64 ? `<img src="${ns.hinh_anh_base64}" class="photo">` : ''}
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
                            <div class="label">Ngày Tập Sinh</div>
                            <div class="value">${ns.ngay_tap_sinh || '—'}</div>
                        </div>
                        <div class="info-item">
                            <div class="label">Ngày Khấn Tạm</div>
                            <div class="value">${ns.ngay_khan_tam || '—'}</div>
                        </div>
                        <div class="info-item">
                            <div class="label">Ngày Khấn Trọn</div>
                            <div class="value">${ns.ngay_khan_trong || '—'}</div>
                        </div>
                        <div class="info-item">
                            <div class="label">Ngày Chức Năm</div>
                            <div class="value">${ns.ngay_chuc_nam || '—'}</div>
                        </div>
                        <div class="info-item">
                            <div class="label">Ngày Phó Tế</div>
                            <div class="value">${ns.ngay_pho_te || '—'}</div>
                        </div>
                        <div class="info-item">
                            <div class="label">Ngày Linh Mục</div>
                            <div class="value">${ns.ngay_linh_muc || '—'}</div>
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
            const ngayTapSinh = parseDateDMY(formData.value.ngay_tap_sinh);
            const ngayKhanTam = parseDateDMY(formData.value.ngay_khan_tam);
            const ngayKhanTrong = parseDateDMY(formData.value.ngay_khan_trong);
            const ngayChucNam = parseDateDMY(formData.value.ngay_chuc_nam);
            const ngayPhoTe = parseDateDMY(formData.value.ngay_pho_te);
            const ngayLinhMuc = parseDateDMY(formData.value.ngay_linh_muc);

            if (ngayThinhSinh && ngaySinh && ngayThinhSinh <= ngaySinh) {
                showToast('Ngày thỉnh sinh phải sau ngày sinh!', 'warning');
                return false;
            }
            if (ngayTapSinh && ngayThinhSinh && ngayTapSinh <= ngayThinhSinh) {
                showToast('Ngày tập sinh phải sau ngày thỉnh sinh!', 'warning');
                return false;
            }
            if (ngayKhanTam && ngayTapSinh && ngayKhanTam <= ngayTapSinh) {
                showToast('Ngày khấn tạm phải sau ngày tập sinh!', 'warning');
                return false;
            }
            if (ngayKhanTrong && ngayKhanTam && ngayKhanTrong <= ngayKhanTam) {
                showToast('Ngày khấn trọn phải sau ngày khấn tạm!', 'warning');
                return false;
            }
            if (ngayChucNam && ngayKhanTrong && ngayChucNam <= ngayKhanTrong) {
                showToast('Ngày chức năm phải sau ngày khấn trọn!', 'warning');
                return false;
            }
            if (ngayPhoTe && ngayChucNam && ngayPhoTe <= ngayChucNam) {
                showToast('Ngày phó tế phải sau ngày chức năm!', 'warning');
                return false;
            }
            if (ngayLinhMuc && ngayPhoTe && ngayLinhMuc <= ngayPhoTe) {
                showToast('Ngày linh mục phải sau ngày phó tế!', 'warning');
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
                ngay_tap_sinh: '',
                ngay_khan_tam: '',
                ngay_khan_trong: '',
                ngay_chuc_nam: '',
                ngay_pho_te: '',
                ngay_linh_muc: '',
                is_da_mat: false,
                ngay_qua_doi: '',
                ghi_chu_qua_doi: ''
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
            if (isDark.value) {
                document.body.classList.add('dark-theme');
            } else {
                document.body.classList.remove('dark-theme');
            }
        };

        /**
         * Badge class theo chức vụ
         */
        const getChucVuBadgeClass = (chucVu) => {
            const normalized = (chucVu || '').trim();
            const classes = {
                'Viện phụ': 'ap-tag-vienphu',
                'Viện phó': 'ap-tag-vienpho',
                'Linh mục': 'ap-tag-linhmuc',
                'Đan sĩ': 'ap-tag-dansi',
                'Thỉnh sinh': 'ap-tag-thinhsinh',
                'Tập sinh': 'ap-tag-tapsinh'
            };
            return classes[normalized] || 'ap-tag-default';
        };

        // --- LEGAL DOCUMENTS METHODS ---
        const fetchCategoriesList = async () => {
            try {
                if (typeof eel !== 'undefined' && eel.get_danh_muc_van_ban_list) {
                    const res = await safeEelCall(eel.get_danh_muc_van_ban_list()());
                    if (res && res.success) {
                        categoriesList.value = res.data || [];
                    }
                }
            } catch (e) {
                console.error("Lỗi lấy danh sách thư mục:", e);
            }
        };

        const fetchDocumentsList = async () => {
            isDocLoading.value = true;
            try {
                if (typeof eel !== 'undefined' && eel.get_ban_van_phap_ly_list) {
                    const res = await safeEelCall(eel.get_ban_van_phap_ly_list(selectedCategoryId.value, docSearchQuery.value)());
                    if (res && res.success) {
                        documentsList.value = res.data || [];
                    }
                }
            } catch (e) {
                console.error("Lỗi lấy danh sách bản văn:", e);
            } finally {
                isDocLoading.value = false;
            }
        };

        let docSearchTimer = null;
        const debounceDocSearch = () => {
            if (docSearchTimer) clearTimeout(docSearchTimer);
            docSearchTimer = setTimeout(() => {
                fetchDocumentsList();
            }, 300);
        };

        const openAddCategoryModal = () => {
            isEditingCategory.value = false;
            editingCategoryId.value = null;
            categoryFormData.value = { ten_danh_muc: '', mo_ta: '', thu_tu: 0 };
            isSavingDoc.value = false;
            showCategoryModal.value = true;
        };

        const openEditCategoryModal = (cat) => {
            isEditingCategory.value = true;
            editingCategoryId.value = cat.id;
            categoryFormData.value = {
                ten_danh_muc: cat.ten_danh_muc,
                mo_ta: cat.mo_ta || '',
                thu_tu: cat.thu_tu || 0
            };
            isSavingDoc.value = false;
            showCategoryModal.value = true;
        };

        const saveCategory = async () => {
            const name = (categoryFormData.value.ten_danh_muc || '').trim();
            if (!name) {
                showToast("Vui lòng nhập tên thư mục", "warning");
                return;
            }
            if (isSavingDoc.value) return; // Chống double-click
            isSavingDoc.value = true;
            try {
                const payload = JSON.parse(JSON.stringify({
                    ten_danh_muc: name,
                    mo_ta: (categoryFormData.value.mo_ta || '').trim(),
                    thu_tu: parseInt(categoryFormData.value.thu_tu, 10) || 0
                }));

                let res;
                if (isEditingCategory.value) {
                    const capturedId = editingCategoryId.value;
                    res = await safeEelCallWithRetry(
                        () => eel.update_danh_muc_van_ban(capturedId, payload)()
                    );
                } else {
                    res = await safeEelCallWithRetry(
                        () => eel.add_danh_muc_van_ban(payload)()
                    );
                }

                if (res && res.success) {
                    const successMsg = res.message || (isEditingCategory.value
                        ? 'Đã cập nhật thư mục thành công!'
                        : 'Đã thêm thư mục mới thành công!');
                    // Đóng modal ngay lập tức để UX mượt mà
                    showCategoryModal.value = false;
                    categoryFormData.value = { ten_danh_muc: '', mo_ta: '', thu_tu: 0 };
                    isSavingDoc.value = false;
                    showToast(successMsg, 'success');
                    // Load lại dữ liệu sau khi đã đóng modal (không block UI)
                    fetchCategoriesList().then(() => fetchDocumentsList()).catch(() => {});
                } else {
                    showToast("Lỗi lưu thư mục: " + (res?.error || "Có lỗi xảy ra"), 'error');
                    isSavingDoc.value = false;
                }
            } catch (e) {
                console.error('saveCategory error:', e);
                showToast("Lưu thất bại: " + (e.message || 'Lỗi kết nối WebSocket. Vui lòng thử lại.'), 'error');
                isSavingDoc.value = false;
            }
        };

        const confirmDeleteCategory = async (cat) => {
            const ok = await showConfirm(`Bạn có chắc chắn muốn xóa thư mục "${cat.ten_danh_muc}"?\nTất cả văn bản trong mục này sẽ bị xóa khỏi hệ thống.`, {
                title: 'Xóa Thư mục Bản văn',
                type: 'danger'
            });
            if (!ok) return;

            try {
                await safeEelCall(eel.delete_danh_muc_van_ban(cat.id)());
                if (selectedCategoryId.value === cat.id) selectedCategoryId.value = null;
                showToast('Đã xóa thư mục thành công!', 'success');
                await fetchCategoriesList();
                await fetchDocumentsList();
            } catch (e) {
                showToast("Lỗi xóa thư mục: " + (e.message || e), 'error');
            }
        };

        const openAddDocumentModal = () => {
            isEditingDocument.value = false;
            editingDocumentId.value = null;
            docImagesPreview.value = [];
            documentFormData.value = {
                danh_muc_id: selectedCategoryId.value || (categoriesList.value.length > 0 ? categoriesList.value[0].id : null),
                tieu_de: '',
                so_hieu: '',
                ngay_ban_hanh: '',
                co_quan_ban_hanh: '',
                noi_dung: '',
                ghi_chu: '',
                is_quan_trong: true
            };
            showDocumentModal.value = true;
        };

        const editDocument = (doc) => {
            isEditingDocument.value = true;
            editingDocumentId.value = doc.id;
            documentFormData.value = {
                danh_muc_id: doc.danh_muc_id,
                tieu_de: doc.tieu_de,
                so_hieu: doc.so_hieu || '',
                ngay_ban_hanh: doc.ngay_ban_hanh || '',
                co_quan_ban_hanh: doc.co_quan_ban_hanh || '',
                noi_dung: doc.noi_dung || '',
                ghi_chu: doc.ghi_chu || '',
                is_quan_trong: doc.is_quan_trong === 1 || doc.is_quan_trong === true
            };
            docImagesPreview.value = doc.hinh_anh_list ? doc.hinh_anh_list.map(i => ({ ...i })) : [];
            showDocumentModal.value = true;
        };

        const handleMultiImageUpload = (e) => {
            const files = Array.from(e.target.files);
            files.forEach(file => {
                if (!file.type.match('image.*')) return;
                const reader = new FileReader();
                reader.onload = (evt) => {
                    docImagesPreview.value.push({
                        base64: evt.target.result,
                        file_name: file.name,
                        mo_ta: ''
                    });
                };
                reader.readAsDataURL(file);
            });
        };

        const removeDocImage = (idx) => {
            docImagesPreview.value.splice(idx, 1);
        };

        const saveDocument = async () => {
            if (!documentFormData.value.tieu_de.trim()) {
                showToast("Vui lòng nhập tiêu đề bản văn", 'warning');
                return;
            }
            if (!documentFormData.value.danh_muc_id) {
                showToast("Vui lòng chọn thư mục cho bản văn", 'warning');
                return;
            }
            isSavingDoc.value = true;
            try {
                // Upload từng file ảnh trước để tránh quá tải WebSocket payload
                const processedImages = [];
                for (let i = 0; i < docImagesPreview.value.length; i++) {
                    const img = docImagesPreview.value[i];
                    if (img.base64) {
                        const fname = `doc_${Date.now()}_${i}.jpg`;
                        const res = await safeEelCall(eel.save_doc_image_base64(img.base64, fname)());
                        if (res && res.success) {
                            processedImages.push({
                                file_name: res.file_name,
                                mo_ta: img.mo_ta || ''
                            });
                        }
                    } else if (img.file_name) {
                        processedImages.push({
                            file_name: img.file_name,
                            mo_ta: img.mo_ta || ''
                        });
                    }
                }

                const payload = JSON.parse(JSON.stringify({
                    ...documentFormData.value,
                    images: processedImages
                }));

                let res;
                if (isEditingDocument.value) {
                    res = await safeEelCall(eel.update_ban_van_phap_ly(editingDocumentId.value, payload)());
                    showToast('Đã cập nhật bản văn pháp lý!', 'success');
                } else {
                    res = await safeEelCall(eel.add_ban_van_phap_ly(payload)());
                    showToast('Đã thêm bản văn pháp lý mới!', 'success');
                }
                showDocumentModal.value = false;
                await fetchCategoriesList();
                await fetchDocumentsList();
            } catch (e) {
                showToast("Lỗi lưu bản văn: " + e.message, 'error');
            } finally {
                isSavingDoc.value = false;
            }
        };

        const viewDocumentDetail = async (doc) => {
            selectedDocument.value = doc;
            try {
                if (typeof eel !== 'undefined' && eel.get_ban_van_phap_ly_detail) {
                    const res = await safeEelCall(eel.get_ban_van_phap_ly_detail(doc.id)());
                    if (res && res.success && res.data) {
                        selectedDocument.value = res.data;
                    }
                }
            } catch (e) {
                console.error("Lỗi lấy chi tiết bản văn:", e);
            }
        };

        const confirmDeleteDocument = async (doc) => {
            const ok = await showConfirm(`Bạn có chắc chắn muốn xóa bản văn "${doc.tieu_de}"?`, {
                title: 'Xóa Bản văn Pháp lý',
                type: 'danger'
            });
            if (!ok) return;

            try {
                await safeEelCall(eel.delete_ban_van_phap_ly(doc.id)());
                if (selectedDocument.value && selectedDocument.value.id === doc.id) {
                    selectedDocument.value = null;
                }
                showToast('Đã xóa bản văn pháp lý thành công!', 'success');
                await fetchCategoriesList();
                await fetchDocumentsList();
            } catch (e) {
                showToast("Lỗi xóa bản văn: " + (e.message || e), 'error');
            }
        };

        const openLightbox = (imagesList, index) => {
            lightboxImagesList.value = imagesList.map(img => img.hinh_anh_base64).filter(Boolean);
            lightboxIndex.value = index;
            lightboxImage.value = lightboxImagesList.value[index] || '';
        };

        const closeLightbox = () => {
            lightboxImage.value = '';
            lightboxImagesList.value = [];
        };

        const prevLightboxImage = () => {
            if (lightboxImagesList.value.length === 0) return;
            lightboxIndex.value = (lightboxIndex.value - 1 + lightboxImagesList.value.length) % lightboxImagesList.value.length;
            lightboxImage.value = lightboxImagesList.value[lightboxIndex.value];
        };

        const nextLightboxImage = () => {
            if (lightboxImagesList.value.length === 0) return;
            lightboxIndex.value = (lightboxIndex.value + 1) % lightboxImagesList.value.length;
            lightboxImage.value = lightboxImagesList.value[lightboxIndex.value];
        };

        const printDocument = (doc) => {
            const printWindow = window.open('', '_blank');
            const imgsHtml = (doc.hinh_anh_list || []).map(i => i.hinh_anh_base64 ? `<img src="${i.hinh_anh_base64}" style="max-width:100%; margin-top:10px; border:1px solid #ccc; display:block;">` : '').join('');
            printWindow.document.write(`
                <html>
                <head>
                    <title>In Bản văn - ${doc.tieu_de}</title>
                    <style>
                        body { font-family: 'Times New Roman', serif; padding: 40px; line-height: 1.6; }
                        h1 { text-align: center; font-size: 20pt; text-transform: uppercase; margin-bottom: 5px; }
                        .meta { text-align: center; font-style: italic; margin-bottom: 30px; font-size: 11pt; border-bottom: 1px solid #000; padding-bottom: 15px; }
                        .content { font-size: 13pt; text-align: justify; white-space: pre-wrap; margin-bottom: 30px; }
                    </style>
                </head>
                <body>
                    <h1>${doc.tieu_de}</h1>
                    <div class="meta">
                        ${doc.so_hieu ? 'Số hiệu: ' + doc.so_hieu + ' | ' : ''}
                        ${doc.co_quan_ban_hanh ? 'Cơ quan: ' + doc.co_quan_ban_hanh + ' | ' : ''}
                        ${doc.ngay_ban_hanh ? 'Ngày ban hành: ' + doc.ngay_ban_hanh : ''}
                    </div>
                    <div class="content">${doc.noi_dung || ''}</div>
                    ${imgsHtml}
                </body>
                </html>
            `);
            printWindow.document.close();
            printWindow.focus();
            setTimeout(() => { printWindow.print(); }, 500);
        };

        // ==================== LỊCH SỬ ĐAN VIỆN METHODS ====================
        const fetchLichSuList = async () => {
            try {
                if (typeof eel !== 'undefined' && eel.get_lich_su_list) {
                    const res = await safeEelCall(eel.get_lich_su_list(lichSuSearchQuery.value.trim())());
                    if (res && res.success) {
                        lichSuList.value = res.data || [];
                    }
                }
            } catch (e) {
                console.error("Lỗi lấy danh sách lịch sử:", e);
            }
        };

        const debounceLichSuSearch = () => {
            clearTimeout(searchTimeout.value);
            searchTimeout.value = setTimeout(() => {
                fetchLichSuList();
            }, 300);
        };

        const openAddLichSuModal = () => {
            isEditingLichSu.value = false;
            editingLichSuId.value = null;
            lichSuFormData.value = {
                tieu_de: '',
                ngay_su_kien: '',
                noi_dung: ''
            };
            lichSuImagesPreview.value = [];
            showLichSuModal.value = true;
        };

        const editLichSu = (item) => {
            isEditingLichSu.value = true;
            editingLichSuId.value = item.id;
            lichSuFormData.value = {
                tieu_de: item.tieu_de || '',
                ngay_su_kien: item.ngay_su_kien || '',
                noi_dung: item.noi_dung || ''
            };
            lichSuImagesPreview.value = (item.hinh_anh_list || []).map(img => ({
                id: img.id,
                hinh_anh_base64: img.hinh_anh_base64
            }));
            showLichSuModal.value = true;
        };

        const handleLichSuMultiImageUpload = (event) => {
            const files = Array.from(event.target.files);
            files.forEach(file => {
                const reader = new FileReader();
                reader.onload = (e) => {
                    lichSuImagesPreview.value.push({
                        base64: e.target.result
                    });
                };
                reader.readAsDataURL(file);
            });
        };

        const removeLichSuImage = (index) => {
            lichSuImagesPreview.value.splice(index, 1);
        };

        const saveLichSu = async () => {
            if (!lichSuFormData.value.tieu_de.trim()) {
                showToast('Vui lòng nhập tiêu đề bài viết lịch sử!', 'warning');
                return;
            }
            if (!lichSuFormData.value.noi_dung.trim()) {
                showToast('Vui lòng nhập nội dung tư liệu lịch sử!', 'warning');
                return;
            }

            isSavingLichSu.value = true;
            try {
                const payload = {
                    tieu_de: lichSuFormData.value.tieu_de,
                    ngay_su_kien: lichSuFormData.value.ngay_su_kien,
                    noi_dung: lichSuFormData.value.noi_dung,
                    hinh_anh_list: lichSuImagesPreview.value.map(i => i.base64 || i.hinh_anh_base64)
                };

                let res;
                if (isEditingLichSu.value) {
                    res = await safeEelCallWithRetry(() => eel.update_lich_su(editingLichSuId.value, payload)());
                } else {
                    res = await safeEelCallWithRetry(() => eel.add_lich_su(payload)());
                }

                if (res && res.success) {
                    showToast(isEditingLichSu.value ? 'Đã cập nhật bài viết lịch sử!' : 'Đã thêm bài viết lịch sử mới!', 'success');
                    showLichSuModal.value = false;
                    await fetchLichSuList();
                } else {
                    showToast('Lỗi: ' + (res?.error || 'Có lỗi xảy ra'), 'error');
                }
            } catch (e) {
                showToast('Lưu lịch sử thất bại: ' + (e.message || e), 'error');
            } finally {
                isSavingLichSu.value = false;
            }
        };

        const confirmDeleteLichSu = async (item) => {
            const ok = await showConfirm(`Bạn có chắc muốn xóa tư liệu lịch sử "${item.tieu_de}"?`, {
                title: 'Xóa Bài Viết Lịch Sử',
                type: 'danger'
            });
            if (!ok) return;

            try {
                await safeEelCall(eel.delete_lich_su(item.id)());
                showToast('Đã xóa tư liệu lịch sử thành công!', 'success');
                await fetchLichSuList();
            } catch (e) {
                showToast("Lỗi xóa bài viết lịch sử: " + (e.message || e), 'error');
            }
        };

        // ==================== TRI ÂN BỀ TRÊN METHODS ====================
        const fetchTriAnList = async () => {
            try {
                if (typeof eel !== 'undefined' && eel.get_tri_an_list) {
                    const res = await safeEelCall(eel.get_tri_an_list()());
                    if (res && res.success) {
                        triAnList.value = res.data || [];
                    }
                }
            } catch (e) {
                console.error("Lỗi lấy danh sách Tri an:", e);
            }
        };

        const openAddTriAnModal = () => {
            isEditingTriAn.value = false;
            editingTriAnId.value = null;
            triAnFormData.value = {
                ten_thanh_ho_ten: '',
                chuc_vi: '',
                nhiem_ky: '',
                tieu_su_mo_ta: ''
            };
            triAnImagePreview.value = '';
            triAnImageBase64.value = '';
            showTriAnModal.value = true;
        };

        const editTriAn = (item) => {
            isEditingTriAn.value = true;
            editingTriAnId.value = item.id;
            triAnFormData.value = {
                ten_thanh_ho_ten: item.ten_thanh_ho_ten || '',
                chuc_vi: item.chuc_vi || '',
                nhiem_ky: item.nhiem_ky || '',
                tieu_su_mo_ta: item.tieu_su_mo_ta || ''
            };
            triAnImagePreview.value = item.hinh_anh_base64 || '';
            triAnImageBase64.value = '';
            showTriAnModal.value = true;
        };

        const handleTriAnImageUpload = (event) => {
            const file = event.target.files[0];
            if (!file) return;

            const reader = new FileReader();
            reader.onload = (e) => {
                triAnImagePreview.value = e.target.result;
                triAnImageBase64.value = e.target.result;
            };
            reader.readAsDataURL(file);
        };

        const saveTriAn = async () => {
            if (!triAnFormData.value.ten_thanh_ho_ten.trim()) {
                showToast('Vui lòng nhập Tên Thánh & Họ tên Bề Trên!', 'warning');
                return;
            }
            if (!triAnFormData.value.chuc_vi.trim()) {
                showToast('Vui lòng nhập Chức vị / Danh hiệu!', 'warning');
                return;
            }

            isSavingTriAn.value = true;
            try {
                const payload = {
                    ten_thanh_ho_ten: triAnFormData.value.ten_thanh_ho_ten,
                    chuc_vi: triAnFormData.value.chuc_vi,
                    nhiem_ky: triAnFormData.value.nhiem_ky,
                    tieu_su_mo_ta: triAnFormData.value.tieu_su_mo_ta,
                    hinh_anh: triAnImageBase64.value || triAnImagePreview.value
                };

                let res;
                if (isEditingTriAn.value) {
                    res = await safeEelCallWithRetry(() => eel.update_tri_an(editingTriAnId.value, payload)());
                } else {
                    res = await safeEelCallWithRetry(() => eel.add_tri_an(payload)());
                }

                if (res && res.success) {
                    showToast(isEditingTriAn.value ? 'Đã cập nhật thông tin Bề trên!' : 'Đã thêm Bề trên tri ân mới!', 'success');
                    showTriAnModal.value = false;
                    await fetchTriAnList();
                } else {
                    showToast('Lỗi: ' + (res?.error || 'Có lỗi xảy ra'), 'error');
                }
            } catch (e) {
                showToast('Lưu thông tin Bề trên thất bại: ' + (e.message || e), 'error');
            } finally {
                isSavingTriAn.value = false;
            }
        };

        const confirmDeleteTriAn = async (item) => {
            const ok = await showConfirm(`Bạn có chắc muốn xóa Bề trên "${item.ten_thanh_ho_ten}"?`, {
                title: 'Xóa Bề Trên Tri Ân',
                type: 'danger'
            });
            if (!ok) return;

            try {
                await safeEelCall(eel.delete_tri_an(item.id)());
                showToast('Đã xóa Bề trên tri ân thành công!', 'success');
                await fetchTriAnList();
            } catch (e) {
                showToast("Lỗi xóa Bề trên: " + (e.message || e), 'error');
            }
        };

        // ==================== LIFECYCLE ====================
        onMounted(() => {
            fetchNhanSuList();
            fetchCategoriesList();
            fetchDocumentsList();
            fetchLichSuList();
            fetchTriAnList();
            startHeartbeat();
            if (isDark.value) {
                document.body.classList.add('dark-theme');
            } else {
                document.body.classList.remove('dark-theme');
            }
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
            livingNhanSuList,
            deceasedNhanSuList,
            countDeceasedLinhMuc,
            avgAgeDeceased,
            filteredNhanSuList,
            selectedNhanSu,
            isEditing,
            chucVuList,
            formData,
            imagePreview,
            imageBase64,
            currentMonth,
            birthdayList,
            sidebarCollapsed,
            clergyCount,

            // History & Ancestors & Memorial & Event Reminders State
            eventFilterType,
            allEventsList,
            filteredEventsList,
            lichSuList,
            lichSuSearchQuery,
            showLichSuModal,
            isEditingLichSu,
            isSavingLichSu,
            lichSuImagesPreview,
            lichSuFormData,
            triAnList,
            showTriAnModal,
            isEditingTriAn,
            isSavingTriAn,
            triAnImagePreview,
            triAnFormData,

            // Legal Docs State
            categoriesList,
            documentsList,
            selectedCategoryId,
            docSearchQuery,
            isDocLoading,
            isSavingDoc,
            showCategoryModal,
            isEditingCategory,
            categoryFormData,
            showDocumentModal,
            isEditingDocument,
            selectedDocument,
            docImagesPreview,
            documentFormData,
            lightboxImage,
            lightboxImagesList,
            lightboxIndex,

            // Toast & Confirm Popup
            toastList,
            confirmDialog,
            showToast,
            removeToast,
            showConfirm,
            acceptConfirm,
            cancelConfirm,

            // Connection Monitor
            isConnected,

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
            getBirthdayDay,

            // History & Ancestors Methods
            fetchLichSuList,
            debounceLichSuSearch,
            openAddLichSuModal,
            editLichSu,
            handleLichSuMultiImageUpload,
            removeLichSuImage,
            saveLichSu,
            confirmDeleteLichSu,
            fetchTriAnList,
            openAddTriAnModal,
            editTriAn,
            handleTriAnImageUpload,
            saveTriAn,
            confirmDeleteTriAn,

            // Legal Docs Methods
            fetchCategoriesList,
            fetchDocumentsList,
            debounceDocSearch,
            openAddCategoryModal,
            openEditCategoryModal,
            saveCategory,
            confirmDeleteCategory,
            openAddDocumentModal,
            editDocument,
            handleMultiImageUpload,
            removeDocImage,
            saveDocument,
            viewDocumentDetail,
            confirmDeleteDocument,
            openLightbox,
            closeLightbox,
            prevLightboxImage,
            nextLightboxImage,
            printDocument
        };
    }
}).mount('#app');

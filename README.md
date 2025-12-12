# Gemini Live PC Assistant (Jarvis) 🎙️💻

![Python](https://img.shields.io/badge/Python-3.10%2B-blue) ![Gemini API](https://img.shields.io/badge/Google-Gemini%202.5%20Flash-orange) ![Platform](https://img.shields.io/badge/Platform-Windows-0078D6)

**Gemini Live PC Assistant** là một trợ lý ảo thông minh hoạt động trên Windows, cho phép bạn điều khiển máy tính hoàn toàn bằng giọng nói (Tiếng Việt). Dự án sử dụng mô hình **Gemini 2.5 Flash Native Audio** mới nhất của Google để xử lý hội thoại thời gian thực, kết hợp với khả năng nhìn (qua Camera hoặc Màn hình) và bộ công cụ tự động hóa mạnh mẽ.

> **Lưu ý:** Dự án này được thiết kế để hoạt động tốt nhất trên hệ điều hành **Windows** (do sử dụng PowerShell và Win32 API).

## ✨ Tính Năng Nổi Bật

### 🗣️ Giao Tiếp Tự Nhiên (Voice-to-Voice)
* Trò chuyện thời gian thực với độ trễ thấp bằng Tiếng Việt.
* Không cần từ khóa kích hoạt (Wake word), giao tiếp liên tục như người thật.
* Giọng đọc tự nhiên (Voice: Zephyr).

### 👁️ Khả Năng Nhìn (Multimodal)
* **Screen Mode:** Trợ lý có thể "nhìn" thấy màn hình của bạn để hiểu ngữ cảnh và hướng dẫn.
* **Camera Mode:** Sử dụng webcam để quan sát môi trường thực tế.

### 🛠️ Bộ Công Cụ Điều Khiển (Computer Control)

Trợ lý (được đặt tên là **Jarvis**) có khả năng thực hiện hàng loạt tác vụ thông qua các công cụ tích hợp trong thư mục `tools/`:

* **Hệ thống (`tools/system.py`):**
    * Tắt/Khởi động lại/Sleep máy tính.
    * Khóa màn hình.
    * Xem thông tin hệ thống (CPU, RAM, Pin).
    * Chỉnh độ sáng màn hình, Night Light, Dark Mode.
* **Âm thanh (`tools/system.py`):** Tăng/giảm âm lượng, Mute/Unmute (xử lý chính xác qua `pycaw`).
* **Kết nối (`tools/automation.py`):** Bật/tắt WiFi, Bluetooth.
* **Quản lý Cửa sổ (`tools/window_manager.py`):**
    * Liệt kê các cửa sổ đang mở.
    * Chuyển đổi (Focus), Đóng, Thu nhỏ, Phóng to cửa sổ ứng dụng.
    * Chuyển đổi Virtual Desktop.
    * Show Desktop (Win+D).
* **Ứng dụng & Web (`tools/browser.py`, `tools/application.py`):**
    * Mở nhanh các ứng dụng (Cài đặt, Calculator, Notepad...).
    * Mở trình duyệt, tìm kiếm Google/YouTube/Wikipedia.
    * Mở File Explorer tại các thư mục chuẩn (Downloads, Documents...).
* **Khác:** Dọn sạch thùng rác (Recycle Bin), mở Action Center, Task View.

## 🚀 Cài Đặt

### Yêu Cầu Tiên Quyết
* **Python 3.10** trở lên.
* Máy tính chạy **Windows 10/11**.
* Microphone và Loa/Tai nghe.
* Webcam (nếu dùng chế độ camera).
* **Google Gemini API Key** (có quyền truy cập Live API).

### Các Bước Cài Đặt

1.  **Clone repository:**
    ```bash
    git clone https://github.com/nquangit/computer-assistant-agent.git
    cd computer-assistant-agent
    ```

2.  **Tạo môi trường ảo (Khuyến nghị):**
    ```bash
    python -m venv venv
    # Kích hoạt venv trên Windows:
    .\venv\Scripts\activate
    ```

3.  **Cài đặt dependencies:**
    ```bash
    pip install -r requirements.txt
    
    # Cài đặt thêm các thư viện hỗ trợ điều khiển hệ thống nâng cao (bắt buộc để full tính năng):
    pip install pycaw screen-brightness-control psutil pywin32 pynput pyperclip plyer
    ```
    *(Lưu ý: Nếu gặp lỗi khi cài `pyaudio`, bạn có thể cần cài đặt [Microsoft C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/) trước).*

4.  **Cấu hình API Key:**
    * Tạo file `.env` tại thư mục gốc của dự án.
    * Thêm dòng sau vào file `.env`:
        ```env
        GEMINI_API_KEY=your_api_key_here
        ```

## 🎮 Hướng Dẫn Sử Dụng

Chạy file `main.py` với các tùy chọn sau:

### 1. Chế độ Mặc định (Chỉ giọng nói)
Trợ lý sẽ nghe và thực hiện lệnh, không nhìn thấy màn hình/camera.
```bash
python main.py
```

### 2. Chế độ Chia sẻ Màn hình (Screen Sharing)
Trợ lý sẽ liên tục chụp ảnh màn hình để hiểu bạn đang làm gì.
```bash
python main.py --mode screen
```

### 3. Chế độ Camera
Trợ lý sẽ nhìn qua webcam.
```bash
python main.py --mode camera
```
*Để chọn camera cụ thể (nếu có nhiều cam):* 

```bash
# Liệt kê danh sách camera
python main.py --list-cameras

# Chọn camera (ví dụ index 1)
python main.py --mode camera --camera 1
```

### Các Lệnh Giọng Nói Ví Dụ
Bạn có thể nói chuyện tự nhiên bằng Tiếng Việt:
* *"Jarvis, mở trình duyệt và tìm kiếm tin tức hôm nay đi."*
* *"Máy tính chậm quá, kiểm tra RAM xem sao."*
* *"Bật chế độ tối (Dark mode) và giảm độ sáng màn hình xuống 50%."*
* *"Mở nhạc trên YouTube giúp tôi."*
* *"Tắt máy tính sau 10 phút nữa."*
* *"Chuyển sang cửa sổ Zalo."*
* *"Thu nhỏ tất cả cửa sổ lại (Show Desktop)."*

## 📂 Cấu Trúc Dự Án

```bash
computer-assistant-agent/
├── tools/                  # Bộ công cụ điều khiển (Modular Tools)
│   ├── __init__.py         # Quản lý tool registry
│   ├── automation.py       # Tự động hóa (Wifi, Bluetooth, Desktop...)
│   ├── browser.py          # Điều khiển web
│   ├── system.py           # Volume, Power, System Info
│   ├── window_manager.py   # Quản lý cửa sổ ứng dụng
│   ├── file_manager.py     # Quản lý tệp tin
│   ├── media.py            # Điều khiển Media (Play/Pause)
│   └── input_control.py    # Điều khiển chuột/phím (nếu có)
├── main.py                 # Entry point, xử lý vòng lặp Audio/Video
├── requirements.txt        # Danh sách thư viện
├── .env                    # Lưu API Key (không commit file này)
└── README.md
```

## 🛡️ Lưu Ý & An Toàn

* **Quyền Admin:** Một số tính năng như tắt/bật WiFi, thay đổi cài đặt hệ thống có thể yêu cầu chạy CMD/Terminal dưới quyền **Administrator**.
* **Thao tác file:** Hiện tại bot hỗ trợ các thao tác cơ bản. Hãy cẩn thận khi yêu cầu xóa file hoặc dọn thùng rác.
* **Quyền riêng tư:** Trong chế độ `--mode screen` hoặc `--mode camera`, hình ảnh màn hình/camera của bạn sẽ được gửi tới Google Gemini để xử lý. Hãy tắt chương trình khi không sử dụng.

## 🤝 Đóng Góp

Dự án đang trong giai đoạn phát triển (Preview). Mọi đóng góp về code, báo lỗi (Issues) hoặc ý tưởng tính năng mới đều được hoan nghênh!

1.  Fork dự án.
2.  Tạo branch mới.
3.  Commit và Push.
4.  Tạo Pull Request.

---
<p align="center">Made with ❤️ by <b>nquangit</b></p>
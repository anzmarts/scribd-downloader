# 📚 Scribd Downloader - Web Application

Ứng dụng web để tải và chuyển đổi tài liệu Scribd thành file PDF.

## ✨ Tính năng

- 🌐 Giao diện web hiện đại và thân thiện
- 📥 Tải tài liệu Scribd tự động
- 📄 Chuyển đổi sang PDF chất lượng cao
- 🍪 Tự động chấp nhận cookie
- 📊 Hiển thị thanh tiến trình real-time
- 🎨 UI/UX đẹp mắt, responsive

## 🚀 Cài đặt và Chạy Local

### Yêu cầu

- Python 3.8+
- Google Chrome browser
- ChromeDriver (sẽ tự động tải nếu dùng webdriver-manager)

### Bước 1: Clone repository

```bash
git clone https://github.com/yourusername/scribd-downloader.git
cd scribd-downloader
```

### Bước 2: Tạo virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Bước 3: Cài đặt dependencies

```bash
pip install -r requirements.txt
```

### Bước 4: Chạy ứng dụng

```bash
python app.py
```

Ứng dụng sẽ chạy tại: `http://localhost:5000`

## 📦 Deploy lên GitHub

### Bước 1: Tạo repository trên GitHub

1. Đăng nhập vào [GitHub](https://github.com)
2. Click vào dấu `+` ở góc trên bên phải → chọn "New repository"
3. Đặt tên repository (ví dụ: `scribd-downloader`)
4. Chọn Public hoặc Private
5. **KHÔNG** tích vào "Initialize this repository with a README"
6. Click "Create repository"

### Bước 2: Khởi tạo Git trong project

Mở terminal/command prompt trong thư mục project và chạy:

```bash
# Khởi tạo git repository
git init

# Thêm tất cả files
git add .

# Commit lần đầu
git commit -m "Initial commit: Scribd Downloader Web App"

# Thêm remote repository (thay YOUR_USERNAME và YOUR_REPO_NAME)
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git

# Push lên GitHub
git branch -M main
git push -u origin main
```

### Bước 3: Xác nhận trên GitHub

1. Truy cập repository trên GitHub
2. Kiểm tra xem tất cả files đã được upload chưa
3. File README.md sẽ tự động hiển thị trên trang chủ của repository

## 🌐 Deploy lên các Platform

### Option 1: Deploy lên Render (Khuyến nghị - Miễn phí)

**📖 Xem hướng dẫn chi tiết:** `HUONG_DAN_RENDER.md`

**Tóm tắt nhanh:**

1. Truy cập [Render](https://render.com) và đăng ký bằng GitHub
2. Click **"New"** → **"Web Service"**
3. Kết nối repository GitHub của bạn
4. Cấu hình:
   - **Build Command**: 
     ```bash
     pip install -r requirements.txt && apt-get update && apt-get install -y google-chrome-stable chromium-chromedriver
     ```
   - **Start Command**: `python app.py`
5. Click **"Create Web Service"** và chờ deploy (5-10 phút)

**⚠️ Lưu ý quan trọng:** Render không có Chrome sẵn, nên cần cài trong build command. Code đã được tối ưu để tự động tìm Chrome trên server.

### Option 2: Deploy lên Heroku

1. **Cài đặt Heroku CLI**: [https://devcenter.heroku.com/articles/heroku-cli](https://devcenter.heroku.com/articles/heroku-cli)

2. **Tạo file `Procfile`**:
```
web: python app.py
```

3. **Tạo file `runtime.txt`** (nếu cần):
```
python-3.11.0
```

4. **Đăng nhập Heroku**:
```bash
heroku login
```

5. **Tạo app**:
```bash
heroku create your-app-name
```

6. **Thêm buildpacks cho Chrome** (quan trọng):
```bash
heroku buildpacks:add --index 1 heroku/google-chrome
heroku buildpacks:add --index 2 heroku/chromedriver
```

7. **Deploy**:
```bash
git push heroku main
```

8. **Mở app**:
```bash
heroku open
```

### Option 3: Deploy lên Render

1. Truy cập [Render](https://render.com)
2. Đăng ký/Đăng nhập
3. Click "New" → "Web Service"
4. Kết nối GitHub repository
5. Cấu hình:
   - **Name**: scribd-downloader
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python app.py`
6. Click "Create Web Service"

### Option 3: Deploy lên Railway

1. Truy cập [Railway](https://railway.app)
2. Đăng ký/Đăng nhập bằng GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Chọn repository
5. Thêm build command để cài Chrome (tương tự Render)
6. Railway sẽ tự động detect và deploy

### Option 4: Deploy lên VPS/Server

1. **SSH vào server**:
```bash
ssh user@your-server-ip
```

2. **Clone repository**:
```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
cd YOUR_REPO_NAME
```

3. **Cài đặt dependencies**:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

4. **Chạy với Gunicorn** (khuyến nghị):
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

5. **Hoặc dùng systemd service** (tùy chọn):
Tạo file `/etc/systemd/system/scribd-downloader.service`:
```ini
[Unit]
Description=Scribd Downloader Web App
After=network.target

[Service]
User=your-user
WorkingDirectory=/path/to/your/app
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/gunicorn -w 4 -b 0.0.0.0:5000 app:app

[Install]
WantedBy=multi-user.target
```

Sau đó:
```bash
sudo systemctl enable scribd-downloader
sudo systemctl start scribd-downloader
```

## 📁 Cấu trúc Project

```
scribd-downloader/
├── app.py                 # Flask application chính
├── scribd_processor.py    # Module xử lý Scribd
├── requirements.txt       # Python dependencies
├── README.md             # Tài liệu hướng dẫn
├── .gitignore            # Git ignore file
├── templates/
│   └── index.html        # Giao diện web
└── static/
    ├── style.css         # CSS styles
    └── script.js         # JavaScript frontend
```

## 🔧 Cấu hình

### Environment Variables

Bạn có thể tạo file `.env` để cấu hình:

```env
PORT=5000
DEBUG=False
```

Trong `app.py`, thêm:
```python
from dotenv import load_dotenv
load_dotenv()
```

Và cài thêm: `pip install python-dotenv`

## ⚠️ Lưu ý

1. **ChromeDriver**: Ứng dụng cần ChromeDriver để hoạt động. Trên server, bạn có thể cần cài đặt Chrome và ChromeDriver.

2. **Headless Mode**: Ứng dụng chạy Chrome ở chế độ headless (không hiển thị cửa sổ).

3. **Performance**: Quá trình xử lý có thể mất vài phút tùy vào độ dài của tài liệu.

4. **Legal**: Đảm bảo bạn có quyền tải tài liệu từ Scribd theo điều khoản sử dụng.

## 🐛 Troubleshooting

### Lỗi ChromeDriver không tìm thấy

```bash
# Cài đặt ChromeDriver
# Windows: Tải từ https://chromedriver.chromium.org/
# Linux: 
sudo apt-get install chromium-chromedriver
```

### Lỗi khi deploy

- Kiểm tra `requirements.txt` có đầy đủ dependencies
- Đảm bảo Python version phù hợp
- Kiểm tra logs trên platform deploy

## 📝 License

MIT License - Tự do sử dụng và chỉnh sửa.

## 🤝 Đóng góp

Mọi đóng góp đều được chào đón! Hãy tạo Pull Request hoặc Issue.

## 📧 Liên hệ

Nếu có vấn đề, hãy tạo Issue trên GitHub repository.

---

Made with ❤️ by [Your Name]

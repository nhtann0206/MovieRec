# Hướng dẫn thiết lập MovieRecs

Tài liệu này hướng dẫn cách thiết lập và chạy hệ thống MovieRecs từ đầu.

## Yêu cầu hệ thống

- Python 3.9+ 
- Node.js 16+ và npm
- PostgreSQL 14+ với pgvector extension
- Git (tùy chọn, để clone repository)

## 1. Thiết lập cơ sở dữ liệu

### Cài đặt pgvector extension

Hệ thống yêu cầu PostgreSQL có extension pgvector để thực hiện tìm kiếm tương đồng vector.

#### Ubuntu/Debian:

```bash
# Cài đặt PostgreSQL dev package
sudo apt-get update
sudo apt-get install postgresql-server-dev-14

# Cài đặt pgvector
git clone https://github.com/pgvector/pgvector.git
cd pgvector
make
sudo make install
```

#### macOS (sử dụng Homebrew):

```bash
brew install pgvector
```

#### Windows:

Tải binary từ: https://github.com/pgvector/pgvector/releases

### Tạo cơ sở dữ liệu

```bash
# Kết nối tới PostgreSQL
psql -U postgres

# Tạo database và kích hoạt pgvector
\i scripts/create_database.sql

# Thoát
\q
```

## 2. Thiết lập môi trường

Tạo file `.env` trong thư mục gốc:

```bash
# Sao chép từ file mẫu
cp .env.example .env

# Chỉnh sửa file .env với cài đặt của bạn
# DATABASE_URL="postgresql://postgres:your_password@localhost:5432/movie_recommender"
# GEMINI_API_KEY="your_gemini_api_key"
# TMDB_API_KEY="your_tmdb_api_key"
# YOUTUBE_API_KEY="your_youtube_api_key"
# SECRET_KEY="your_secure_random_string"
```

## 3. Thiết lập Backend

```bash
# Tạo và kích hoạt môi trường ảo Python
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Cài đặt dependencies
pip install -r requirements.txt

# Khởi tạo cơ sở dữ liệu
python -m backend.database.init_db

# Chạy backend server
python backend/main.py
```

Backend server sẽ chạy tại: http://localhost:8000

Tài liệu API có thể truy cập tại: http://localhost:8000/docs

## 4. Thiết lập Frontend

Mở terminal mới và chạy:

```bash
# Di chuyển tới thư mục frontend
cd frontend

# Cài đặt dependencies
npm install

# Chạy development server
npm start
```

Frontend server sẽ chạy tại: http://localhost:3000

## 5. Crawl và Import dữ liệu phim

Mở terminal mới và chạy:

```bash
# Đảm bảo bạn đang ở thư mục gốc dự án
python run_pipeline.py --count 100
```

Lệnh này sẽ:
1. Crawl 100 phim phổ biến từ TMDb
2. Tìm trailer cho các phim này trên YouTube
3. Xử lý dữ liệu
4. Import vào cơ sở dữ liệu
5. Tạo vector embeddings cho việc gợi ý dựa trên nội dung

## 6. Script chạy tự động

Để tiện lợi, bạn có thể sử dụng script được cung cấp để chạy cả backend và frontend:

```bash
# Cấp quyền thực thi cho script
chmod +x scripts/run_system.sh

# Chạy hệ thống
./scripts/run_system.sh
```

## Maintenance Scripts

- **refresh_data.sh**: Refresh dữ liệu phim - crawl data mới nhất về
 `./scripts/refresh_data.sh [number_of_movies]`

- **scheduled_crawler.py**: For regular data refreshes without clearing existing data
 `python crawler/scheduled_crawler.py --count 100 --import-db`

## 7. Kiểm tra ứng dụng

1. Mở trình duyệt và truy cập http://localhost:3000
2. Đăng ký tài khoản mới
3. Duyệt phim và xem các gợi ý
4. Thêm phim vào lịch sử xem bằng cách nhấp vào chúng
5. Để lại đánh giá để cải thiện gợi ý cá nhân của bạn

## Xử lý sự cố

### Vấn đề kết nối cơ sở dữ liệu

- Kiểm tra PostgreSQL có đang chạy không: `pg_isready`
- Xác minh DATABASE_URL trong file .env đã chính xác
- Đảm bảo pgvector extension đã được cài đặt: `\dx` trong psql

### Vấn đề kết nối API

- Kiểm tra cả hai server đều đang chạy
- Xác minh REACT_APP_API_URL trong frontend/.env.development trỏ đến đúng URL backend
- Kiểm tra console trình duyệt về lỗi CORS

### Thiếu dữ liệu phim

- Đảm bảo TMDB_API_KEY và YOUTUBE_API_KEY hợp lệ
- Kiểm tra logs của crawler trong console
- Chạy lại pipeline crawler với `python run_pipeline.py --count 50`

## Triển khai với Docker

Nếu bạn quen thuộc với Docker, có thể sử dụng Docker Compose:

```bash
# Tạo và chạy các container
docker-compose up -d

# Hệ thống sẽ khả dụng tại:
# - Backend: http://localhost:8000
# - Frontend: http://localhost:3000
```

# 🎬 MovieRecs - Hệ thống Khuyến nghị Phim sử dụng AI

## 📌 Giới thiệu
MovieRecs là một hệ thống khuyến nghị phim thông minh, sử dụng trí tuệ nhân tạo để gợi ý phim phù hợp với sở thích của người dùng. Hệ thống kết hợp nhiều phương pháp hiện đại như tìm kiếm ngữ nghĩa, vector embedding, lọc dựa trên nội dung, lọc cộng tác và phân tích cảm xúc để tạo ra trải nghiệm cá nhân hóa.

## ✨ Tính năng chính

- **Semantic Search**: Tìm kiếm phim bằng ngôn ngữ tự nhiên thông qua vector embeddings
- **Gợi ý Cá nhân hóa**: Đề xuất phim dựa trên lịch sử xem và đánh giá 
- **Thư viện Phim Đa dạng**: Thông tin chi tiết về phim với trailer, diễn viên và đánh giá
- **Thuật toán Gợi ý Hybrid**: Kết hợp lọc theo nội dung và lọc cộng tác
- **Phân tích Cảm xúc**: Phân tích đánh giá để cải thiện độ chính xác của gợi ý
- **Trailer YouTube**: Xem trailer trực tiếp trong ứng dụng

## 🧠 Công nghệ sử dụng

### Backend
- **FastAPI**: Framework API hiệu năng cao
- **PostgreSQL + pgvector**: Cơ sở dữ liệu với hỗ trợ vector similarity search
- **SQLAlchemy ORM**: Thao tác với cơ sở dữ liệu
- **Google Gemini (gemini-embedding-001)**: Tạo vector embeddings và phân tích cảm xúc
- **JWT Authentication**: Xác thực và bảo mật

### Frontend
- **React.js**: Framework UI
- **Tailwind CSS**: Hệ thống styling hiện đại
- **Framer Motion**: Hiệu ứng và animation
- **Axios**: Giao tiếp HTTP với API

### Data Pipeline
- **Custom Crawlers**: Thu thập dữ liệu từ TMDb và YouTube
- **Vector Embeddings**: Tạo và lưu trữ vector representations
- **Sentiment Analysis**: Phân tích cảm xúc trong đánh giá

## 🚀 Bắt đầu nhanh

Xem [Hướng dẫn thiết lập](SETUP.md) để biết cách cài đặt và chạy hệ thống.

```bash
# Clone repository
git clone https://github.com/yourusername/movie-recommendation.git
cd movie-recommendation

# Thiết lập và chạy hệ thống
chmod +x scripts/run_system.sh
./scripts/run_system.sh
```

## 📊 Kiến trúc hệ thống

MovieRecs sử dụng kiến trúc 3 tầng hiện đại:

1. **Frontend Tier**: React SPA với Tailwind CSS
2. **Backend Tier**: FastAPI service
3. **Data Tier**: PostgreSQL với pgvector extension

Chi tiết về kiến trúc có thể tìm thấy tại [Tài liệu kiến trúc](Architecture.md).

## 📋 Luồng hoạt động

1. **Thu thập dữ liệu**: Crawl thông tin phim từ TMDb, trailer từ YouTube
2. **Xử lý dữ liệu**: Tạo vector embeddings, phân tích và chuẩn hóa dữ liệu
3. **Recommendation Engine**: Kết hợp content-based và collaborative filtering
4. **API Layer**: Cung cấp endpoints cho frontend
5. **UI**: Hiển thị gợi ý và cho phép người dùng tương tác với hệ thống

## 📁 Cấu trúc project

```
movie-recommendation/
├── backend/                      # FastAPI backend application
│   ├── api/
│   │   ├── endpoints/            # API route handlers
│   │   │   ├── movies.py
│   │   │   ├── users.py
│   │   │   ├── recommendations.py
│   │   │   ├── auth.py
│   │   │   └── __init__.py
│   │   ├── models/               # Pydantic models
│   │   │   ├── schema.py
│   │   │   └── __init__.py
│   │   ├── main.py               # API application definition
│   │   └── __init__.py
│   ├── config/                   # Configuration settings
│   │   ├── settings.py
│   │   └── __init__.py
│   ├── database/                 # Database definitions
│   │   ├── connection.py
│   │   ├── models.py
│   │   ├── crud.py
│   │   ├── init_db.py
│   │   ├── migrations/           # Alembic migrations
│   │   │   ├── README.md
│   │   │   ├── alembic.ini
│   │   │   └── versions/
│   │   └── __init__.py
│   ├── embeddings/               # Vector embeddings functionality
│   │   ├── embedder.py
│   │   ├── vector_store.py
│   │   └── __init__.py
│   ├── recommender/              # Recommendation algorithms
│   │   ├── hybrid_recommender.py
│   │   ├── content_based.py
│   │   ├── collaborative.py
│   │   ├── utils.py
│   │   └── __init__.py
│   ├── sentiment/                # Sentiment analysis with Gemini
│   │   ├── analyzer.py
│   │   └── __init__.py
│   ├── utils/                    # Helper utilities
│   │   ├── security.py
│   │   ├── helpers.py
│   │   ├── auth.py
│   │   └── __init__.py
│   ├── main.py                   # Backend entry point
│   └── __init__.py
├── crawler/                      # Data collection scripts
│   ├── tmdb_crawler.py
│   ├── youtube_crawler.py
│   ├── data_processor.py
│   ├── utils.py
│   └── __init__.py
├── data/                         # Data storage directories
│   ├── raw/                      # Raw data from APIs
│   │   ├── movies/
│   │   └── trailers/
│   ├── processed/                # Processed data ready for import
│   └── backups/                  # Backup data directory
├── frontend/                     # React frontend application
│   ├── public/                   # Static assets
│   ├── src/
│   │   ├── components/
│   │   │   ├── layout/           # Layout components
│   │   │   │   ├── Header.js
│   │   │   │   └── Footer.js
│   │   │   ├── ui/               # Reusable UI components
│   │   │   │   ├── MovieCard.js
│   │   │   │   ├── SearchBar.js
│   │   │   │   ├── MovieGrid.js
│   │   │   │   └── ReviewForm.js
│   │   │   └── ProtectedRoute.js
│   │   ├── contexts/
│   │   │   └── AuthContext.js
│   │   ├── layouts/
│   │   │   └── MainLayout.js
│   │   ├── pages/
│   │   │   ├── HomePage.js
│   │   │   ├── MovieDetailPage.js
│   │   │   ├── SearchPage.js
│   │   │   ├── ProfilePage.js
│   │   │   ├── LoginPage.js
│   │   │   ├── RegisterPage.js
│   │   │   └── NotFoundPage.js
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── App.js
│   │   └── index.js
│   ├── package.json
│   ├── tailwind.config.js
│   ├── .env.development
│   ├── Dockerfile
│   └── index.css
├── scripts                     # Utility scripts
├── .env.example                  # Environment variables template
├── .gitignore                    # Git ignore rules
├── docker-compose.yml           # Docker compose configuration
├── Dockerfile                   # Docker configuration
├── requirements.txt             # Python dependencies
├── run_pipeline.py              # Data pipeline script
├── LICENSE                      # Project license
├── README.md                    # Project overview
├── SETUP.md                     # Setup instructions
└── Architecture.md              # System architecture documentation
```

## 📖 Tài liệu tham khảo
- [Hướng dẫn thiết lập](SETUP.md)
- [Kiến trúc hệ thống](Architecture.md)

## Chạy project
```
chmod +x scripts/run_system.sh
./scripts/run_system.sh
```











Hệ thống gợi ý phim
===================

Tổng quan kiến trúc
-------------------

```
+----------------+      +----------------+     +----------------+
|                |      |                |     |                |
|   Frontend     | <--> |    Backend     | <-->|   Database     |
|   (React.js)   | HTTP |   (FastAPI)    | SQL | (PostgreSQL +  |
|                |      |                |     |   pgvector)    |
+----------------+      +----------------+     +----------------+
         ^                        |                          
         |                        v
         |              +---------------------+
         +------------> |   External APIs     |
                        | (TMDb, YouTube,     |
                        |  Gemini Embedding)  |
                        +---------------------+
```
Thành phần chính
----------------

### Frontend (React.js)

Frontend được xây dựng với React.js và Tailwind CSS, cung cấp giao diện người dùng trực quan và đáp ứng nhanh.

**Công nghệ chính:**

*   **React.js**: Xây dựng UI dựa trên component
    
*   **React Router**: Định tuyến và điều hướng
    
*   **Tailwind CSS**: Framework CSS tiện ích
    
*   **Framer Motion**: Animation và chuyển tiếp
    
*   **Axios**: HTTP client giao tiếp với API
    

**Cấu trúc frontend:**

*   **components/**: Các UI component tái sử dụng
    
*   **pages/**: Các trang chính của ứng dụng
    
*   **contexts/**: Quản lý trạng thái toàn cục
    
*   **services/**: Dịch vụ API và logic nghiệp vụ
    

### Backend (FastAPI)

Backend được xây dựng với FastAPI, cung cấp API hiệu suất cao với type hints và tài liệu tự động.

**Công nghệ chính:**

*   **FastAPI**: Framework API hiệu năng cao
    
*   **Pydantic**: Xác thực dữ liệu và serialization
    
*   **SQLAlchemy**: ORM cho thao tác cơ sở dữ liệu
    
*   **JWT**: Xác thực và bảo mật
    
*   **Google Gemini API**: Tạo vector embeddings và phân tích cảm xúc
    

**Cấu trúc backend:**

*   **api/**: API routes, endpoints và schemas
    
*   **database/**: Models, migrations và CRUD operations
    
*   **embeddings/**: Chức năng vector embedding
    
*   **recommender/**: Các thuật toán gợi ý
    
*   **sentiment/**: Phân tích cảm xúc
    

### Database (PostgreSQL + pgvector)

PostgreSQL được sử dụng làm cơ sở dữ liệu chính với extension pgvector để hỗ trợ tìm kiếm tương đồng vector.

**Schema chính:**

*   **movies**: Thông tin về phim
    
*   **users**: Thông tin người dùng
    
*   **movie\_reviews**: Đánh giá của người dùng về phim
    
*   **view\_history**: Lịch sử xem phim của người dùng
    
*   **search\_history**: Lịch sử tìm kiếm
    

### Pipeline dữ liệu

Pipeline dữ liệu thu thập và xử lý thông tin phim từ các nguồn bên ngoài:

1.  **Thu thập dữ liệu**: Crawl metadata phim từ TMDb API
    
2.  **Tìm trailer**: Tìm trailer phim trên YouTube
    
3.  **Tạo embeddings**: Sử dụng Google Gemini để tạo vector embeddings
    
4.  **Import dữ liệu**: Lưu trữ trong PostgreSQL và pgvector
    

### Thuật toán gợi ý

Hệ thống sử dụng nhiều thuật toán để tạo gợi ý cá nhân hóa:

1.  **Content-Based Filtering**:
    
    *   Sử dụng vector embeddings để tìm phim tương tự
        
    *   So khớp dựa trên đặc điểm phim: thể loại, diễn viên, nội dung
        
2.  **Collaborative Filtering**:
    
    *   Dựa trên hành vi của người dùng tương tự
        
    *   Phân tích rating, lịch sử xem
        
3.  **Hybrid Approach**:
    
    *   Kết hợp content-based và collaborative filtering
        
    *   Weighted blending để cân bằng giữa các phương pháp
        
4.  **Sentiment Analysis**:
    
    *   Phân tích cảm xúc trong đánh giá
        
    *   Điều chỉnh gợi ý dựa trên phản hồi cảm xúc
        

### Vector Search với pgvector

Tìm kiếm vector được thực hiện thông qua extension pgvector:

1.  **Vector Storage**:
    
    *   Mô tả phim được mã hóa thành vector embeddings
        
    *   Lưu trữ trong cột description\_embedding của bảng movies
        
2.  **Similarity Search**:
    
    *   Sử dụng toán tử cosine distance <=> của pgvector
        
    *   ORDER BY description\_embedding <=> query\_embedding
        
3.  **User Profile Vectors**:
    
    *   Profile người dùng được biểu diễn dưới dạng vector
        
    *   Kết hợp từ lịch sử xem và đánh giá
        

API Endpoints chính
-------------------

*   **/api/v1/movies/**
    
    *   GET / # Lấy danh sách phim
        
    *   GET /{movie\_id} # Lấy chi tiết phim
        
    *   POST /search # Tìm kiếm phim
        
*   **/api/v1/users/**
    
    *   POST / # Đăng ký người dùng mới
        
    *   GET /{user\_id} # Lấy thông tin người dùng
        
    *   POST /{user\_id}/reviews # Tạo đánh giá phim
        
    *   POST /{user\_id}/history # Thêm phim vào lịch sử xem
        
*   **/api/v1/recommendations/**
    
    *   GET /user/{user\_id} # Gợi ý cá nhân hóa
        
    *   GET /similar/{movie\_id} # Phim tương tự
        
    *   GET /trending # Phim thịnh hành
        
    *   GET /genre/{genre} # Gợi ý theo thể loại
        
*   **/api/v1/token** # Đăng nhập (JWT authentication)
    

Luồng dữ liệu
-------------

1.  **Dữ liệu vào hệ thống**:
    
    *   Crawl từ TMDb API
        
    *   Tìm trailer từ YouTube API
        
    *   Đánh giá và tương tác của người dùng
        
2.  **Xử lý dữ liệu**:
    
    *   Tạo vector embeddings với Gemini API
        
    *   Phân tích cảm xúc cho đánh giá
        
    *   Tính toán gợi ý
        
3.  **Dữ liệu ra hệ thống**:
    
    *   REST API endpoints cho frontend
        
    *   Danh sách phim được gợi ý
        
    *   Kết quả tìm kiếm
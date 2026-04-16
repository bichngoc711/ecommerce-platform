 
# E-COMMERCE MICROSERVICES PLATFORM

Hệ thống backend E-commerce với kiến trúc Microservices (10 services).



```bash
# 1. Clone và vào thư mục
git clone <repo-url>
cd ecommerce-platform

# 2. Khởi động toàn bộ services
docker-compose up -d

# 3. Đợi 30 giây, seed dữ liệu
docker-compose exec product_service python manage.py migrate
docker-compose exec product_service python manage.py seed_categories
docker-compose exec product_service python manage.py seed_brands
docker-compose exec product_service python manage.py seed_products

# 4. Kiểm tra
curl http://localhost/health


Service	Port	Mô tả
API Gateway	80	Nginx - điểm vào duy nhất
Discovery	8500	Consul - service discovery
Auth	8001	Đăng ký, đăng nhập, JWT
User	8002	Quản lý người dùng
Product	8003	Quản lý sản phẩm (DDD)
Cart	8004	Giỏ hàng
Order	8005	Đơn hàng
Payment	8006	Thanh toán
Inventory	8007	Tồn kho (Redis)
AI	5000	Chatbot, gợi ý sản phẩm
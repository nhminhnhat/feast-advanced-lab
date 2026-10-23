# Xây dựng theo cơ chế layer để tránh bị cài lại do cơ chế cài lại từ dưới lên


# Cài thư viện base (base image)
FROM python:3.12-slim
# tạo một thư mục riêng trong debian để không ảnh hưởng đến thư mục gốc
WORKDIR /app

# RUN pip install --no-cache-dir uv (cách cũ)

# Cài uv từ image của github container registry (ghcr) của astral
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/


COPY pyproject.toml uv.lock ./  

# copy file lock và cài đặt toàn bộ thư viện bên thứ 3 bỏ qua build prj
RUN uv sync --frozen --no-cache --no-install-project
# Để tránh phải tải lại thư viện để các bước lock trước app


# Bây giờ mới copy toàn bộ code
COPY . .
# đồng bộ prj với các thư viện đã cài sẵn
RUN uv sync --frozen --no-cache
# --frozen cài cố định không tự nâng cấp


EXPOSE 8000
# Dùng exec form thay vì shell để chạy PID 1 tránh bị lỗi tắt 
CMD ["uv", "run", "uvicorn", "api.app:app", "--host", "0.0.0.0", "--port", "8000"]
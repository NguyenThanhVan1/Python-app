
## Nhắn tin

Mục **Nhắn tin** lưu cuộc trò chuyện vào `messages.json` trên GitHub. Mỗi người
có thể nhập tên hiển thị, gửi tin nhắn và bấm **Làm mới tin nhắn** để xem tin
mới. Đây là kiểu chat gần thời gian thực bằng thao tác làm mới, không phải
WebSocket; GitHub phù hợp với cuộc trò chuyện nhỏ, không nên dùng cho dữ liệu
nhạy cảm hoặc lượng tin nhắn lớn.

## Cấu hình lưu album và tin nhắn trên GitHub

Ứng dụng dùng biến bí mật `GITHUB_TOKEN` để đọc và ghi album trong repository
này. Nếu chưa cấu hình, ảnh chỉ được lưu tạm trên máy chủ và có thể mất khi
ứng dụng khởi động lại.

1. Trên GitHub, tạo **fine-grained personal access token**, giới hạn quyền truy
   cập vào repository `NguyenThanhVan1/Python-app`, và cấp quyền
   **Contents: Read and write**.
2. Thêm token làm `GITHUB_TOKEN` theo cách phù hợp:
   - **Chạy local trên PowerShell:** đặt biến trong cửa sổ terminal đang chạy app:
     ```powershell
     $env:GITHUB_TOKEN = "github_pat_..."
     streamlit run app.py
     ```
     Hoặc tạo thư mục `.streamlit` (nếu chưa có), rồi tạo file
     `.streamlit/secrets.toml`:
     ```toml
     GITHUB_TOKEN = "github_pat_..."
     ```
   - **Streamlit Community Cloud:** mở ứng dụng → **Settings** → **Secrets**,
     thêm:
     ```toml
     GITHUB_TOKEN = "github_pat_..."
     ```
3. Khởi động lại ứng dụng hoặc làm **Reboot app** sau khi cập nhật cấu hình.

Nếu thấy lỗi **HTTP 401**, token thường bị sai, hết hạn, đã bị thu hồi hoặc
chưa được ứng dụng nhận. Kiểm tra giá trị `GITHUB_TOKEN` và khởi động lại app.
Nếu token đã bị lộ, hãy thu hồi token đó trên GitHub và tạo token mới. Không
đưa token vào mã nguồn hoặc commit token lên repository.

# NHẬT KÝ THỰC HIỆN TUẦN 2

## Buổi làm việc ngày 23/12/2026

- **Thời gian bắt đầu:** Khoảng 13:00.
- **Tổng thời gian làm việc thực tế:** Khoảng 7 giờ.
- **Thời gian nghỉ:** Đã loại trừ thời gian ăn uống, tắm rửa và nghỉ ngơi.
- **Nội dung công việc:** Xây dựng Worker, cấu hình AWS, triển khai Docker và kiểm thử hệ thống.

### 1. Công việc đã thực hiện

1. Kiểm tra và hoàn thiện mã nguồn Worker.
2. Xây dựng Docker image cho Worker.
3. Tạo và cấu hình các dịch vụ AWS:
   - Amazon ECR: Lưu trữ Docker image.
   - Amazon SQS: Tiếp nhận yêu cầu xử lý.
   - Amazon DynamoDB: Lưu trạng thái và kết quả xử lý.
   - Amazon S3: Tạo nơi lưu trữ mã nguồn bài nộp.
   - Amazon ECS Fargate: Triển khai Worker.
   - Amazon CloudWatch: Theo dõi hoạt động và nhật ký hệ thống.
4. Triển khai Worker trên ECS Fargate.
5. Gửi thông điệp kiểm thử `healthcheck` thông qua SQS.
6. Kiểm tra kết quả xử lý trên CloudWatch và DynamoDB.
7. Chụp ảnh và sắp xếp các minh chứng thực hiện.

### 2. Phần việc có sự hỗ trợ của AI

- Hỗ trợ tạo và chỉnh sửa mã nguồn Worker.
- Hỗ trợ xây dựng Dockerfile và cấu trúc thông điệp SQS.
- Hỗ trợ soạn tài liệu kỹ thuật và hướng dẫn xử lý lỗi.

### 3. Phần việc do sinh viên thực hiện

- Đọc, kiểm tra và đưa mã nguồn vào repository.
- Tự thực hiện build và kiểm thử Docker image.
- Trực tiếp tạo và cấu hình các dịch vụ AWS trên AWS Academy.
- Triển khai ECS Task và gửi thông điệp kiểm thử.
- Kiểm tra kết quả trên CloudWatch và DynamoDB.
- Thu thập ảnh minh chứng và sắp xếp các thư mục dự án.

### 4. Kết quả đạt được

Worker đã được triển khai trên ECS Fargate và xử lý thành công thông điệp kiểm thử `healthcheck` từ SQS. Kết quả xử lý được ghi nhận trên CloudWatch và trạng thái `COMPLETED` được lưu trong DynamoDB.

**Lưu ý:** Chưa thực hiện kiểm thử chức năng chấm bài bằng cách thực thi mã nguồn do người dùng gửi lên. Chức năng hiện tại chỉ xử lý các tác vụ kiểm thử an toàn.

# NHẬT KÝ THỰC HIỆN TUẦN 2

## Buổi làm việc ngày 23/12/2026

- **Thời gian bắt đầu:** Khoảng 10:00.
- **Thời gian kết thúc:** Khoảng 23:55.
- **Tổng thời gian làm việc thực tế:** Khoảng 10 giờ (đã trừ thời gian nghỉ khoảng 3–4 giờ).
- **Nội dung công việc:** Xây dựng Backend, hoàn thiện Worker, cấu hình AWS và kiểm thử luồng xử lý bài nộp.

### 1. Công việc đã thực hiện

1. Hoàn thiện mã nguồn Worker và xây dựng Docker image.
2. Tạo và cấu hình các dịch vụ AWS:
   - Amazon ECR: Lưu trữ Docker image.
   - Amazon SQS: Tiếp nhận yêu cầu xử lý.
   - Amazon DynamoDB: Lưu trạng thái và kết quả xử lý.
   - Amazon S3: Lưu trữ mã nguồn bài nộp.
   - Amazon ECS Fargate: Triển khai Worker.
   - Amazon CloudWatch: Theo dõi hoạt động và nhật ký hệ thống.
3. Triển khai Worker trên ECS Fargate và kiểm tra hoạt động.
4. Gửi thông điệp `healthcheck` và `safe_demo` qua SQS, kiểm tra kết quả trong DynamoDB.
5. Xây dựng Backend bằng Flask, tổ chức mã nguồn thành các module.
6. Xây dựng các API:
   - `GET /api/health`: Kiểm tra trạng thái Backend.
   - `POST /api/submissions`: Tiếp nhận bài nộp.
   - `GET /api/submissions/<submission_id>`: Tra cứu trạng thái bài nộp.
7. Tích hợp Backend với S3, SQS và DynamoDB.
8. Kiểm thử API và xác minh luồng gửi bài từ Backend đến Worker.
9. Kiểm tra dữ liệu bài nộp được lưu trên S3, trạng thái và kết quả xử lý được cập nhật trong DynamoDB.
10. Thu thập ảnh minh chứng và cập nhật tài liệu dự án.

### 2. Phần việc có sự hỗ trợ của AI

- Hỗ trợ xây dựng và chỉnh sửa mã nguồn Worker, Backend Flask.
- Hỗ trợ thiết kế cấu trúc API và thông điệp SQS.
- Hỗ trợ viết Dockerfile, cấu hình AWS SDK và kết nối các dịch vụ AWS.
- Hỗ trợ soạn tài liệu kỹ thuật, checklist và hướng dẫn xử lý lỗi.

### 3. Phần việc do sinh viên thực hiện

- Trực tiếp thao tác trên máy tính, tạo cấu trúc thư mục và đưa mã nguồn vào repository.
- Thực hiện build Docker image và kiểm thử.
- Trực tiếp tạo, cấu hình và triển khai các dịch vụ AWS trên AWS Academy.
- Cấu hình môi trường Python và chạy Backend Flask.
- Gửi yêu cầu kiểm thử đến API bằng PowerShell.
- Kiểm tra kết quả trên CloudWatch, S3, SQS và DynamoDB.
- Thực hiện Git commit, push mã nguồn lên GitHub và thu thập ảnh minh chứng.

### 4. Git commit

Các commit liên quan đến quá trình thực hiện Week 2:

- `acdd983` – feat(week2): implement AWS grading worker prototype
- `e291ac5` – docs(week2): update implementation checklist
- `d179fde` – feat(week2): implement Flask backend API integration

### 5. Kết quả đạt được

- Worker được triển khai trên ECS Fargate và nhận, xử lý thông điệp từ SQS.
- Backend Flask hoạt động và các API kiểm thử thành công.
- Backend lưu mã nguồn bài nộp lên S3, tạo bản ghi trong DynamoDB và gửi thông điệp đến SQS.
- Worker xử lý tác vụ `safe_demo`, cập nhật trạng thái `COMPLETED` và kết quả phép tính mẫu `sum = 5` vào DynamoDB.
- Luồng kiểm thử từ Backend đến Worker đã được xác minh.

### 6. Hạn chế

- `safe_demo` chỉ thực hiện phép tính mẫu cố định, chưa phải chức năng chấm bài thực tế.
- Worker chưa đọc mã nguồn bài nộp từ S3.
- Chưa thực thi mã nguồn do người dùng gửi lên.
- Chưa tích hợp API Gateway.
- Môi trường sandbox bảo mật và cơ chế Dead Letter Queue (DLQ) chưa được hoàn thiện, kiểm chứng.

**Lưu ý:** Hệ thống hiện chỉ xử lý các tác vụ kiểm thử an toàn. Mã nguồn do người dùng gửi lên chưa được thực thi.

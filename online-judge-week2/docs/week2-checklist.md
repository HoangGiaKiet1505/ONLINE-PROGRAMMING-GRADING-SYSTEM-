# WEEK 2 CHECKLIST

## 1. AWS Infrastructure
- [x] Tạo ECR repository `oj-grading-worker` tại `us-east-1`.
- [x] Build Docker image và kiểm thử MOCK_MODE tại máy cá nhân.
- [x] Tạo SQS Standard Queue `oj-submission-queue`.
- [x] Tạo DynamoDB table `oj-submissions` với partition key `submission_id` kiểu String.
- [x] Tạo S3 bucket `oj-submissions-386611958170-us-east-1-an`.
- [x] Push Worker image lên ECR.
- [x] Kiểm tra quyền LabRole với S3 thông qua thao tác kiểm tra bucket, tải lên và xóa object.

## 2. Worker Deployment and Testing
- [x] Tạo ECS Task Definition `oj-worker-task`.
- [x] Triển khai Worker trên ECS Fargate.
- [x] Kiểm tra CloudWatch Logs và xác nhận Worker khởi động.
- [x] Gửi thông điệp `healthcheck` qua SQS.
- [x] Xác nhận Worker xử lý thành công và cập nhật trạng thái `COMPLETED` trong DynamoDB.
- [x] Kiểm thử `safe_demo` thông qua Backend và xác minh kết quả `sum = 5` trong DynamoDB.

## 3. API Contract and Backend Integration
- [x] Hoàn thiện API contract cho chức năng gửi và truy vấn bài nộp.
- [x] Xây dựng Backend bằng Flask.
- [x] Tích hợp Backend với S3, SQS và DynamoDB.
- [x] Kiểm thử API `GET /health`.
- [x] Kiểm thử API `POST /submissions`.
- [x] Kiểm thử API `GET /submissions/<submission_id>`.
- [x] Xác minh luồng gửi bài từ Backend đến Worker và cập nhật trạng thái `COMPLETED`.

## 4. Evidence and Documentation
- [x] Lưu ảnh minh chứng quá trình triển khai và kiểm thử.
- [x] Ghi nhật ký công việc thực tế trong `docs/week2-worklog.md`.
- [x] Ghi nhận các Git commit hash:
  - `acdd983`
  - `e291ac5`
  - `d179fde`
- [x] Đưa mã nguồn và tài liệu Week 2 lên GitHub.

## 5. Limitations
- Worker hiện chỉ xử lý hai loại tác vụ an toàn: `healthcheck` và `safe_demo`.
- `safe_demo` chỉ thực hiện phép tính mẫu cố định, chưa phải chức năng chấm bài thực tế.
- Worker chưa đọc mã nguồn bài nộp từ S3.
- Chưa thực thi mã nguồn do người dùng gửi lên.
- Chưa tích hợp API Gateway.
- Chưa cấu hình và kiểm thử Dead Letter Queue (DLQ).
- Môi trường sandbox bảo mật để thực thi mã nguồn chưa được hoàn thiện và kiểm chứng.

# 

# \# WEEK 2 CHECKLIST

# 

# \## 1. AWS Infrastructure

# 

# \- \[x] Tạo ECR repository `oj-grading-worker` tại `us-east-1`.

# \- \[x] Build Docker image và kiểm thử MOCK\_MODE tại máy cá nhân.

# \- \[x] Tạo SQS Standard Queue `oj-submission-queue`.

# \- \[x] Tạo DynamoDB table `oj-submissions` với partition key `submission\_id` kiểu String.

# \- \[x] Tạo S3 bucket `oj-submissions-386611958170-us-east-1-an`.

# \- \[x] Push Worker image lên ECR.

# 

# \## 2. Worker Deployment and Testing

# 

# \- \[x] Kiểm tra quyền LabRole thông qua các thao tác SQS và DynamoDB đã thực hiện thành công.

# \- \[x] Tạo ECS Task Definition `oj-worker-task`.

# \- \[x] Triển khai Worker trên ECS Fargate.

# \- \[x] Kiểm tra CloudWatch Logs và xác nhận Worker khởi động.

# \- \[x] Gửi thông điệp `healthcheck` qua SQS.

# \- \[x] Xác nhận Worker xử lý thành công và cập nhật trạng thái `COMPLETED` trong DynamoDB.

# \- \[ ] Gửi thông điệp `safe\_demo` trên AWS và xác minh kết quả phép tính trong DynamoDB.

# 

# \## 3. API Contract and Backend Integration

# 

# \- \[x] Tạo cấu trúc schema JSON cho thông điệp SQS.

# \- \[ ] Hoàn thiện API contract.

# \- \[ ] Tích hợp Backend với SQS.

# \- \[ ] Kiểm thử luồng gửi bài từ Backend đến Worker.

# 

# \## 4. Evidence and Documentation

# 

# \- \[x] Lưu ảnh minh chứng AWS trong thư mục `evidence/`.

# \- \[x] Ghi nhật ký công việc thực tế trong `docs/week2-worklog.md`.

# \- \[x] Ghi nhận Git commit hash: `acdd983`.

# \- \[x] Đưa mã nguồn và tài liệu Week 2 lên GitHub.

# 

# \## 5. Limitations

# 

# \- Worker hiện chỉ xử lý hai loại tác vụ an toàn: `healthcheck` và `safe\_demo`.

# \- Chưa thực thi mã nguồn do người dùng gửi lên.

# \- Chưa kiểm thử Worker đọc mã nguồn từ S3.

# \- Chưa hoàn thiện tích hợp Backend và API Gateway.

# \- Quyền truy cập S3 của LabRole chưa được kiểm chứng bằng thao tác thực tế.

# 




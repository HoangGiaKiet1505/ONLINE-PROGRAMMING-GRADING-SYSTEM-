# WEEK 2 - EVIDENCE

Thư mục này lưu các ảnh minh chứng quá trình xây dựng, triển khai và kiểm thử Online Programming Grading System trên AWS Academy.

## 1. Amazon ECR
| File | Nội dung |
|---|---|
| `week2-ecr-image.png.png` | Docker image được lưu trên ECR |

## 2. Amazon ECS Fargate
| File | Nội dung |
|---|---|
| `week2-ecs-task-definition.png` | ECS Task Definition |
| `week2-ecs-task-running.png` | ECS Task đang chạy |
| `week2-ecs-task-definition-revision-2.png` | Task Definition revision 2 |
| `week2-ecs-revision-2-running.png` | Revision 2 đang hoạt động |
| `week2-ecs-revision1-stopped-revision2-running.png` | Trạng thái các revision |
| `week2-ecs-revision2-worker-started.png` | Worker khởi động thành công |

## 3. Amazon SQS
| File | Nội dung |
|---|---|
| `week2-sqs-queue.png.png` | SQS Standard Queue |
| `week2-sqs-after-processing.png` | Queue sau khi xử lý thông điệp |
| `week2-revision2-sqs-healthcheck-completed.png` | Thông điệp healthcheck được xử lý |

## 4. Amazon DynamoDB
| File | Nội dung |
|---|---|
| `week2-dynamodb-table.png` | DynamoDB table |
| `week2-dynamodb-healthcheck-completed.png` | Bản ghi healthcheck COMPLETED |
| `week2-revision2-dynamodb-completed.png` | Kết quả Worker cập nhật |

## 5. Amazon S3
| File | Nội dung |
|---|---|
| `week2-s3-bucket.png` | S3 bucket |
| `week2-s3-bucket-empty.png` | Trạng thái bucket trong quá trình kiểm thử |
| `week2-backend-s3-source-upload.png` | Mã nguồn bài nộp được tải lên S3 |

## 6. Amazon CloudWatch
| File | Nội dung |
|---|---|
| `week2-cloudwatch-job-completed.png` | Nhật ký xử lý tác vụ trên CloudWatch |

## 7. Backend API
| File | Nội dung |
|---|---|
| `week2-backend-health.png` | Kiểm tra API health |
| `week2-backend-submit-success.png` | Gửi bài nộp thành công |
| `week2-backend-get-completed.png` | Truy vấn bài nộp có trạng thái COMPLETED |
| `week2-backend-dynamodb-result.png` | Kết quả xử lý được lưu trong DynamoDB |

## 8. Worker Testing
| File | Nội dung |
|---|---|
| `week2-worker-revised-test.png` | Kiểm thử Worker sau khi chỉnh sửa |

## Security Note
- Không lưu AWS Access Key, Secret Key, Session Token hoặc mật khẩu trong thư mục này.
- Worker hiện chỉ xử lý các tác vụ kiểm thử an toàn `healthcheck` và `safe_demo`.
- Hệ thống chưa thực thi mã nguồn do người dùng gửi lên.

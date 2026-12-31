# CHI TIẾT TRIỂN KHAI KỸ THUẬT – TUẦN 3

## 1. Tổng quan kiến trúc

Các dịch vụ AWS được sử dụng trong phạm vi triển khai tuần 3:

| Thành phần | Tên tài nguyên | Vai trò |
|---|---|---|
| API Gateway | `oj-week3-http-api` | Tiếp nhận HTTP request |
| Lambda | `oj-week3-backend` | Xử lý yêu cầu Backend |
| S3 | `oj-submissions-386611958170-us-east-1-an` | Lưu mã nguồn bài nộp |
| SQS | `oj-submission-queue` | Hàng đợi công việc |
| SQS DLQ | `oj-submission-dlq` | Lưu thông điệp lỗi theo redrive policy |
| DynamoDB | `oj-submissions` | Lưu trạng thái và kết quả bài nộp |
| ECS Cluster | `oj-cluster` | Môi trường chạy Worker |
| ECR | `oj-grading-worker:week3` | Lưu Docker image của Worker |

Khu vực AWS được sử dụng: `us-east-1`.

## 2. API Gateway và Backend Lambda

- API: `oj-week3-http-api`
- API ID: `ans0zvkt4b`
- Endpoint: `https://ans0zvkt4b.execute-api.us-east-1.amazonaws.com`
- Route: `$default`
- Lambda tích hợp: `oj-week3-backend`
- Runtime: Python 3.12
- Timeout: 30 giây
- Bộ nhớ: 256 MB
- IAM role được sử dụng trong môi trường lab: `LabRole`

Các endpoint ứng dụng được ghi nhận:

- `GET /api/health`
- `POST /api/submissions`
- `GET /api/submissions/{submission_id}`

API Gateway sử dụng route `$default` để chuyển tiếp yêu cầu đến Lambda. Cấu hình hiện tại phục vụ mục tiêu phát triển/thử nghiệm, chưa phải cấu hình bảo mật hoàn chỉnh cho hệ thống production.

## 3. Lưu trữ và truyền tải bài nộp

### 3.1. Amazon S3

Bucket lưu mã nguồn:

`oj-submissions-386611958170-us-east-1-an`

Backend lưu mã nguồn bài nộp vào S3 và thông tin tham chiếu được sử dụng trong thông điệp xử lý. Worker dựa vào thông tin này để tải đối tượng tương ứng.

### 3.2. Amazon SQS và DLQ

- Queue chính: `oj-submission-queue`
- Dead-Letter Queue: `oj-submission-dlq`
- `maxReceiveCount`: `3`

SQS cung cấp cơ chế hàng đợi bất đồng bộ giữa Backend và Worker. Với thông điệp không được xử lý thành công và tiếp tục được nhận lại, redrive policy có thể chuyển thông điệp sang DLQ sau số lần nhận tối đa được cấu hình.

Cần phân biệt:
- Một số dữ liệu không hợp lệ như JSON sai định dạng hoặc `ValueError` được Worker xóa trực tiếp theo logic hiện tại.
- Một số lỗi AWS được để lại để SQS thử lại.
- Do đó, không phải mọi lỗi đều tự động đi vào DLQ.

## 4. Worker trên ECS Fargate

### 4.1. Cấu hình

- ECS Cluster: `oj-cluster`
- Launch type: Fargate
- Task definition: `oj-worker-task:3`
- CPU: 0.25 vCPU
- Memory: 512 MiB
- Network mode: `awsvpc`
- Task role và execution role: `LabRole`
- Image: `386611958170.dkr.ecr.us-east-1.amazonaws.com/oj-grading-worker:week3`

Các biến môi trường được cấu hình:

| Biến | Giá trị/ý nghĩa |
|---|---|
| `AWS_REGION` | `us-east-1` |
| `DDB_TABLE` | Tên bảng DynamoDB |
| `SQS_QUEUE_URL` | URL hàng đợi SQS |
| `MOCK_MODE` | `false` |
| `S3_BUCKET` | Bucket lưu mã nguồn |
| `MAX_SOURCE_SIZE` | `102400` byte (100 KB) |

### 4.2. Luồng xử lý

1. Worker nhận thông điệp từ SQS bằng cơ chế long polling.
2. Đọc nội dung thông điệp và thông tin tham chiếu bài nộp.
3. Tải mã nguồn từ S3.
4. Kiểm tra kích thước mã nguồn, tối đa 102400 byte.
5. Kiểm tra nội dung có thể giải mã UTF-8.
6. Tính SHA-256 cho mã nguồn.
7. Xử lý loại tác vụ được hỗ trợ.
8. Cập nhật trạng thái/kết quả vào DynamoDB.
9. Xóa thông điệp SQS khi xử lý thành công.

Cấu hình nhận thông điệp hiện tại sử dụng visibility timeout 120 giây và nhận từng thông điệp.

### 4.3. Phạm vi tác vụ Worker

Worker hiện hỗ trợ:

- `healthcheck`: kiểm tra tình trạng hoạt động.
- `safe_demo`: tính tổng các giá trị trong `demoValues`.

Worker chưa thực thi nội dung mã nguồn Python/C++ lấy từ S3. Việc tải và kiểm tra mã nguồn không đồng nghĩa với việc mã nguồn đã được biên dịch hoặc chạy.

## 5. Sandbox thử nghiệm cục bộ

### 5.1. Cấu trúc

```text
sandbox/
├── test-cases/
│   ├── test_compile_error.json
│   ├── test_cpp.json
│   ├── test_output_limit.json
│   ├── test_python.json
│   └── test_timeout.json
├── Dockerfile
├── limits.py
└── runner.py
```

### 5.2. Docker image

- Image: `oj-sandbox:week3`
- Base image: `python:3.12-slim`
- Cài đặt trình biên dịch `g++`.
- Tạo người dùng không phải root với UID `10001`.
- Entry point: `python /app/runner.py`.

### 5.3. Giới hạn tài nguyên

Các giới hạn trong `limits.py`:

| Thông số | Giá trị |
|---|---:|
| Kích thước mã nguồn | 100 KB |
| Kích thước đầu ra | 1 MB |
| CPU time | 5 giây |
| Wall-clock time | 10 giây |
| Bộ nhớ | 256 MB |
| Số tiến trình | 32 |
| Ngôn ngữ hỗ trợ trong thử nghiệm | Python, C++ |

Runner sử dụng `resource.setrlimit` để áp dụng các giới hạn hệ điều hành như CPU, address space, kích thước tệp đầu ra, số tiến trình và core dump.

### 5.4. Tham số chạy Docker thử nghiệm

Các lần chạy kiểm thử sử dụng các giới hạn tương ứng:

```powershell
docker run --rm `
  --memory=256m `
  --memory-swap=256m `
  --cpus=0.5 `
  --pids-limit=32 `
  --read-only `
  --tmpfs /tmp:rw,exec,nosuid,nodev,size=16m `
  --network none `
  oj-sandbox:week3
```

`exec` trong cấu hình tmpfs cho phép chạy tệp thực thi C++ được biên dịch trong `/tmp`. Nếu dùng `noexec`, chương trình nhị phân có thể không chạy được từ thư mục này.

### 5.5. Kết quả thử nghiệm

| Kiểm thử | Kết quả |
|---|---|
| Python hợp lệ | `ACCEPTED`, stdout `30` |
| C++ hợp lệ | `ACCEPTED`, stdout `30` |
| Lỗi biên dịch | `COMPILE_ERROR` |
| Vượt đầu ra | `OUTPUT_LIMIT_EXCEEDED` |
| Vượt thời gian | `TIME_LIMIT_EXCEEDED` |
| Vượt bộ nhớ | `MEMORY_LIMIT_EXCEEDED` |
| Cô lập mạng | Kết nối bị chặn, chương trình nhận `OSError` |

Ở kiểm thử mạng, chương trình bắt ngoại lệ và in thông báo `NETWORK_BLOCKED: OSError`; vì chương trình kết thúc bình thường sau khi xử lý ngoại lệ nên trạng thái runner là `ACCEPTED`. Kết quả này xác nhận lần thử kết nối bị chặn, không phải kết nối thành công.

## 6. Giới hạn kiến trúc và lưu ý bảo mật

Sandbox hiện chỉ được chạy trong Docker cục bộ. Nó chưa được Worker ECS gọi đến và chưa có quy trình tạo môi trường thực thi riêng cho từng submission.

Không nên chạy mã nguồn không tin cậy trực tiếp bên trong Worker hiện tại. Worker có quyền truy cập các dịch vụ AWS thông qua IAM role `LabRole`; vì vậy cần giữ tách biệt giữa thành phần điều phối công việc và môi trường chạy mã người dùng.

Hướng thiết kế tiếp theo có thể là khởi chạy một ECS Fargate task riêng cho từng submission, với quyền IAM tối thiểu, mạng bị hạn chế, giới hạn CPU/bộ nhớ/thời gian và cơ chế thu hồi tài nguyên sau khi hoàn tất. Đây là định hướng cần nghiên cứu và triển khai thêm, không phải chức năng đã hoàn thành trong tuần 3.

## 7. Tài nguyên và cấu hình quan trọng

| Loại | Tên/giá trị |
|---|---|
| AWS Region | `us-east-1` |
| API Gateway ID | `ans0zvkt4b` |
| Lambda | `oj-week3-backend` |
| S3 bucket | `oj-submissions-386611958170-us-east-1-an` |
| SQS queue | `oj-submission-queue` |
| DLQ | `oj-submission-dlq` |
| DynamoDB table | `oj-submissions` |
| ECS cluster | `oj-cluster` |
| Task definition | `oj-worker-task:3` |
| ECR image | `oj-grading-worker:week3` |
| Sandbox image cục bộ | `oj-sandbox:week3` |

Không đưa khóa truy cập, secret hoặc thông tin xác thực vào tài liệu hay Git repository.

# CHI TIẾT TRIỂN KHAI KỸ THUẬT – TUẦN 3

## 1. Tổng quan kiến trúc

| Thành phần | Tên tài nguyên | Vai trò |
|---|---|---|
| API Gateway | `oj-week3-http-api` | Tiếp nhận HTTP request |
| Lambda | `oj-week3-backend` | Xử lý yêu cầu Backend |
| S3 | `oj-submissions-386611958170-us-east-1-an` | Lưu mã nguồn bài nộp |
| SQS | `oj-submission-queue` | Hàng đợi công việc |
| SQS DLQ | `oj-submission-dlq` | Lưu thông điệp lỗi theo redrive policy |
| DynamoDB | `oj-submissions` | Lưu trạng thái và kết quả |
| ECS Cluster | `oj-cluster` | Chạy Worker |
| ECR image | `oj-grading-worker:week3` | Image Worker |

AWS Region: `us-east-1`.

## 2. API Gateway và Lambda

- API name: `oj-week3-http-api`
- API ID: `ans0zvkt4b`
- Endpoint: `https://ans0zvkt4b.execute-api.us-east-1.amazonaws.com`
- Route: `$default`
- Lambda integration: `oj-week3-backend`
- Runtime: Python 3.12
- Timeout: 30 giây
- Memory: 256 MB
- IAM role trong môi trường lab: `LabRole`

Các endpoint ứng dụng được ghi nhận:

- `GET /api/health`
- `POST /api/submissions`
- `GET /api/submissions/{submission_id}`

API Gateway dùng route `$default` để chuyển tiếp request đến Lambda. Cấu hình hiện tại phục vụ prototype, chưa phải cấu hình production hoàn chỉnh.

## 3. S3, SQS và DynamoDB

### 3.1. Amazon S3

Bucket:

`oj-submissions-386611958170-us-east-1-an`

Backend lưu mã nguồn bài nộp trên S3 và gửi thông tin tham chiếu trong thông điệp xử lý. Worker sử dụng thông tin này để tải đối tượng tương ứng.

### 3.2. Amazon SQS và DLQ

- Queue chính: `oj-submission-queue`
- DLQ: `oj-submission-dlq`
- `maxReceiveCount`: `3`

SQS đảm nhiệm truyền tải công việc bất đồng bộ từ Backend đến Worker. Redrive policy chuyển thông điệp sang DLQ khi thỏa điều kiện retry. Theo logic hiện tại, một số dữ liệu sai định dạng hoặc `ValueError` bị xóa trực tiếp; một số lỗi AWS được để lại để SQS thử lại.

### 3.3. DynamoDB

Bảng `oj-submissions` lưu trạng thái và kết quả xử lý bài nộp. Worker cập nhật bản ghi sau khi xử lý tác vụ được hỗ trợ.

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

Biến môi trường:

| Biến | Giá trị/ý nghĩa |
|---|---|
| `AWS_REGION` | `us-east-1` |
| `DDB_TABLE` | Tên bảng DynamoDB |
| `SQS_QUEUE_URL` | URL hàng đợi SQS |
| `MOCK_MODE` | `false` |
| `S3_BUCKET` | Bucket mã nguồn |
| `MAX_SOURCE_SIZE` | `102400` byte |

### 4.2. Luồng xử lý Worker

1. Nhận thông điệp SQS bằng long polling.
2. Đọc payload và thông tin tham chiếu bài nộp.
3. Tải mã nguồn từ S3.
4. Kiểm tra kích thước tối đa 102400 byte.
5. Kiểm tra UTF-8.
6. Tính SHA-256.
7. Xử lý loại tác vụ được hỗ trợ.
8. Cập nhật trạng thái/kết quả vào DynamoDB.
9. Xóa thông điệp SQS khi xử lý thành công.

Cấu hình nhận thông điệp được ghi nhận sử dụng visibility timeout 120 giây và nhận từng thông điệp.

### 4.3. Phạm vi tác vụ

- `healthcheck`: kiểm tra hoạt động Worker.
- `safe_demo`: tính tổng các giá trị trong `demoValues`.

Worker chưa biên dịch hoặc thực thi mã nguồn Python/C++ lấy từ S3. Tải và kiểm tra mã nguồn không đồng nghĩa với thực thi mã nguồn.

## 5. Sandbox Docker cục bộ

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

### 5.2. Image và người dùng

- Image: `oj-sandbox:week3`
- Base image: `python:3.12-slim`
- Cài đặt `g++`.
- Người dùng container: `sandboxuser`, UID `10001`.
- Entry point: `python /app/runner.py`.

Kết quả kiểm tra:

```text
Config.User: "10001"
uid=10001(sandboxuser) gid=999(sandboxuser) groups=999(sandboxuser)
```

Điều này xác nhận container được kiểm tra chạy bằng người dùng không phải root.

### 5.3. Giới hạn tài nguyên

| Thông số | Giá trị |
|---|---:|
| Kích thước mã nguồn | 100 KB |
| Kích thước đầu ra | 1 MB |
| CPU time | 5 giây |
| Wall-clock time | 10 giây |
| Bộ nhớ | 256 MB |
| Số tiến trình | 32 |
| Ngôn ngữ thử nghiệm | Python, C++ |

Runner sử dụng `resource.setrlimit` để áp dụng giới hạn CPU, address space, kích thước file đầu ra, số tiến trình và core dump.

### 5.4. Tham số Docker

Các lần chạy kiểm thử sử dụng cấu hình giới hạn tương ứng:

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

- `--network none`: cô lập mạng container.
- `--memory=256m` và `--memory-swap=256m`: giới hạn bộ nhớ.
- `--cpus=0.5`: giới hạn CPU.
- `--pids-limit=32`: giới hạn số tiến trình.
- `--read-only`: root filesystem chỉ đọc.
- `/tmp` dùng tmpfs; tùy chọn `exec` cần thiết cho việc chạy binary C++ được biên dịch tại đây.

### 5.5. Kiểm tra biến môi trường và mount

Image được kiểm tra bằng:

```powershell
docker image inspect oj-sandbox:week3 --format '{{json .Config.Env}}'
```

Kết quả chỉ hiển thị các biến môi trường thông thường như `PATH`, `LANG`, `PYTHON_VERSION`, `TMPDIR`; không có biến AWS credentials trong danh sách.

Container được chạy để kiểm tra biến môi trường bằng:

```powershell
docker run --rm --network none --entrypoint /bin/sh oj-sandbox:week3 -c "env"
```

Kết quả không có biến AWS credentials hoặc AWS profile.

Kiểm tra user:

```powershell
docker image inspect oj-sandbox:week3 --format '{{json .Config.User}}'
docker run --rm --network none --entrypoint /bin/sh oj-sandbox:week3 -c "id"
```

Kết quả lần lượt là `"10001"` và `uid=10001(sandboxuser)`.

Kiểm tra mount của container được tạo để kiểm tra:

```powershell
docker inspect $(docker create oj-sandbox:week3) --format '{{json .Mounts}}'
```

Kết quả:

```text
[]
```

Kết quả trên cho biết container được tạo bằng lệnh kiểm tra không có volume mount.

### 5.6. Phạm vi kết luận bảo mật

Các kiểm tra trên xác nhận những điểm cụ thể sau đối với image/container Docker cục bộ đã kiểm tra:

- Chạy bằng UID 10001, không phải root.
- Không phát hiện AWS credentials trong biến môi trường.
- Container được kiểm tra không có volume mount.
- Các lần chạy thử nghiệm sử dụng `--network none`.
- Có giới hạn CPU, bộ nhớ, thời gian, số tiến trình và đầu ra.

Không nên kết luận đây là kiểm toán bảo mật toàn diện hoặc khẳng định mọi đường truy cập AWS đều bất khả thi. Sandbox chưa được triển khai dưới dạng ECS task, chưa được tích hợp với Worker và chưa có một quy trình triển khai production riêng.

## 6. Kết quả kiểm thử Sandbox

| Trường hợp | Kết quả |
|---|---|
| Python hợp lệ | `ACCEPTED`, stdout `30` |
| C++ hợp lệ | `ACCEPTED`, stdout `30` |
| Lỗi biên dịch | `COMPILE_ERROR` |
| Vượt giới hạn đầu ra | `OUTPUT_LIMIT_EXCEEDED` |
| Vượt giới hạn thời gian | `TIME_LIMIT_EXCEEDED` |
| Vượt giới hạn bộ nhớ | `MEMORY_LIMIT_EXCEEDED` |
| Kiểm tra mạng | Kết nối bị chặn, chương trình nhận `OSError` |

Trong kiểm thử mạng, chương trình bắt ngoại lệ và in `NETWORK_BLOCKED: OSError`; runner trả trạng thái `ACCEPTED` vì chương trình kết thúc bình thường sau khi xử lý ngoại lệ. Điều này không có nghĩa là mạng được truy cập thành công.

## 7. Sử dụng AI trong quá trình triển khai

Nhóm sử dụng ChatGPT để hỗ trợ giải thích kiến trúc AWS, rà soát và giải thích code, phân tích lỗi, gợi ý tình huống kiểm thử Sandbox và hỗ trợ biên soạn tài liệu.

Nhóm trực tiếp thực hiện các thao tác triển khai trên môi trường phát triển/AWS, chạy Docker, thực hiện lệnh kiểm tra, chạy test case và đối chiếu log/kết quả. Các gợi ý của AI được xem là tài liệu hỗ trợ và cần được kiểm tra trước khi áp dụng; nội dung AI không thay thế bằng chứng triển khai thực tế.

## 8. Hạn chế và định hướng tiếp theo

1. Sandbox mới chạy cục bộ, chưa tích hợp Worker ECS.
2. Worker chưa thực thi mã nguồn tùy ý của người dùng.
3. Cần nghiên cứu triển khai một Fargate task riêng cho mỗi submission hoặc một kiến trúc cô lập phù hợp.
4. Cần hoàn thiện xác thực API, phân quyền IAM và nguyên tắc least privilege.
5. Cần bổ sung kiểm thử end-to-end, giám sát và xử lý lỗi.

Không chạy mã nguồn không tin cậy trực tiếp trong Worker hiện tại. Worker có quyền truy cập dịch vụ AWS qua `LabRole`; môi trường thực thi mã người dùng cần được tách biệt và cấp quyền tối thiểu.

## 9. Thông tin tài nguyên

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

Không lưu khóa truy cập, secret hoặc thông tin xác thực trong Git repository.

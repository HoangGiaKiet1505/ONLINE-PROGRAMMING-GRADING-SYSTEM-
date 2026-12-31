# BÁO CÁO TIẾN ĐỘ DỰ ÁN – TUẦN 3

## 1. Thông tin chung

- **Tên dự án:** Online Programming Grading System (Online Judge)
- **Tuần thực hiện:** Tuần 3
- **Ngày ghi nhận công việc:** 31/12/2026
- **Thời gian làm việc được ghi nhận:** 13:00–23:00
- **Nhánh triển khai:** `week3-implementation`, `week3-sandbox`; các thay đổi đã được hợp nhất vào `main`.

## 2. Mục tiêu tuần 3

Tiếp tục hoàn thiện kiến trúc xử lý bài nộp trên AWS dựa trên kết quả tuần 2, tập trung vào các mục tiêu:

1. Bổ sung API Gateway để tiếp nhận yêu cầu từ bên ngoài.
2. Hoàn thiện Backend chạy trên AWS Lambda và kết nối với các dịch vụ lưu trữ, hàng đợi.
3. Bổ sung luồng tải mã nguồn bài nộp từ Amazon S3 cho Worker.
4. Cấu hình Dead-Letter Queue (DLQ) để tiếp nhận thông điệp không xử lý thành công sau số lần thử lại cho phép.
5. Xây dựng Sandbox thử nghiệm cục bộ bằng Docker, áp dụng giới hạn tài nguyên và kiểm tra một số tình huống thực thi.
6. Ghi nhận kết quả, cập nhật tài liệu và đẩy mã nguồn lên GitHub.

## 3. Các công việc đã thực hiện

### 3.1. Tích hợp API Gateway và Lambda

- Tạo HTTP API trên Amazon API Gateway với tên `oj-week3-http-api`.
- Cấu hình route `$default` kết nối đến Lambda `oj-week3-backend`.
- Backend Lambda sử dụng Python 3.12.
- API tiếp nhận yêu cầu gửi bài và trả về phản hồi theo luồng đã cấu hình.

Các endpoint được thiết kế/ghi nhận trong Backend:

| Phương thức | Endpoint | Mục đích |
|---|---|---|
| GET | `/api/health` | Kiểm tra trạng thái Backend |
| POST | `/api/submissions` | Tiếp nhận bài nộp |
| GET | `/api/submissions/{submission_id}` | Tra cứu trạng thái bài nộp |

API Gateway hiện sử dụng cấu hình phù hợp cho môi trường prototype; chưa cấu hình cơ chế xác thực người dùng hoàn chỉnh.

### 3.2. Tích hợp S3, SQS và DynamoDB

- Sử dụng Amazon S3 để lưu mã nguồn bài nộp.
- Sử dụng Amazon SQS làm hàng đợi chuyển công việc đến Worker.
- Sử dụng DynamoDB để lưu trạng thái và kết quả xử lý bài nộp.
- Worker nhận thông điệp từ SQS, đọc thông tin bài nộp và tải mã nguồn tương ứng từ S3.
- Worker kiểm tra kích thước mã nguồn tối đa 100 KB, kiểm tra nội dung UTF-8 và tính SHA-256.
- Sau khi xử lý tác vụ hợp lệ, Worker cập nhật thông tin vào DynamoDB và xóa thông điệp đã xử lý thành công khỏi SQS.

Trong phạm vi hiện tại, Worker chỉ hỗ trợ hai loại tác vụ:
- `healthcheck`: kiểm tra hoạt động của Worker.
- `safe_demo`: thực hiện phép tính tổng trên danh sách `demoValues` được cung cấp.

`safe_demo` **không biên dịch hoặc thực thi mã nguồn do người dùng gửi lên**.

### 3.3. Cấu hình Dead-Letter Queue

- Tạo hàng đợi chính `oj-submission-queue`.
- Tạo hàng đợi lỗi `oj-submission-dlq`.
- Cấu hình redrive policy với `maxReceiveCount = 3`.
- Thông điệp không được xử lý thành công sau số lần nhận tối đa theo cấu hình có thể được chuyển sang DLQ.

Cơ chế này giúp tách các thông điệp gặp lỗi kéo dài khỏi hàng đợi chính để thuận tiện kiểm tra. Việc thông điệp có được chuyển sang DLQ hay không còn phụ thuộc vào loại lỗi và cách Worker xử lý lỗi: một số dữ liệu không hợp lệ bị xóa trực tiếp, trong khi lỗi AWS được để lại để SQS thử lại.

### 3.4. Xây dựng Sandbox cục bộ bằng Docker

Nhóm xây dựng môi trường Sandbox thử nghiệm cục bộ với Docker nhằm kiểm tra cách giới hạn tài nguyên khi chạy chương trình.

Các thành phần chính:
- `Dockerfile`: xây dựng image Sandbox, cài đặt Python và trình biên dịch C++.
- `runner.py`: tiếp nhận và xử lý yêu cầu chạy thử.
- `limits.py`: khai báo các giới hạn tài nguyên.
- `test-cases/`: chứa các dữ liệu kiểm thử.

Các giới hạn được thiết lập trong thử nghiệm:
- Kích thước mã nguồn tối đa: 100 KB.
- Kích thước đầu ra tối đa: 1 MB.
- Giới hạn CPU: 5 giây.
- Giới hạn thời gian thực thi tổng: 10 giây.
- Giới hạn bộ nhớ: 256 MB.
- Số tiến trình tối đa: 32.
- Ngôn ngữ thử nghiệm: Python và C++.

Container được chạy với các giới hạn Docker như bộ nhớ 256 MB, CPU 0.5, giới hạn tiến trình 32, filesystem chỉ đọc và thư mục `/tmp` dạng tmpfs. Kiểm thử cô lập mạng sử dụng `--network none`.

### 3.5. Kết quả kiểm thử Sandbox

| Trường hợp kiểm thử | Kết quả ghi nhận |
|---|---|
| Chương trình Python hợp lệ | `ACCEPTED`, đầu ra `30` |
| Chương trình C++ hợp lệ | `ACCEPTED`, đầu ra `30` |
| Lỗi biên dịch C++ | `COMPILE_ERROR` |
| Vượt giới hạn đầu ra | `OUTPUT_LIMIT_EXCEEDED` |
| Vượt giới hạn thời gian | `TIME_LIMIT_EXCEEDED` |
| Vượt giới hạn bộ nhớ | `MEMORY_LIMIT_EXCEEDED` |
| Thử kết nối mạng khi chạy container không có mạng | Kết nối bị chặn; chương trình nhận được ngoại lệ `OSError` |

Kết quả kiểm thử mạng cần được hiểu chính xác: chương trình thử kết nối đã nhận ngoại lệ do không có mạng và tự in thông báo `NETWORK_BLOCKED`; vì chương trình kết thúc theo cách xử lý ngoại lệ nên trạng thái tổng thể được ghi nhận là `ACCEPTED`. Điều này không có nghĩa là kết nối mạng thành công.

Tổng cộng có **7 trường hợp kiểm thử cục bộ** được thực hiện và đều cho kết quả phù hợp với mục tiêu kiểm thử.

## 4. Kiến trúc và luồng xử lý sau cập nhật

Luồng tổng quát:

1. Client gửi yêu cầu bài nộp đến API Gateway.
2. API Gateway chuyển yêu cầu đến Backend Lambda.
3. Backend xử lý thông tin bài nộp, lưu mã nguồn lên S3 và gửi thông điệp vào SQS theo luồng đã triển khai.
4. Worker trên ECS Fargate nhận thông điệp từ SQS.
5. Worker đọc mã nguồn từ S3, kiểm tra dữ liệu và xử lý loại tác vụ được hỗ trợ.
6. Worker cập nhật trạng thái/kết quả vào DynamoDB.
7. Thông điệp lỗi kéo dài có thể được chuyển sang DLQ theo redrive policy.

Sandbox Docker hiện là phần thử nghiệm riêng ở môi trường cục bộ, chưa nằm trong luồng thực thi của Worker trên ECS.

## 5. Bằng chứng triển khai

Các ảnh minh chứng được lưu trong `online-judge-week3/evidence/`:

| Mã | Tên tệp | Nội dung |
|---|---|---|
| W3-01 | `W3-01-cloudwatch-log-stream.png` | Log stream trên CloudWatch |
| W3-02 | `W3-02-worker-cloudwatch-logs.png` | Log hoạt động của Worker |
| W3-03 | `W3-03-worker-running.png` | Worker đang chạy |
| W3-04 | `W3-04-s3-source-upload.png` | Tải mã nguồn lên S3 |
| W3-05 | `W3-05-sqs-message-sent.png` | Gửi thông điệp vào SQS |
| W3-06 | `W3-06-sqs-message-sent-retry.png` | Minh chứng gửi/thử lại thông điệp |
| W3-07 | `W3-07-dynamodb-submission-result.png` | Kết quả bài nộp trên DynamoDB |
| W3-08 | `W3-08-s3-source-verified.png` | Kiểm tra mã nguồn trên S3 |
| W3-09 | `W3-09-dlq-redrive-policy.png` | Cấu hình redrive policy |
| W3-10 | `W3-10-dlq-message-transferred.png` | Thông điệp được chuyển vào DLQ |
| W3-11 | `W3-11-dynamodb-api-submission-completed.png` | Trạng thái xử lý bài nộp trên DynamoDB |
| W3-12 | `W3-12-cloudwatch-api-submission-completed.png` | Log xử lý API trên CloudWatch |
| W3-13 | `W3-13-sandbox-output-limit.png` | Kiểm thử giới hạn đầu ra |
| W3-14 | `W3-14-sandbox-time-limit.png` | Kiểm thử giới hạn thời gian |
| W3-15 | `W3-15-sandbox-memory-limit.png` | Kiểm thử giới hạn bộ nhớ |
| W3-16 | `W3-16-sandbox-network-isolation.png` | Kiểm thử cô lập mạng |
| W3-17 | `W3-17-sandbox-compile-error.png` | Kiểm thử lỗi biên dịch |

## 6. Kết quả đạt được

- Hoàn thành tích hợp API Gateway với Backend Lambda.
- Bổ sung luồng sử dụng S3, SQS và DynamoDB trong kiến trúc xử lý bài nộp.
- Cấu hình DLQ và chính sách chuyển thông điệp lỗi.
- Worker có khả năng đọc và kiểm tra mã nguồn lưu trên S3 đối với các tác vụ hiện được hỗ trợ.
- Xây dựng được Sandbox thử nghiệm cục bộ bằng Docker.
- Kiểm thử được các trường hợp hợp lệ, lỗi biên dịch, vượt giới hạn đầu ra, thời gian, bộ nhớ và cô lập mạng.
- Các thay đổi tuần 3 đã được hợp nhất vào nhánh `main`.

## 7. Hạn chế và vấn đề còn tồn tại

1. Sandbox mới chỉ chạy và được kiểm thử trên Docker cục bộ; chưa tích hợp vào Worker ECS.
2. Worker hiện chưa thực thi mã nguồn tùy ý do người dùng gửi lên. Hai tác vụ được hỗ trợ là `healthcheck` và `safe_demo`.
3. Chưa triển khai kiến trúc tạo một ECS Fargate task riêng cho từng bài nộp để thực thi mã không tin cậy.
4. API Gateway hiện chưa có cơ chế xác thực và phân quyền người dùng hoàn chỉnh.
5. Cần tiếp tục kiểm tra, hoàn thiện chính sách IAM, xử lý lỗi và cơ chế giám sát trước khi sử dụng trong môi trường thực tế.

**Lưu ý an toàn:** Không đưa mã nguồn không tin cậy vào Worker hiện tại để thực thi. Việc thực thi mã người dùng cần được tách biệt trong môi trường Sandbox riêng với giới hạn và quyền truy cập được kiểm soát.

## 8. Định hướng công việc tiếp theo

- Nghiên cứu và thiết kế cách khởi chạy Sandbox riêng cho từng bài nộp.
- Tích hợp luồng thực thi mã nguồn vào kiến trúc tổng thể sau khi có môi trường cô lập phù hợp.
- Hoàn thiện kiểm tra kết quả theo test case và chuẩn hóa trạng thái chấm bài.
- Bổ sung xác thực, phân quyền và rà soát IAM.
- Kiểm thử end-to-end toàn bộ luồng từ API đến kết quả chấm bài.
- Cập nhật tài liệu triển khai và bổ sung ảnh minh chứng cho các chức năng mới.

## 9. Lịch sử Git

Các thay đổi tuần 3 đã được hợp nhất vào `main` thông qua hai Pull Request:

| Commit | Nội dung |
|---|---|
| `90878a2` | `feat(week3): integrate API Gateway, S3, SQS and DLQ` |
| `b3c9cee` | Merge Pull Request #1 – `week3-implementation` |
| `e7137d3` | `feat(week3): add secure sandbox execution and tests` |
| `1e27c50` | Merge Pull Request #2 – `week3-sandbox` |

## 10. Kết luận

Trong tuần 3, nhóm đã mở rộng kiến trúc Online Judge trên AWS bằng cách tích hợp API Gateway, Lambda, S3, SQS, DLQ và DynamoDB. Song song đó, nhóm đã xây dựng Sandbox thử nghiệm cục bộ bằng Docker và kiểm tra các giới hạn tài nguyên cơ bản. Tuy nhiên, Sandbox chưa được tích hợp vào Worker ECS và hệ thống chưa thực thi mã nguồn tùy ý của người dùng. Đây là nội dung cần tiếp tục hoàn thiện ở giai đoạn tiếp theo.

# BÁO CÁO TIẾN ĐỘ DỰ ÁN – TUẦN 3

## 1. Thông tin chung

- **Tên dự án:** Online Programming Grading System (Online Judge)
- **Tuần thực hiện:** Tuần 3
- **Ngày làm việc được ghi nhận trong nhật ký:** 31/12/2026
- **Khung thời gian được ghi nhận:** 13:00–23:00
- **Nhánh tích hợp:** `main`

## 2. Mục tiêu tuần 3

Theo định hướng công việc của dự án, nhóm tập trung vào các nội dung:

1. Xây dựng và kiểm thử Sandbox an toàn với cô lập mạng, không truyền AWS credentials vào container và giới hạn tài nguyên.
2. Cập nhật Worker để đọc mã nguồn bài nộp từ Amazon S3.
3. Tích hợp API Gateway với Backend Lambda.
4. Bổ sung Dead-Letter Queue (DLQ) cho hàng đợi xử lý bài nộp.
5. Kiểm thử các thành phần, ghi nhận bằng chứng và cập nhật tài liệu.

## 3. Công việc đã thực hiện

### 3.1. Tích hợp API Gateway và Lambda

- Tạo HTTP API `oj-week3-http-api`.
- API ID: `ans0zvkt4b`.
- Cấu hình route `$default` kết nối đến Lambda `oj-week3-backend`.
- Lambda sử dụng Python 3.12, timeout 30 giây và bộ nhớ 256 MB.
- Endpoint được thiết kế/ghi nhận trong Backend:

| Phương thức | Endpoint | Mục đích |
|---|---|---|
| GET | `/api/health` | Kiểm tra trạng thái Backend |
| POST | `/api/submissions` | Tiếp nhận bài nộp |
| GET | `/api/submissions/{submission_id}` | Tra cứu trạng thái bài nộp |

API Gateway được cấu hình phục vụ môi trường prototype. Cơ chế xác thực và phân quyền người dùng hoàn chỉnh chưa nằm trong phạm vi đã hoàn thành.

### 3.2. Worker đọc mã nguồn từ S3

Các dịch vụ liên quan:

- S3 bucket: `oj-submissions-386611958170-us-east-1-an`
- SQS queue: `oj-submission-queue`
- DynamoDB table: `oj-submissions`
- ECS cluster: `oj-cluster`
- Worker task definition: `oj-worker-task:3`

Luồng xử lý của Worker:

1. Nhận thông điệp từ SQS bằng cơ chế long polling.
2. Đọc thông tin bài nộp trong thông điệp.
3. Tải đối tượng mã nguồn tương ứng từ S3.
4. Kiểm tra kích thước mã nguồn, tối đa 102400 byte (100 KB).
5. Kiểm tra nội dung có thể giải mã UTF-8.
6. Tính SHA-256 cho mã nguồn.
7. Xử lý loại tác vụ được hỗ trợ và cập nhật trạng thái/kết quả vào DynamoDB.
8. Xóa thông điệp khỏi SQS khi xử lý thành công.

Worker hiện hỗ trợ hai loại tác vụ:

- `healthcheck`: kiểm tra hoạt động của Worker.
- `safe_demo`: tính tổng các giá trị `demoValues` mẫu.

**Giới hạn cần nêu rõ:** Worker có đọc và kiểm tra mã nguồn từ S3 nhưng chưa biên dịch hoặc thực thi mã nguồn tùy ý do người dùng gửi lên.

### 3.3. Tích hợp SQS và Dead-Letter Queue

- Hàng đợi chính: `oj-submission-queue`.
- Hàng đợi lỗi: `oj-submission-dlq`.
- Redrive policy: `maxReceiveCount = 3`.

DLQ hỗ trợ tách các thông điệp không xử lý thành công sau số lần nhận tối đa theo cấu hình khỏi hàng đợi chính.

Theo logic Worker hiện tại, một số dữ liệu không hợp lệ (ví dụ JSON sai định dạng hoặc `ValueError`) được xóa trực tiếp; một số lỗi AWS được để lại để SQS thử lại. Vì vậy, không phải mọi lỗi đều tự động được chuyển vào DLQ.

### 3.4. Xây dựng Sandbox cục bộ bằng Docker

Nhóm xây dựng image `oj-sandbox:week3` dựa trên `python:3.12-slim`, cài đặt trình biên dịch C++ và tạo người dùng không phải root với UID `10001`.

Các tệp chính:

- `Dockerfile`: định nghĩa image Sandbox.
- `runner.py`: tiếp nhận và xử lý yêu cầu chạy thử.
- `limits.py`: khai báo giới hạn tài nguyên.
- `test-cases/`: lưu các dữ liệu kiểm thử.

Các giới hạn được thiết lập trong thử nghiệm:

| Thông số | Giá trị |
|---|---:|
| Kích thước mã nguồn tối đa | 100 KB |
| Kích thước đầu ra tối đa | 1 MB |
| CPU time | 5 giây |
| Wall-clock time | 10 giây |
| Bộ nhớ | 256 MB |
| Số tiến trình tối đa | 32 |
| Ngôn ngữ thử nghiệm | Python, C++ |

Các lần chạy kiểm thử sử dụng các giới hạn Docker như `--memory=256m`, `--memory-swap=256m`, `--cpus=0.5`, `--pids-limit=32`, filesystem chỉ đọc, thư mục `/tmp` dạng tmpfs và `--network none`. Với kiểm thử C++, tmpfs dùng tùy chọn `exec` để cho phép chạy tệp nhị phân được biên dịch trong `/tmp`.

### 3.5. Kiểm tra các biện pháp cô lập Sandbox

Nhóm thực hiện các lệnh kiểm tra Docker và ghi nhận:

| Nội dung kiểm tra | Kết quả |
|---|---|
| Người dùng mặc định của image | `10001` |
| Danh tính trong container | `uid=10001(sandboxuser)` |
| Biến môi trường AWS | Không phát hiện AWS credentials hoặc biến AWS trong kết quả `env` |
| Volume mount của container được tạo để kiểm tra | `Mounts: []` |
| Cô lập mạng trong lần chạy kiểm thử | Sử dụng `--network none` |

Các kết quả này cho thấy image không khai báo AWS credentials trong cấu hình môi trường; container được kiểm tra chạy bằng người dùng không phải root và không có volume mount. Việc chạy với `--network none` cô lập kết nối mạng của container trong lần kiểm thử.

**Giới hạn của kết luận:** Đây là kiểm tra cấu hình image/container cục bộ, không phải kiểm toán bảo mật toàn diện. Không nên diễn giải kết quả này thành chứng nhận rằng mọi đường truy cập AWS đều không thể xảy ra trong mọi cách triển khai. Sandbox chưa được triển khai dưới dạng ECS task và chưa tích hợp vào Worker.

### 3.6. Kết quả kiểm thử Sandbox

| Trường hợp | Kết quả ghi nhận |
|---|---|
| Chương trình Python hợp lệ | `ACCEPTED`, đầu ra `30` |
| Chương trình C++ hợp lệ | `ACCEPTED`, đầu ra `30` |
| Lỗi biên dịch | `COMPILE_ERROR` |
| Vượt giới hạn đầu ra | `OUTPUT_LIMIT_EXCEEDED` |
| Vượt giới hạn thời gian | `TIME_LIMIT_EXCEEDED` |
| Vượt giới hạn bộ nhớ | `MEMORY_LIMIT_EXCEEDED` |
| Thử kết nối mạng | Kết nối bị chặn; chương trình nhận ngoại lệ `OSError` |

Ở bài kiểm tra mạng, chương trình bắt ngoại lệ và in thông báo `NETWORK_BLOCKED: OSError`; do chương trình kết thúc bình thường sau khi xử lý ngoại lệ nên trạng thái runner là `ACCEPTED`. Điều này không có nghĩa kết nối mạng thành công.

Tổng cộng có 7 trường hợp kiểm thử cục bộ được thực hiện và kết quả phù hợp với mục tiêu của từng trường hợp.

## 4. Kiến trúc và luồng xử lý sau cập nhật

Luồng tổng quát của phần Backend/Worker:

1. Client gửi yêu cầu đến API Gateway.
2. API Gateway chuyển yêu cầu đến Backend Lambda.
3. Backend xử lý thông tin bài nộp, lưu mã nguồn trên S3 và gửi thông điệp vào SQS theo luồng đã triển khai.
4. Worker trên ECS Fargate nhận thông điệp từ SQS.
5. Worker tải mã nguồn từ S3, kiểm tra dữ liệu và xử lý loại tác vụ hiện được hỗ trợ.
6. Worker cập nhật trạng thái/kết quả vào DynamoDB.
7. Thông điệp lỗi có thể được chuyển sang DLQ theo redrive policy nếu thỏa điều kiện retry.

Sandbox Docker hiện là phần thử nghiệm riêng ở môi trường cục bộ, chưa nằm trong luồng thực thi của Worker ECS.

## 5. Bằng chứng triển khai

Các ảnh minh chứng được lưu trong `online-judge-week3/evidence/`:

| Mã | Tên tệp | Nội dung |
|---|---|---|
| W3-01 | `W3-01-cloudwatch-log-stream.png` | Log stream CloudWatch |
| W3-02 | `W3-02-worker-cloudwatch-logs.png` | Log hoạt động Worker |
| W3-03 | `W3-03-worker-running.png` | Worker đang chạy |
| W3-04 | `W3-04-s3-source-upload.png` | Tải mã nguồn lên S3 |
| W3-05 | `W3-05-sqs-message-sent.png` | Gửi thông điệp vào SQS |
| W3-06 | `W3-06-sqs-message-sent-retry.png` | Minh chứng gửi/thử lại thông điệp |
| W3-07 | `W3-07-dynamodb-submission-result.png` | Kết quả trên DynamoDB |
| W3-08 | `W3-08-s3-source-verified.png` | Kiểm tra mã nguồn trên S3 |
| W3-09 | `W3-09-dlq-redrive-policy.png` | Cấu hình redrive policy |
| W3-10 | `W3-10-dlq-message-transferred.png` | Thông điệp chuyển vào DLQ |
| W3-11 | `W3-11-dynamodb-api-submission-completed.png` | Trạng thái bài nộp trên DynamoDB |
| W3-12 | `W3-12-cloudwatch-api-submission-completed.png` | Log API trên CloudWatch |
| W3-13 | `W3-13-sandbox-output-limit.png` | Kiểm thử giới hạn đầu ra |
| W3-14 | `W3-14-sandbox-time-limit.png` | Kiểm thử giới hạn thời gian |
| W3-15 | `W3-15-sandbox-memory-limit.png` | Kiểm thử giới hạn bộ nhớ |
| W3-16 | `W3-16-sandbox-network-isolation.png` | Kiểm thử cô lập mạng |
| W3-17 | `W3-17-sandbox-compile-error.png` | Kiểm thử lỗi biên dịch |

## 6. Sử dụng công cụ AI

Trong quá trình thực hiện tuần 3, nhóm có sử dụng ChatGPT như một công cụ hỗ trợ kỹ thuật và biên soạn tài liệu.

### 6.1. Nội dung AI hỗ trợ

- Giải thích kiến trúc và cách kết nối các dịch vụ AWS như API Gateway, Lambda, S3, SQS, DLQ và DynamoDB.
- Gợi ý, hỗ trợ rà soát và giải thích code Backend/Worker.
- Hỗ trợ phân tích lỗi trong quá trình cấu hình và chạy Docker.
- Gợi ý cấu trúc Sandbox, các giới hạn tài nguyên và tình huống kiểm thử.
- Hỗ trợ diễn giải kết quả kiểm thử và xây dựng nội dung báo cáo, tài liệu kỹ thuật.

### 6.2. Phần nhóm trực tiếp thực hiện và xác minh

Nhóm trực tiếp thao tác trên môi trường phát triển và AWS, xây dựng/chạy Docker image, thực hiện các lệnh kiểm tra, cấu hình tài nguyên, chạy test case, quan sát log và đối chiếu kết quả. Các nội dung đưa vào báo cáo được đối chiếu với kết quả triển khai, đầu ra lệnh và ảnh minh chứng của nhóm.

### 6.3. Nguyên tắc sử dụng AI

AI được sử dụng với vai trò công cụ hỗ trợ, không thay thế việc triển khai và kiểm thử thực tế. Nhóm cần kiểm tra lại các đề xuất của AI trước khi áp dụng; không xem nội dung do AI gợi ý là bằng chứng cho một chức năng nếu chức năng đó chưa được chạy thử hoặc xác minh.

## 7. Kết quả đạt được

- Tích hợp API Gateway với Backend Lambda.
- Bổ sung luồng sử dụng S3, SQS, DLQ và DynamoDB.
- Cập nhật Worker để tải và kiểm tra mã nguồn từ S3.
- Xây dựng Sandbox thử nghiệm cục bộ bằng Docker.
- Kiểm thử các tình huống hợp lệ, lỗi biên dịch, vượt giới hạn đầu ra, thời gian, bộ nhớ và cô lập mạng.
- Kiểm tra image/container về người dùng không root, biến môi trường AWS và volume mount.
- Cập nhật tài liệu và hợp nhất các thay đổi tuần 3 vào nhánh `main`.

## 8. Hạn chế và công việc chưa hoàn thành

1. Sandbox mới chạy và được kiểm thử trên Docker cục bộ; chưa tích hợp vào Worker ECS.
2. Worker chưa thực thi mã nguồn tùy ý do người dùng gửi lên; hiện chỉ hỗ trợ `healthcheck` và `safe_demo`.
3. Chưa triển khai cơ chế khởi chạy một môi trường Sandbox riêng cho từng bài nộp trên AWS.
4. API Gateway chưa có cơ chế xác thực và phân quyền người dùng hoàn chỉnh.
5. Các kiểm tra cấu hình Docker đã thực hiện chưa thay thế cho kiểm toán bảo mật toàn diện.
6. Cần tiếp tục hoàn thiện xử lý lỗi, giám sát, IAM least privilege và kiểm thử end-to-end.

## 9. Lịch sử Git

Các hash dưới đây được lấy từ kết quả `git log` của repository. Thời gian hiển thị theo múi giờ `+07:00`.

| Ngày giờ | Hash đầy đủ | Nội dung |
|---|---|---|
| 31/12/2026 21:41:48 | `90878a234ad601097351dd14b656d4c422088b75` | `feat(week3): integrate API Gateway, S3, SQS and DLQ` |
| 31/12/2026 21:45:37 | `b3c9cee054738d0dc1c11791090294747042a38b` | Merge Pull Request #1 – `week3-implementation` |
| 31/12/2026 22:47:03 | `e7137d3c14b81d6be8f7d81f8e52c949a44acdae` | `feat(week3): add secure sandbox execution and tests` |
| 31/12/2026 22:50:12 | `1e27c50e6e35b04787c5ec24cae95111bc2bb142` | Merge Pull Request #2 – `week3-sandbox` |
| 31/12/2026 23:11:17 | `3a4131610a1ef02f72a78c1b4448b97c27ab4836` | `docs(week3): add Vietnamese documentation` |

Các commit triển khai tuần 3 tập trung vào ngày 31/12/2026. Báo cáo giữ nguyên thời gian Git thực tế, không điều chỉnh ngày commit.

## 10. Kết luận

Trong tuần 3, nhóm đã mở rộng kiến trúc Online Judge trên AWS thông qua tích hợp API Gateway, Lambda, S3, SQS, DLQ và DynamoDB; cập nhật Worker để đọc và kiểm tra mã nguồn trên S3; đồng thời xây dựng Sandbox Docker cục bộ và kiểm thử các giới hạn tài nguyên, cô lập mạng. Nhóm cũng kiểm tra cấu hình người dùng container, biến môi trường và volume mount.

Tuy nhiên, Sandbox chưa được tích hợp vào Worker ECS và hệ thống chưa thực thi mã nguồn tùy ý của người dùng trên AWS. Đây là các nội dung cần tiếp tục triển khai trong giai đoạn tiếp theo.

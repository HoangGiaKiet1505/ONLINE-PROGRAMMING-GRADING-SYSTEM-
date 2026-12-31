# BÁO CÁO TIẾN ĐỘ TUẦN 3

**Đề tài:** ONLINE PROGRAMMING GRADING SYSTEM (ONLINE JUDGE)  
**Nhóm:** Domain Apps  
**Môn học:** Cloud Computing – Đợt 2, Học kỳ 1 năm học 2026–2027  
**Giảng viên hướng dẫn:** Huỳnh Xuân Phụng  
**Thành viên thực hiện:** Hoàng Gia Kiệt – MSSV: 24110265  
**Thời gian:** Tuần 3 (ngày ghi nhận công việc: 31/12/2026)  
**Repository GitHub:** https://github.com/HoangGiaKiet1505/ONLINE-PROGRAMMING-GRADING-SYSTEM-

---

## 1. Mục tiêu tuần 3

Tuần 3 tập trung tiếp tục hoàn thiện kiến trúc và luồng xử lý của hệ thống Online Programming Grading System theo kế hoạch đã xác định ở tuần 2. Các công việc trọng tâm gồm tích hợp API Gateway, cải thiện Backend và Worker, bổ sung cơ chế đọc mã nguồn bài nộp từ Amazon S3, cấu hình xử lý lỗi thông qua Amazon SQS và Dead-Letter Queue (DLQ), đồng thời nghiên cứu và kiểm chứng môi trường Docker Sandbox.

Bên cạnh đó, tuần 3 tập trung kiểm tra các yêu cầu bảo mật cơ bản của môi trường thực thi như giới hạn CPU, RAM, thời gian chạy, dung lượng đầu ra, cô lập mạng và hạn chế quyền truy cập của tiến trình chạy mã nguồn.

**Kết quả đầu ra của tuần 3:** API Gateway và Lambda backend được triển khai; Worker được cải thiện khả năng đọc và kiểm tra mã nguồn từ S3; SQS và DLQ được cấu hình; Docker Sandbox local được xây dựng và kiểm thử các trường hợp giới hạn tài nguyên; tài liệu kỹ thuật, báo cáo và minh chứng được cập nhật trên repository.

## 2. Phân công công việc

Trong phạm vi báo cáo này, công việc được thực hiện bởi một thành viên:

| MSSV | Họ và tên | Vai trò | Công việc |
|---|---|---|---|
| 24110265 | Hoàng Gia Kiệt | Thành viên thực hiện | Triển khai API Gateway và Lambda; cải thiện Worker; tích hợp S3, SQS, DynamoDB; cấu hình DLQ; xây dựng và kiểm thử Docker Sandbox; theo dõi CloudWatch; cập nhật GitHub, tài liệu và ảnh minh chứng. |

## 3. Nội dung triển khai

### 3.1. Triển khai API Gateway và Lambda Backend

Trong tuần 3, hệ thống được bổ sung Amazon API Gateway để cung cấp điểm tiếp nhận request từ phía ứng dụng hoặc API client. API Gateway được cấu hình theo dạng HTTP API và kết nối với Lambda Backend.

Thông tin tài nguyên:

| Thành phần | Tên / cấu hình | Mục đích |
|---|---|---|
| API Gateway | `oj-week3-http-api` | Tiếp nhận request từ phía người dùng hoặc API client. |
| API ID | `ans0zvkt4b` | Định danh HTTP API đã triển khai. |
| Endpoint | `https://ans0zvkt4b.execute-api.us-east-1.amazonaws.com` | Địa chỉ truy cập API. |
| Route | `$default` | Chuyển request đến Lambda Backend. |
| Lambda | `oj-week3-backend` | Xử lý request và phối hợp với các dịch vụ AWS. |
| Runtime | Python 3.12 | Môi trường chạy Lambda. |
| Timeout | 30 giây | Giới hạn thời gian thực thi Lambda. |
| Memory | 256 MB | Bộ nhớ cấp cho Lambda. |

API Gateway được cấu hình kết nối với Lambda thông qua route mặc định. Lambda đóng vai trò xử lý request và phối hợp với các dịch vụ lưu trữ, hàng đợi và dữ liệu của hệ thống.

Việc bổ sung API Gateway giúp kiến trúc có điểm tiếp nhận request rõ ràng hơn, tách biệt lớp tiếp nhận request với lớp xử lý backend.

### 3.2. Cải thiện Worker và tích hợp Amazon S3

Worker được cập nhật để có thể tiếp nhận thông tin vị trí mã nguồn bài nộp thông qua trường `sourceObjectKey` trong message từ SQS.

Khi nhận message, Worker thực hiện kiểm tra các thông tin cần thiết và đọc object mã nguồn từ Amazon S3. Một số bước kiểm tra được bổ sung gồm:

- Kiểm tra object mã nguồn có thể được truy cập từ S3.
- Kiểm tra kích thước mã nguồn, giới hạn tối đa 100 KB.
- Kiểm tra nội dung mã nguồn có thể giải mã theo UTF-8.
- Tính toán SHA256 để hỗ trợ xác minh tính toàn vẹn của nội dung.
- Cập nhật trạng thái và thông tin xử lý vào DynamoDB.

Worker vẫn hỗ trợ hai loại job thử nghiệm là `healthcheck` và `safe_demo`. Trong đó, `safe_demo` thực hiện phép tính mẫu dựa trên dữ liệu đầu vào, không phải thực thi mã nguồn tùy ý do người dùng gửi lên.

Việc đọc và kiểm tra mã nguồn từ S3 là bước cải thiện luồng xử lý dữ liệu. Tuy nhiên, chức năng này không đồng nghĩa với việc hệ thống đã hoàn thiện khả năng chấm bài lập trình tự động.

### 3.3. Cấu hình Amazon SQS và Dead-Letter Queue

Amazon SQS tiếp tục được sử dụng làm hàng đợi trung gian để tiếp nhận các yêu cầu xử lý bài nộp. Trong tuần 3, hệ thống được bổ sung Dead-Letter Queue nhằm hỗ trợ quản lý các message không thể xử lý thành công sau nhiều lần nhận.

Thông tin cấu hình:

| Thành phần | Tên / cấu hình | Mục đích |
|---|---|---|
| Main Queue | `oj-submission-queue` | Tiếp nhận message bài nộp. |
| Dead-Letter Queue | `oj-submission-dlq` | Lưu các message được chuyển sang DLQ theo chính sách redrive. |
| Max Receive Count | 3 | Số lần nhận tối đa trước khi message đủ điều kiện chuyển sang DLQ theo cấu hình redrive. |
| Visibility Timeout | 120 giây | Khoảng thời gian message tạm thời bị ẩn sau khi được nhận. |
| Long Polling | Được sử dụng | Giảm số lần polling không cần thiết khi hàng đợi chưa có message. |

Worker nhận message từ main queue, kiểm tra nội dung và xử lý theo loại job. Sau khi xử lý thành công, message được xóa khỏi hàng đợi.

Đối với các trường hợp lỗi, cần phân biệt cách xử lý: một số lỗi dữ liệu như JSON không hợp lệ hoặc ValueError được Worker xử lý bằng cách xóa message trực tiếp; các lỗi AWS hoặc lỗi khác không được xử lý thành công có thể để message được retry và chuyển sang DLQ khi đáp ứng chính sách redrive.

Do đó, không phải tất cả các loại lỗi đều tự động chuyển vào DLQ. Cơ chế này được cấu hình để hỗ trợ xử lý các message thất bại theo chính sách của SQS.

### 3.4. Xây dựng Docker Sandbox

Một phần công việc quan trọng trong tuần 3 là xây dựng môi trường Docker Sandbox local nhằm nghiên cứu và kiểm chứng các giới hạn khi thực thi chương trình.

Docker Sandbox sử dụng image `oj-sandbox:week3`, được xây dựng từ nền tảng `python:3.12-slim` và cài đặt thêm trình biên dịch C++.

Một số cấu hình chính:

| Thành phần | Cấu hình |
|---|---|
| Base Image | `python:3.12-slim` |
| Python | Python 3.12 |
| C++ Compiler | g++ |
| Sandbox User | UID 10001 |
| Source Code Limit | 100 KB |
| Output Limit | 1 MB |
| CPU Time Limit | 5 giây |
| Wall Time Limit | 10 giây |
| Memory Limit | 256 MB |
| Maximum Processes | 32 |
| Ngôn ngữ hỗ trợ thử nghiệm | Python và C++ |

Docker container được chạy với một số giới hạn bổ sung:

- Giới hạn bộ nhớ bằng `--memory=256m`.
- Giới hạn swap bằng `--memory-swap=256m`.
- Giới hạn CPU bằng `--cpus=0.5`.
- Giới hạn số process bằng `--pids-limit=32`.
- Sử dụng read-only filesystem.
- Sử dụng temporary filesystem cho `/tmp`.
- Tắt kết nối mạng bằng `--network none`.
- Chạy tiến trình bằng user không phải root.

Các cấu hình này nhằm giảm khả năng tiến trình thử nghiệm ảnh hưởng đến môi trường bên ngoài và kiểm soát tài nguyên sử dụng trong quá trình chạy.

Lưu ý: Docker Sandbox trong tuần 3 được xây dựng và kiểm thử ở môi trường local. Không đồng nhất môi trường Sandbox local này với Worker đang chạy trên ECS Fargate.

### 3.5. Kiểm tra các yêu cầu bảo mật cơ bản

Sau khi xây dựng Docker Sandbox, tiến hành kiểm tra một số cấu hình bảo mật.

| Nội dung kiểm tra | Kết quả ghi nhận |
|---|---|
| User chạy container | Container được cấu hình chạy bằng UID 10001, không phải root. |
| AWS credentials trong environment | Không tìm thấy AWS credentials trong các biến môi trường được kiểm tra. |
| Network isolation | Container thử nghiệm chạy với `--network none`; chương trình thử truy cập mạng nhận lỗi và không thể kết nối. |
| Mount dữ liệu | Container được kiểm tra không có mount bổ sung. |
| Filesystem | Sử dụng read-only filesystem và temporary filesystem cho thư mục `/tmp`. |
| Giới hạn tài nguyên | Cấu hình CPU, RAM, process và thời gian thực thi được áp dụng trong các bài kiểm thử. |

Các kết quả trên xác nhận một số cấu hình bảo mật trong môi trường Docker Sandbox local đã được kiểm tra. Đây không phải là một cuộc kiểm toán bảo mật toàn diện và không chứng minh tuyệt đối mọi khả năng truy cập AWS đều bị loại bỏ.

Đặc biệt, Sandbox local không được cấp ECS Task IAM Role. Worker chạy trên ECS Fargate sử dụng role `LabRole` theo cấu hình môi trường AWS. Vì vậy, không được xem Worker ECS hiện tại là môi trường an toàn để thực thi trực tiếp mã nguồn không tin cậy của người dùng.

### 3.6. Theo dõi và kiểm tra hệ thống

Trong quá trình triển khai, CloudWatch được sử dụng để theo dõi log của Worker và Lambda Backend.

Các nội dung được kiểm tra gồm:

- Log khởi động và hoạt động của Worker.
- Log xử lý message từ SQS.
- Thông tin về quá trình đọc mã nguồn từ S3.
- Kết quả cập nhật trạng thái trong DynamoDB.
- Log xử lý request tại Lambda Backend.

Việc theo dõi log giúp xác định tình trạng hoạt động của từng thành phần và hỗ trợ tìm nguyên nhân khi phát sinh lỗi trong quá trình kiểm thử.

## 4. Kiểm thử và kết quả thực tế

Trong tuần 3, Docker Sandbox được kiểm thử với các trường hợp Python, C++ và các tình huống giới hạn tài nguyên.

Kết quả ghi nhận:

| STT | Trường hợp kiểm thử | Kết quả |
|---|---|---|
| 1 | Chạy chương trình Python | ACCEPTED, stdout = 30. |
| 2 | Biên dịch và chạy chương trình C++ | ACCEPTED, stdout = 30. |
| 3 | Chương trình C++ có lỗi biên dịch | COMPILE_ERROR. |
| 4 | Chương trình vượt giới hạn đầu ra | OUTPUT_LIMIT_EXCEEDED. |
| 5 | Chương trình vượt thời gian thực thi | TIME_LIMIT_EXCEEDED. |
| 6 | Chương trình vượt giới hạn bộ nhớ | MEMORY_LIMIT_EXCEEDED. |
| 7 | Chương trình thử truy cập mạng | Kết nối bị chặn; chương trình nhận lỗi OSError và in thông báo NETWORK_BLOCKED. |

Đối với trường hợp kiểm thử mạng, chương trình tự bắt lỗi OSError và kết thúc bình thường nên trạng thái của runner có thể là ACCEPTED. Điều này không có nghĩa là chương trình đã truy cập mạng thành công. Kết quả cần được hiểu là thao tác kết nối mạng đã bị chặn.

Các trường hợp trên được thực hiện trong môi trường Docker Sandbox local để kiểm tra hành vi của runner và các giới hạn tài nguyên.

Ngoài ra, các thành phần AWS được kiểm tra thông qua log, dữ liệu lưu trữ và trạng thái message trong quá trình triển khai.

Kết quả tuần 3 cho thấy các thành phần API Gateway, Lambda, S3, SQS, DynamoDB và Worker đã được bổ sung hoặc cải thiện theo phạm vi triển khai. Docker Sandbox local cũng đã vượt qua các bài kiểm thử cơ bản được thực hiện.

Tuy nhiên, các bài kiểm thử Sandbox không chứng minh hệ thống đã hoàn thiện chức năng chấm bài tự động với bộ test case thực tế.

## 5. Kiến trúc và luồng xử lý hệ thống

Trong tuần 3, kiến trúc hệ thống được bổ sung API Gateway và Lambda Backend, đồng thời tiếp tục sử dụng S3, SQS, DynamoDB và Worker trên ECS Fargate.

Luồng xử lý tổng quát:

1. Người dùng hoặc API client gửi request đến API Gateway.
2. API Gateway chuyển request đến Lambda Backend.
3. Backend xử lý request và phối hợp với các dịch vụ lưu trữ, hàng đợi và dữ liệu.
4. Mã nguồn bài nộp được lưu trên Amazon S3.
5. Thông tin bài nộp được lưu trong Amazon DynamoDB.
6. Message yêu cầu xử lý được gửi vào Amazon SQS.
7. Worker trên ECS Fargate nhận message và đọc mã nguồn từ S3 thông qua `sourceObjectKey`.
8. Worker kiểm tra dữ liệu và xử lý các loại job được hỗ trợ.
9. Worker cập nhật trạng thái và kết quả vào DynamoDB.
10. Người dùng có thể truy vấn trạng thái bài nộp thông qua Backend API.

Dead-Letter Queue được sử dụng để tiếp nhận các message được chuyển sang DLQ theo chính sách redrive của SQS.

Docker Sandbox local là thành phần được xây dựng riêng để nghiên cứu và kiểm chứng môi trường thực thi mã nguồn. Chưa xem Sandbox local là một thành phần đã tích hợp trực tiếp vào Worker ECS trong luồng xử lý production.

## 6. Minh chứng triển khai

Các ảnh minh chứng được sử dụng để ghi nhận quá trình triển khai và kiểm thử trong tuần 3.

Danh sách ảnh minh chứng:

| STT | Tên file minh chứng | Nội dung |
|---|---|---|
| 1 | `W3-01-cloudwatch-log-stream.png` | Log stream trên CloudWatch. |
| 2 | `W3-02-worker-cloudwatch-logs.png` | Log hoạt động của Worker. |
| 3 | `W3-03-worker-running.png` | Worker đang chạy. |
| 4 | `W3-04-s3-source-upload.png` | Mã nguồn được lưu trên S3. |
| 5 | `W3-05-sqs-message-sent.png` | Message được gửi vào SQS. |
| 6 | `W3-06-sqs-message-sent-retry.png` | Minh chứng liên quan đến retry message. |
| 7 | `W3-07-dynamodb-submission-result.png` | Kết quả lưu trong DynamoDB. |
| 8 | `W3-08-s3-source-verified.png` | Kiểm tra mã nguồn trên S3. |
| 9 | `W3-09-dlq-redrive-policy.png` | Cấu hình redrive policy của DLQ. |
| 10 | `W3-10-dlq-message-transferred.png` | Message được chuyển vào DLQ. |
| 11 | `W3-11-dynamodb-api-submission-completed.png` | Trạng thái submission trong DynamoDB. |
| 12 | `W3-12-cloudwatch-api-submission-completed.png` | Log xử lý submission trên CloudWatch. |
| 13 | `W3-13-sandbox-output-limit.png` | Kiểm thử giới hạn đầu ra. |
| 14 | `W3-14-sandbox-time-limit.png` | Kiểm thử giới hạn thời gian. |
| 15 | `W3-15-sandbox-memory-limit.png` | Kiểm thử giới hạn bộ nhớ. |
| 16 | `W3-16-sandbox-network-isolation.png` | Kiểm thử cô lập mạng. |
| 17 | `W3-17-sandbox-compile-error.png` | Kiểm thử lỗi biên dịch. |

Các ảnh minh chứng cần được lưu trong thư mục `evidence/` của repository. Trước khi nộp, cần đối chiếu lại tên file và nội dung ảnh với thư mục thực tế để bảo đảm không có ảnh bị thiếu hoặc đặt tên không đúng.

## 7. Git và quản lý mã nguồn

Trong tuần 3, mã nguồn và tài liệu tiếp tục được quản lý bằng Git và lưu trữ trên GitHub.

Các commit chính ghi nhận trong quá trình thực hiện:

| Commit | Nội dung |
|---|---|
| `90878a2` | Tích hợp API Gateway, S3, SQS và DLQ. |
| `b3c9cee` | Merge pull request #1 – week3-implementation. |
| `e7137d3` | Bổ sung Sandbox execution và các bài kiểm thử. |
| `1e27c50` | Merge pull request #2 – week3-sandbox. |
| `3a41316` | Bổ sung tài liệu tiếng Việt cho tuần 3. |
| `ed393fc` | Cải thiện báo cáo tiếng Việt và bổ sung chi tiết bảo mật. |

Các thay đổi đã được commit và push lên nhánh `main` của repository.

Repository GitHub:

https://github.com/HoangGiaKiet1505/ONLINE-PROGRAMMING-GRADING-SYSTEM-

## 8. Thời gian làm việc thực tế

Theo thời gian làm việc được ghi nhận, ngày 31/12

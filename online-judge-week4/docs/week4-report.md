\# BÁO CÁO TUẦN 4 – TỔNG KẾT DỰ ÁN

\# ONLINE PROGRAMMING GRADING SYSTEM

\## Hệ thống chấm điểm lập trình trực tuyến



\## 1. TỔNG QUAN



\### 1.1. Giới thiệu



Trong tuần 4, nhóm tiến hành kiểm thử, đánh giá và tổng kết các chức năng của dự án Online Programming Grading System – Hệ thống chấm điểm lập trình trực tuyến.



Đây là tuần cuối cùng của dự án, tập trung xác minh hoạt động của các thành phần Backend được triển khai trên nền tảng AWS và môi trường thực thi mã nguồn Sandbox sử dụng Docker.



Các hoạt động chính bao gồm:

\- Kiểm tra khả năng hoạt động của API.

\- Kiểm tra quy trình tiếp nhận và lưu trữ bài nộp.

\- Xác minh hoạt động của Amazon S3, SQS, DynamoDB và ECS.

\- Kiểm tra nhật ký xử lý của Worker thông qua CloudWatch.

\- Kiểm thử khả năng biên dịch và thực thi chương trình Python, C++ trong Sandbox.

\- Kiểm tra các cơ chế giới hạn tài nguyên và bảo mật của môi trường thực thi.

\- Đánh giá kết quả đạt được và những hạn chế còn tồn tại của dự án.



\### 1.2. Mục tiêu kiểm thử



Mục tiêu của tuần cuối cùng là đánh giá mức độ hoàn thiện của hệ thống thông qua các nội dung:



1\. Xác minh các thành phần hạ tầng AWS được cấu hình và hoạt động đúng.

2\. Kiểm tra quy trình gửi bài, lưu trữ mã nguồn và truy xuất thông tin bài nộp.

3\. Xác minh Worker có thể tiếp nhận và xử lý tác vụ theo luồng hiện tại.

4\. Kiểm tra khả năng thực thi chương trình trong môi trường Docker Sandbox độc lập.

5\. Đánh giá các cơ chế bảo vệ tài nguyên và hạn chế truy cập trong Sandbox.

6\. Tổng hợp kết quả, xác định những chức năng đã hoàn thành và những hạn chế của dự án.



\## 2. KIẾN TRÚC HỆ THỐNG



\### 2.1. Kiến trúc Backend trên AWS



Hệ thống Backend được xây dựng dựa trên các dịch vụ AWS, bao gồm:



| Thành phần | Vai trò |

|---|---|

| API Gateway | Tiếp nhận yêu cầu HTTP từ phía người dùng |

| AWS Lambda | Xử lý logic Backend và yêu cầu gửi bài |

| Amazon S3 | Lưu trữ mã nguồn bài nộp |

| Amazon SQS | Tiếp nhận thông điệp chứa thông tin bài nộp |

| Amazon SQS DLQ | Lưu trữ thông điệp không thể xử lý sau số lần thử lại được cấu hình |

| Amazon ECS Fargate | Chạy Worker xử lý các tác vụ |

| Amazon DynamoDB | Lưu trữ thông tin bài nộp và kết quả xử lý |

| Amazon CloudWatch | Ghi nhận nhật ký hoạt động của Worker |



Luồng xử lý Backend hiện tại:



1\. Người dùng gửi bài nộp thông qua API.

2\. API Gateway chuyển yêu cầu đến AWS Lambda.

3\. Lambda xử lý thông tin bài nộp và lưu mã nguồn vào Amazon S3.

4\. Lambda tạo bản ghi bài nộp trong DynamoDB và gửi thông điệp vào SQS.

5\. ECS Worker tiếp nhận thông điệp từ hàng đợi và thực hiện luồng xử lý `safe\_demo`.

6\. Worker cập nhật thông tin kết quả vào DynamoDB.

7\. CloudWatch ghi nhận nhật ký hoạt động của Worker.



\### 2.2. Môi trường Docker Sandbox



Bên cạnh Backend trên AWS, nhóm xây dựng môi trường Sandbox độc lập bằng Docker nhằm kiểm tra khả năng thực thi mã nguồn và kiểm soát tài nguyên.



Môi trường này hỗ trợ kiểm thử hai ngôn ngữ lập trình:

\- Python.

\- C++.



Sandbox được kiểm tra với các cơ chế giới hạn thời gian thực thi, bộ nhớ, kích thước đầu ra, số lượng tiến trình và khả năng truy cập mạng.



\*\*Lưu ý:\*\* Môi trường Docker Sandbox hiện được kiểm thử độc lập, chưa tích hợp vào quy trình thực thi mã nguồn của ECS Worker trên AWS.



\## 3. MÔI TRƯỜNG KIỂM THỬ



\### 3.1. Môi trường AWS



| Thành phần | Cấu hình |

|---|---|

| AWS Region | us-east-1 |

| Lambda Function | oj-week3-backend |

| S3 Bucket | oj-submissions-386611958170-us-east-1-an |

| SQS Queue | oj-submission-queue |

| Dead Letter Queue | oj-submission-dlq |

| DynamoDB Table | oj-submissions |

| ECS Cluster | oj-cluster |

| ECS Task Definition | oj-worker-task:3 |

| CloudWatch Log Group | /ecs/oj-worker-task |



\### 3.2. Môi trường Sandbox



| Thành phần | Cấu hình |

|---|---|

| Công nghệ container | Docker |

| Base Image | Python 3.12 Slim |

| Ngôn ngữ kiểm thử | Python, C++ |

| Người dùng trong container | UID 10001 |

| Giới hạn bộ nhớ | 256 MB |

| Giới hạn CPU | 0.5 CPU trong lệnh kiểm thử Docker |

| Giới hạn số tiến trình | 32 |

| Giới hạn thời gian CPU | 5 giây |

| Giới hạn thời gian thực thi | 10 giây |

| Giới hạn kích thước đầu ra | 1 MB |



Các thông số giới hạn trên được sử dụng trong quá trình kiểm thử Sandbox. Những cơ chế bảo mật như `NoNewPrivs` được xác minh bằng các tùy chọn Docker tương ứng trong lần kiểm thử.



\## 4. KẾT QUẢ KIỂM THỬ BACKEND TRÊN AWS



\### 4.1. Kiểm tra trạng thái hoạt động của API



Nhóm gửi yêu cầu đến API Health Check để xác minh khả năng hoạt động của Backend.



\*\*Kết quả kiểm thử:\*\*



API trả về phản hồi thành công với thông báo:



`Online Judge Backend is running`



Điều này xác nhận Backend có thể tiếp nhận yêu cầu kiểm tra trạng thái.



\*\*Đánh giá:\*\* Đạt yêu cầu kiểm thử.



\*\*Minh chứng:\*\* `W4-01-api-health.png`



\### 4.2. Kiểm thử chức năng gửi bài nộp



Nhóm thực hiện gửi một bài nộp thông qua API với thông tin bài tập và mã nguồn Python mẫu.



\*\*Kết quả kiểm thử:\*\*



API tiếp nhận yêu cầu và trả về mã định danh Submission ID để phục vụ việc theo dõi bài nộp.



\*\*Đánh giá:\*\* Chức năng tiếp nhận bài nộp hoạt động theo luồng đã triển khai.



\*\*Minh chứng:\*\* `W4-02-post-submission.png`



\### 4.3. Kiểm thử chức năng truy xuất bài nộp



Sau khi gửi bài, nhóm sử dụng API GET Submission để truy xuất thông tin bài nộp theo Submission ID.



\*\*Kết quả kiểm thử:\*\*



API trả về thông tin bài nộp và trạng thái xử lý tương ứng.



\*\*Đánh giá:\*\* Chức năng truy xuất thông tin bài nộp hoạt động.



\*\*Minh chứng:\*\* `W4-03-get-submission.png`



\### 4.4. Kiểm tra lưu trữ mã nguồn trên Amazon S3



Nhóm kiểm tra đối tượng mã nguồn được lưu trong S3 Bucket sau khi gửi bài.



Các thông tin được xác minh bao gồm:

\- Sự tồn tại của đối tượng.

\- Kích thước tệp.

\- Kiểu nội dung.

\- Thông tin mã hóa lưu trữ.



\*\*Kết quả kiểm thử:\*\*



Tệp mã nguồn được tìm thấy trong S3 với thông tin metadata tương ứng.



\*\*Đánh giá:\*\* Chức năng lưu trữ mã nguồn trên S3 hoạt động.



\*\*Minh chứng:\*\* `W4-04-s3-source-verified.png`



\### 4.5. Kiểm tra hoạt động của Worker thông qua CloudWatch



Nhóm kiểm tra nhật ký hoạt động của ECS Worker thông qua Amazon CloudWatch.



\*\*Kết quả kiểm thử:\*\*



CloudWatch ghi nhận các thông điệp `JOB\_COMPLETED` tương ứng với những tác vụ được Worker xử lý.



Điều này xác nhận Worker đã tiếp nhận và hoàn thành các tác vụ theo luồng xử lý `safe\_demo` hiện tại.



\*\*Đánh giá:\*\* Worker hoạt động theo luồng xử lý thử nghiệm đã triển khai.



\*\*Minh chứng:\*\* `W4-05-worker-cloudwatch-log.png`



\### 4.6. Kiểm tra bản ghi bài nộp trên DynamoDB



Nhóm tiến hành truy xuất dữ liệu bài nộp được lưu trong DynamoDB để xác minh trạng thái và thông tin kết quả.



\*\*Kết quả kiểm thử:\*\*



Bản ghi kiểm thử thể hiện:

\- `status = COMPLETED`

\- `execution\_status = NOT\_EXECUTED`



Kết quả này cho thấy Worker đã hoàn thành tác vụ `safe\_demo`, nhưng chưa thực thi mã nguồn thực tế do người dùng gửi lên.



Đây là điểm cần phân biệt rõ: trạng thái `COMPLETED` phản ánh việc hoàn thành luồng xử lý hiện tại, không đồng nghĩa với việc chương trình của người dùng đã được chấm hoặc thực thi thành công.



\*\*Đánh giá:\*\* Dữ liệu bài nộp được ghi nhận và truy xuất được; chức năng thực thi mã nguồn thực tế chưa hoàn thiện.



\*\*Minh chứng:\*\* `W4-06-dynamodb-submission-record.png`



\### 4.7. Kiểm tra cấu hình SQS Queue



Nhóm tiến hành kiểm tra các thuộc tính của hàng đợi `oj-submission-queue`.



Các thông số được xác minh bao gồm:

\- Visibility Timeout: 30 giây.

\- Maximum Message Size: 1 MB.

\- Message Retention Period: 4 ngày.

\- Redrive Policy: Được cấu hình chuyển thông điệp sang DLQ.

\- Maximum Receive Count: 3.

\- Server-Side Encryption: Được bật.



\*\*Kết quả kiểm thử:\*\*



Cấu hình hàng đợi SQS được xác minh. Số lượng thông điệp đang chờ và đang được xử lý tại thời điểm kiểm tra đều bằng 0.



\*\*Đánh giá:\*\* Cấu hình SQS Queue được xác minh.



\*\*Minh chứng:\*\* `W4-07-sqs-queue-attributes.png`



\### 4.8. Kiểm tra cấu hình Dead Letter Queue



Nhóm tiến hành kiểm tra hàng đợi lỗi `oj-submission-dlq`.



Các thông số được xác minh bao gồm:

\- Visibility Timeout: 30 giây.

\- Message Retention Period: 14 ngày.

\- Maximum Message Size: 1 MB.

\- Server-Side Encryption: Được bật.



\*\*Kết quả kiểm thử:\*\*



DLQ được cấu hình và số lượng thông điệp tại thời điểm kiểm tra bằng 0.



\*\*Đánh giá:\*\* Cấu hình Dead Letter Queue được xác minh. Cơ chế chuyển thông điệp lỗi thực tế chưa được kiểm thử bằng tình huống lỗi có kiểm soát.



\*\*Minh chứng:\*\* `W4-08-sqs-dlq-attributes.png`



\### 4.9. Kiểm tra ECS Cluster



Nhóm tiến hành kiểm tra trạng thái ECS Cluster có tên `oj-cluster`.



\*\*Kết quả kiểm thử:\*\*



Cluster ở trạng thái `ACTIVE`, có Worker Task đang hoạt động.



\*\*Đánh giá:\*\* ECS Cluster được triển khai và hoạt động.



\*\*Minh chứng:\*\* `W4-09-ecs-cluster.png`



\### 4.10. Kiểm tra ECS Worker Task



Nhóm kiểm tra trạng thái tác vụ Worker đang chạy trên ECS Fargate.



\*\*Kết quả kiểm thử:\*\*



Worker Task được xác nhận ở trạng thái `RUNNING`, sử dụng nền tảng AWS Fargate.



Thông tin tài nguyên của tác vụ:

\- CPU: 256.

\- Memory: 512 MiB.

\- Network Mode: awsvpc.



\*\*Đánh giá:\*\* ECS Worker Task đang hoạt động.



\*\*Minh chứng:\*\* `W4-10-ecs-worker-task.png`



\### 4.11. Kiểm tra ECS Task Definition



Nhóm kiểm tra cấu hình Task Definition được sử dụng để triển khai Worker.



\*\*Kết quả kiểm thử:\*\*



Task Definition `oj-worker-task:3` ở trạng thái `ACTIVE`, sử dụng cấu hình Fargate và thiết lập CloudWatch Logs để ghi nhận nhật ký hoạt động.



\*\*Đánh giá:\*\* Cấu hình Task Definition được xác minh.



\*\*Minh chứng:\*\* `W4-11-ecs-task-definition.png`



\## 5. KẾT QUẢ KIỂM THỬ DOCKER SANDBOX



\### 5.1. Kiểm thử thực thi chương trình Python



Nhóm gửi một chương trình Python mẫu vào môi trường Sandbox để kiểm tra khả năng thực thi.



\*\*Kết quả kiểm thử:\*\*



Chương trình được thực thi thành công và trả về kết quả:



`2`



Trạng thái trả về: `ACCEPTED`.



\*\*Đánh giá:\*\* Thực thi Python thành công.



\*\*Minh chứng:\*\* `W4-12-sandbox-python-success.png`



\### 5.2. Kiểm thử thực thi chương trình C++



Nhóm gửi một chương trình C++ mẫu để kiểm tra khả năng biên dịch và thực thi.



\*\*Kết quả kiểm thử:\*\*



Chương trình được biên dịch và chạy thành công, trả về kết quả mong đợi.



Trạng thái trả về: `ACCEPTED`.



\*\*Đánh giá:\*\* Thực thi C++ thành công.



\*\*Minh chứng:\*\* `W4-13-sandbox-cpp-success.png`



\### 5.3. Kiểm thử xử lý lỗi biên dịch



Nhóm sử dụng một đoạn mã nguồn C++ không hợp lệ để kiểm tra khả năng phát hiện lỗi biên dịch.



\*\*Kết quả kiểm thử:\*\*



Sandbox phát hiện lỗi và trả về trạng thái:



`COMPILE\_ERROR`



Thông tin lỗi được trả về từ trình biên dịch.



\*\*Đánh giá:\*\* Cơ chế phát hiện và xử lý lỗi biên dịch hoạt động.



\*\*Minh chứng:\*\* `W4-14-sandbox-compile-error.png`



\### 5.4. Kiểm thử giới hạn kích thước đầu ra



Nhóm chạy chương trình tạo ra lượng dữ liệu đầu ra vượt quá giới hạn cho phép.



\*\*Kết quả kiểm thử:\*\*



Sandbox phát hiện kích thước đầu ra vượt ngưỡng và trả về:



`OUTPUT\_LIMIT\_EXCEEDED`



\*\*Đánh giá:\*\* Cơ chế giới hạn đầu ra hoạt động.



\*\*Minh chứng:\*\* `W4-15-sandbox-output-limit.png`



\### 5.5. Kiểm thử giới hạn thời gian thực thi



Nhóm chạy chương trình có thời gian thực thi vượt quá giới hạn được cấu hình.



\*\*Kết quả kiểm thử:\*\*



Sandbox phát hiện chương trình vượt quá thời gian cho phép và trả về:



`TIME\_LIMIT\_EXCEEDED`



\*\*Đánh giá:\*\* Cơ chế giới hạn thời gian thực thi hoạt động.



\*\*Minh chứng:\*\* `W4-16-sandbox-time-limit.png`



\### 5.6. Kiểm thử giới hạn bộ nhớ



Nhóm chạy chương trình có yêu cầu cấp phát bộ nhớ vượt quá giới hạn cho phép.



\*\*Kết quả kiểm thử:\*\*



Sandbox phát hiện tình trạng vượt giới hạn bộ nhớ và trả về:



`MEMORY\_LIMIT\_EXCEEDED`



\*\*Đánh giá:\*\* Cơ chế phát hiện và xử lý vượt giới hạn bộ nhớ hoạt động trong tình huống kiểm thử.



\*\*Minh chứng:\*\* `W4-17-sandbox-memory-limit.png`



\### 5.7. Kiểm thử cô lập mạng



Nhóm kiểm tra khả năng truy cập mạng từ bên trong container Sandbox.



\*\*Kết quả kiểm thử:\*\*



Môi trường Sandbox chặn truy cập mạng và trả về:



`NETWORK\_BLOCKED`



\*\*Đánh giá:\*\* Cơ chế cô lập mạng được xác minh.



\*\*Minh chứng:\*\* `W4-18-sandbox-network-isolation.png`



\### 5.8. Kiểm thử giới hạn số lượng tiến trình



Nhóm sử dụng cấu hình PID của Docker để kiểm tra giới hạn số lượng tiến trình trong container.



\*\*Kết quả kiểm thử:\*\*



Giới hạn số lượng tiến trình được xác minh là 32.



\*\*Đánh giá:\*\* Cấu hình giới hạn PID được kiểm tra thành công.



\*\*Minh chứng:\*\* `W4-19-sandbox-pid-limit.png`



\### 5.9. Kiểm thử bảo mật Runtime



Nhóm kiểm tra các thiết lập bảo mật Runtime trong môi trường Docker.



Các thông số được xác minh:

\- `NoNewPrivs: 1`

\- `Seccomp: 2`

\- `Seccomp\_filters: 1`



Các thông số trên được xác minh trong lần kiểm thử sử dụng tùy chọn bảo mật Docker tương ứng.



\*\*Đánh giá:\*\* Các thiết lập bảo mật Runtime được kiểm tra và xác minh.



\*\*Minh chứng:\*\* `W4-20-sandbox-runtime-security.png`



\### 5.10. Kiểm thử người dùng Non-root



Nhóm kiểm tra danh tính người dùng đang chạy bên trong container Sandbox.



\*\*Kết quả kiểm thử:\*\*



Container sử dụng UID 10001 thay vì tài khoản root.



\*\*Đánh giá:\*\* Cấu hình chạy bằng người dùng Non-root được xác minh.



\*\*Minh chứng:\*\* `W4-21-sandbox-non-root-user.png`



\## 6. TỔNG HỢP KẾT QUẢ KIỂM THỬ



| STT | Nội dung kiểm thử | Kết quả |

|---|---|---|

| 1 | Kiểm tra trạng thái API | Thành công |

| 2 | API gửi bài nộp | Thành công |

| 3 | API truy xuất bài nộp | Thành công |

| 4 | Lưu trữ mã nguồn trên S3 | Đã xác minh |

| 5 | Nhật ký Worker trên CloudWatch | Thành công |

| 6 | Bản ghi bài nộp trên DynamoDB | Đã xác minh |

| 7 | Cấu hình SQS Queue | Đã xác minh |

| 8 | Cấu hình Dead Letter Queue | Đã xác minh |

| 9 | ECS Cluster | Đã xác minh |

| 10 | ECS Worker Task | Đã xác minh |

| 11 | ECS Task Definition | Đã xác minh |

| 12 | Thực thi Python trong Sandbox | Thành công |

| 13 | Thực thi C++ trong Sandbox | Thành công |

| 14 | Xử lý lỗi biên dịch | Thành công |

| 15 | Giới hạn kích thước đầu ra | Thành công |

| 16 | Giới hạn thời gian thực thi | Thành công |

| 17 | Giới hạn bộ nhớ | Thành công |

| 18 | Cô lập mạng | Thành công |

| 19 | Giới hạn số lượng tiến trình | Đã xác minh |

| 20 | Bảo mật Runtime | Đã xác minh |

| 21 | Người dùng Non-root | Đã xác minh |



\*\*Tổng cộng: 21 nội dung kiểm thử được thực hiện và có ảnh minh chứng.\*\*



\## 7. ĐÁNH GIÁ TỔNG THỂ DỰ ÁN



\### 7.1. Những nội dung đã hoàn thành



Qua quá trình triển khai và kiểm thử, dự án đã đạt được các kết quả sau:



\*\*Về Backend và hạ tầng AWS:\*\*

\- Xây dựng và triển khai API Backend trên AWS.

\- Tiếp nhận và truy xuất thông tin bài nộp thông qua API.

\- Lưu trữ mã nguồn bài nộp trên Amazon S3.

\- Sử dụng Amazon SQS để tiếp nhận thông điệp bài nộp.

\- Cấu hình Dead Letter Queue để hỗ trợ xử lý thông điệp lỗi.

\- Triển khai ECS Worker trên AWS Fargate.

\- Lưu trữ thông tin bài nộp và kết quả xử lý trên DynamoDB.

\- Sử dụng CloudWatch để giám sát nhật ký hoạt động của Worker.

\- Kiểm tra hoạt động của luồng xử lý thử nghiệm `safe\_demo`.



\*\*Về môi trường Sandbox:\*\*

\- Xây dựng môi trường Docker Sandbox độc lập.

\- Kiểm thử thực thi chương trình Python và C++.

\- Phát hiện và xử lý lỗi biên dịch.

\- Kiểm tra giới hạn thời gian thực thi, bộ nhớ và kích thước đầu ra.

\- Kiểm tra khả năng cô lập mạng.

\- Xác minh giới hạn số lượng tiến trình.

\- Kiểm tra các thiết lập bảo mật Runtime và người dùng Non-root.



\### 7.2. Những hạn chế còn tồn tại



Bên cạnh các kết quả đạt được, dự án vẫn còn một số hạn chế:



1\. ECS Worker hiện sử dụng luồng xử lý `safe\_demo`, chưa thực thi mã nguồn thực tế do người dùng gửi lên.

2\. Dữ liệu DynamoDB thể hiện `execution\_status=NOT\_EXECUTED`, cho thấy mã nguồn bài nộp chưa được thực thi trong luồng AWS Worker.

3\. Docker Sandbox đã kiểm thử độc lập nhưng chưa được tích hợp với ECS Worker.

4\. Chưa có minh chứng kiểm thử thực tế cho toàn bộ cơ chế retry và chuyển thông điệp lỗi sang DLQ.

5\. Chức năng chấm điểm chương trình dựa trên kết quả thực thi mã nguồn thực tế chưa được hoàn thiện trong luồng AWS hiện tại.



\### 7.3. Định hướng phát triển trong tương lai



Để hoàn thiện hệ thống ở các phiên bản tiếp theo, có thể xem xét:



\- Tích hợp Docker Sandbox vào ECS Worker để thực thi mã nguồn bài nộp.

\- Hoàn thiện quy trình chấm điểm dựa trên bộ test case.

\- Bổ sung cơ chế đánh giá kết quả thực thi và trả về verdict, score.

\- Kiểm thử đầy đủ cơ chế retry và DLQ.

\- Tăng cường giám sát, xử lý lỗi và bảo mật môi trường thực thi.



Các nội dung trên là định hướng cải tiến sau khi kết thúc dự án, không phải các hạng mục đã hoàn thành trong tuần 4.



\## 8. KẾT LUẬN CUỐI DỰ ÁN



Sau quá trình triển khai và kiểm thử, dự án Online Programming Grading System đã xây dựng được các thành phần chính của hệ thống Backend trên nền tảng AWS, bao gồm API Gateway, Lambda, S3, SQS, ECS Fargate, DynamoDB và CloudWatch.



Kết quả kiểm thử cho thấy API có khả năng tiếp nhận và truy xuất thông tin bài nộp; mã nguồn có thể được lưu trữ trên S3; Worker có thể tiếp nhận và xử lý các tác vụ theo luồng `safe\_demo`; dữ liệu xử lý được ghi nhận trong DynamoDB và nhật ký hoạt động được lưu trữ trên CloudWatch.



Bên cạnh đó, nhóm đã xây dựng và kiểm thử môi trường Docker Sandbox độc lập. Kết quả cho thấy Sandbox có khả năng biên dịch, thực thi chương trình Python và C++, phát hiện lỗi biên dịch và kiểm tra các cơ chế giới hạn tài nguyên, cô lập mạng và bảo mật Runtime.



Tuy nhiên, qua quá trình kiểm thử, nhóm xác định rằng chức năng thực thi mã nguồn thực tế chưa được tích hợp vào ECS Worker. Do đó, trạng thái hoàn thành của Worker hiện tại chỉ phản ánh việc xử lý thành công tác vụ `safe\_demo`, chưa thể xem là kết quả chấm điểm chương trình của người dùng.



Nhìn chung, dự án đã hoàn thành việc xây dựng và kiểm thử các thành phần hạ tầng Backend trên AWS, đồng thời xây dựng được môi trường Sandbox độc lập với các cơ chế thực thi và kiểm soát tài nguyên cơ bản. Mặc dù vẫn còn hạn chế về mức độ tích hợp giữa Sandbox và AWS Worker, kết quả đạt được đã tạo nền tảng cho việc tiếp tục hoàn thiện một hệ thống chấm điểm lập trình trực tuyến trong tương lai.






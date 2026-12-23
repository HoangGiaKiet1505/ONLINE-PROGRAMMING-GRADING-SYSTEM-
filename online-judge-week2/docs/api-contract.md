

\# TÀI LIỆU ĐẶC TẢ API BACKEND



\## 1. Tổng quan



Backend API được xây dựng bằng Python Flask, có nhiệm vụ tiếp nhận bài nộp từ người dùng, lưu mã nguồn vào Amazon S3, tạo thông tin bài nộp trong DynamoDB và gửi công việc đến Amazon SQS để Worker xử lý bất đồng bộ.



Ở phiên bản hiện tại, hệ thống chỉ hỗ trợ xử lý tác vụ kiểm thử an toàn (safe\_demo). Hệ thống chưa thực thi mã nguồn do người dùng gửi lên.



\## 2. Địa chỉ API



Địa chỉ sử dụng trong môi trường phát triển cục bộ:



http://127.0.0.1:5000



\## 3. API kiểm tra trạng thái Backend



\- Phương thức: GET

\- Đường dẫn: /api/health

\- Chức năng: Kiểm tra Backend có đang hoạt động hay không.



\### Kết quả trả về khi thành công



Mã HTTP: 200



{

&#x20; "success": true,

&#x20; "message": "Online Judge Backend is running"

}



\## 4. API tạo bài nộp



\- Phương thức: POST

\- Đường dẫn: /api/submissions

\- Định dạng dữ liệu: application/json

\- Chức năng: Tiếp nhận bài nộp, lưu thông tin và gửi công việc đến hàng đợi SQS.



\### 4.1. Dữ liệu gửi lên



{

&#x20; "problemId": "problem-safe-demo-001",

&#x20; "language": "python",

&#x20; "sourceCode": "print(1 + 1)"

}



\### 4.2. Kiểm tra dữ liệu đầu vào



Backend thực hiện kiểm tra các thông tin sau:



\- problemId: Bắt buộc, không được để trống.

\- language: Bắt buộc, không được để trống.

\- sourceCode: Bắt buộc, không được để trống.

\- Dung lượng mã nguồn tối đa: 100 KB.



Nếu dữ liệu không hợp lệ, Backend trả về thông báo lỗi tương ứng.



\### 4.3. Quy trình xử lý



Khi nhận được yêu cầu tạo bài nộp, Backend thực hiện các bước:



1\. Kiểm tra dữ liệu do người dùng gửi lên.

2\. Tạo mã định danh duy nhất (submissionId) cho bài nộp.

3\. Lưu mã nguồn vào Amazon S3.

4\. Tạo bản ghi trong DynamoDB với trạng thái ban đầu là QUEUED.

5\. Gửi message chứa thông tin bài nộp vào Amazon SQS.

6\. Trả về submissionId để người dùng theo dõi trạng thái bài nộp.



\### 4.4. Cấu trúc message gửi đến SQS



{

&#x20; "submissionId": "generated-submission-id",

&#x20; "problemId": "problem-safe-demo-001",

&#x20; "language": "python",

&#x20; "sourceObjectKey": "submissions/generated-submission-id/source.py",

&#x20; "submittedAt": "UTC timestamp",

&#x20; "jobType": "safe\_demo",

&#x20; "demoValues": \[2, 3]

}



Trong đó:



\- submissionId: Mã định danh bài nộp.

\- problemId: Mã bài tập.

\- language: Ngôn ngữ lập trình được lựa chọn.

\- sourceObjectKey: Đường dẫn lưu mã nguồn trên S3.

\- submittedAt: Thời điểm gửi bài.

\- jobType: Loại công việc Worker cần xử lý.

\- demoValues: Hai số nguyên dùng cho tác vụ kiểm thử an toàn.



Lưu ý: safe\_demo chỉ thực hiện phép cộng hai số được cung cấp, không chạy mã nguồn của người dùng.



\### 4.5. Kết quả trả về khi tạo bài nộp thành công



Mã HTTP: 202



{

&#x20; "submissionId": "generated-submission-id",

&#x20; "status": "QUEUED",

&#x20; "message": "Submission accepted"

}



Trạng thái QUEUED cho biết Backend đã tiếp nhận bài nộp và gửi công việc vào hàng đợi để xử lý bất đồng bộ.



\## 5. API truy vấn thông tin bài nộp



\- Phương thức: GET

\- Đường dẫn: /api/submissions/{submission\_id}

\- Chức năng: Lấy thông tin và trạng thái xử lý của một bài nộp từ DynamoDB.



\### 5.1. Ví dụ yêu cầu



GET /api/submissions/sub-example-001



\### 5.2. Kết quả trả về khi tìm thấy bài nộp



Mã HTTP: 200



{

&#x20; "submissionId": "generated-submission-id",

&#x20; "problemId": "problem-safe-demo-001",

&#x20; "language": "python",

&#x20; "status": "COMPLETED",

&#x20; "verdict": null,

&#x20; "score": null

}



Trong đó:



\- submissionId: Mã định danh bài nộp.

\- problemId: Mã bài tập.

\- language: Ngôn ngữ lập trình.

\- status: Trạng thái xử lý bài nộp.

\- verdict: Kết luận chấm bài, hiện chưa được triển khai.

\- score: Điểm số, hiện chưa được triển khai.



Lưu ý: API GET hiện chưa trả về trường result. Kết quả xử lý safe\_demo được lưu trong DynamoDB và có thể kiểm tra trực tiếp tại đó.



\### 5.3. Trường hợp không tìm thấy bài nộp



Mã HTTP: 404



{

&#x20; "error": "Submission not found"

}



\## 6. Các mã trạng thái HTTP



| Mã HTTP | Ý nghĩa |

|---|---|

| 200 | Yêu cầu được xử lý thành công |

| 202 | Bài nộp đã được tiếp nhận |

| 400 | Dữ liệu gửi lên không hợp lệ |

| 404 | Không tìm thấy bài nộp |

| 413 | Mã nguồn vượt quá dung lượng cho phép |

| 500 | Lỗi xử lý nội bộ của Backend |



\## 7. Các dịch vụ AWS được sử dụng



| Dịch vụ | Chức năng |

|---|---|

| Amazon S3 | Lưu trữ mã nguồn bài nộp |

| Amazon DynamoDB | Lưu thông tin bài nộp, trạng thái và kết quả xử lý |

| Amazon SQS | Tiếp nhận và chuyển công việc đến Worker |

| Amazon ECS | Triển khai và vận hành Worker |

| Amazon CloudWatch | Lưu trữ log để theo dõi và kiểm tra hoạt động của Worker |



\## 8. Bảo mật và giới hạn hiện tại



\- Mã nguồn do người dùng gửi lên chưa được thực thi.

\- Worker hiện chỉ hỗ trợ hai loại công việc: healthcheck và safe\_demo.

\- healthcheck dùng để kiểm tra Worker có hoạt động hay không.

\- safe\_demo thực hiện phép cộng hai số nguyên từ trường demoValues.

\- Worker không tải xuống hoặc thực thi mã nguồn người dùng.

\- Môi trường sandbox chưa được kiểm chứng đầy đủ.

\- Chức năng chấm bài thực tế, so sánh kết quả với bộ test case, xác định verdict và tính điểm chưa được triển khai.

\- Backend hiện chỉ chạy trong môi trường phát triển cục bộ, chưa được triển khai công khai.

\- Các yêu cầu về giới hạn CPU, RAM, thời gian chạy và cách ly mạng khi thực thi mã nguồn vẫn cần được triển khai và kiểm chứng ở giai đoạn tiếp theo.



\## 9. Cấu hình SQS và cơ chế xử lý khi có lỗi



\### 9.1. Cấu hình hàng đợi



\- Loại hàng đợi: Standard Queue.

\- Thời gian ẩn message mặc định (Visibility Timeout): 30 giây.

\- Worker yêu cầu thời gian ẩn message: 60 giây cho mỗi lần nhận.

\- Thời gian lưu trữ message: 345.600 giây (4 ngày).



\### 9.2. Cơ chế xử lý message



Khi nhận được message từ SQS, Worker thực hiện:



1\. Kiểm tra cấu trúc và các trường dữ liệu bắt buộc.

2\. Xác định loại công việc được yêu cầu.

3\. Thực hiện tác vụ an toàn tương ứng.

4\. Cập nhật trạng thái và kết quả vào DynamoDB.

5\. Xóa message khỏi SQS nếu xử lý thành công.



\### 9.3. Cơ chế thử lại khi xảy ra lỗi



\- Nếu xử lý thành công, Worker cập nhật DynamoDB và xóa message khỏi SQS.

\- Nếu xảy ra lỗi liên quan đến AWS, Worker không xóa message.

\- Sau khi hết thời gian ẩn, message có thể xuất hiện lại trong hàng đợi để Worker nhận và thử xử lý lại.

\- Message không hợp lệ hoặc chứa loại công việc không được hỗ trợ sẽ được ghi log và xóa để tránh lặp lại vô hạn.



Hiện tại, hệ thống chưa cấu hình hoặc kiểm chứng hàng đợi lỗi riêng (Dead-Letter Queue - DLQ).




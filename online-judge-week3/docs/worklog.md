# NHẬT KÝ CÔNG VIỆC – TUẦN 3

## 1. Thông tin

- **Dự án:** Online Programming Grading System (Online Judge)
- **Ngày ghi nhận:** 31/12/2026
- **Thời gian:** 13:00–23:00
- **Tổng thời gian:** Khoảng 10 giờ

## 2. Nhật ký thực hiện

| Thời gian | Công việc |
|---|---|
| 13:00–15:00 | Tiếp tục hoàn thiện Backend và cấu hình tích hợp API Gateway với Lambda. Kiểm tra route và khả năng tiếp nhận yêu cầu. |
| 15:00–17:00 | Hoàn thiện luồng tích hợp S3, SQS và DynamoDB; kiểm tra việc lưu mã nguồn, gửi thông điệp và cập nhật trạng thái bài nộp. |
| 17:00–18:30 | Cấu hình hàng đợi DLQ, redrive policy và kiểm tra luồng thông điệp lỗi. |
| 18:30–20:30 | Hoàn thiện Worker đọc mã nguồn từ S3, kiểm tra kích thước, UTF-8, SHA-256 và cập nhật dữ liệu. |
| 20:30–22:00 | Xây dựng và kiểm thử Sandbox cục bộ bằng Docker với các giới hạn tài nguyên; kiểm tra chương trình Python, C++, lỗi biên dịch, giới hạn đầu ra, thời gian, bộ nhớ và cô lập mạng. |
| 22:00–23:00 | Tổng hợp bằng chứng, cập nhật tài liệu và hoàn tất việc đẩy các thay đổi tuần 3 lên GitHub thông qua Pull Request. |

*Các khoảng thời gian trên là bản phân chia tổng hợp để mô tả công việc trong ngày, không phải nhật ký thời gian tự động từ hệ thống.*

## 3. Kết quả trong ngày

- Tích hợp API Gateway với Backend Lambda.
- Hoàn thiện các thành phần S3, SQS, DLQ và DynamoDB trong luồng xử lý.
- Cập nhật Worker để đọc và kiểm tra mã nguồn từ S3 đối với tác vụ hiện được hỗ trợ.
- Xây dựng Sandbox thử nghiệm cục bộ bằng Docker.
- Thực hiện 7 trường hợp kiểm thử Sandbox.
- Cập nhật tài liệu và hợp nhất các thay đổi tuần 3 vào nhánh `main`.

## 4. Công việc chưa hoàn thành

- Chưa tích hợp Sandbox Docker vào Worker chạy trên ECS.
- Chưa triển khai cơ chế khởi chạy môi trường thực thi riêng cho từng bài nộp.
- Worker chưa thực thi mã nguồn tùy ý do người dùng gửi lên.
- Cần tiếp tục hoàn thiện xác thực API, phân quyền IAM và kiểm thử end-to-end.

## 5. Lịch sử Git

| Commit | Nội dung |
|---|---|
| `90878a2` | `feat(week3): integrate API Gateway, S3, SQS and DLQ` |
| `b3c9cee` | Merge Pull Request #1 – `week3-implementation` |
| `e7137d3` | `feat(week3): add secure sandbox execution and tests` |
| `1e27c50` | Merge Pull Request #2 – `week3-sandbox` |

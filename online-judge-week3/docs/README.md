# Tài liệu dự án Online Programming Grading System – Tuần 3

Thư mục này chứa tài liệu tổng kết quá trình phát triển dự án **Online Programming Grading System (Online Judge)** trong tuần 3.

## Danh sách tài liệu

| Tệp | Nội dung |
|---|---|
| `week3-report.md` | Báo cáo tổng kết tuần 3 |
| `implementation-details.md` | Kiến trúc và chi tiết triển khai kỹ thuật |
| `worklog.md` | Nhật ký công việc và lịch sử Git |

## Phạm vi triển khai

Trong tuần 3, nhóm tập trung tích hợp API Gateway, Backend Lambda, S3, SQS, DLQ, DynamoDB và cập nhật Worker để đọc, kiểm tra mã nguồn lưu trên S3. Nhóm cũng xây dựng Sandbox thử nghiệm cục bộ bằng Docker, kiểm tra giới hạn tài nguyên và các biện pháp cô lập.

## Lưu ý về trạng thái hệ thống

- Worker hiện hỗ trợ hai loại tác vụ `healthcheck` và `safe_demo`. `safe_demo` chỉ tính tổng các giá trị mẫu, không thực thi mã nguồn người dùng.
- Sandbox Docker được xây dựng và kiểm thử cục bộ, chưa tích hợp vào Worker ECS và chưa triển khai thành dịch vụ thực thi mã trên AWS.
- Các kiểm tra Sandbox cho thấy image không khai báo AWS credentials trong biến môi trường; container kiểm tra không có volume mount và được chạy dưới UID 10001. Đây là các kết quả kiểm tra cấu hình cụ thể, không phải chứng nhận bảo mật toàn diện.
- Lịch sử Git được trình bày theo thời gian commit thực tế. Các commit triển khai tuần 3 tập trung vào ngày 31/12/2026; tài liệu không điều chỉnh hoặc tạo ngày commit giả.

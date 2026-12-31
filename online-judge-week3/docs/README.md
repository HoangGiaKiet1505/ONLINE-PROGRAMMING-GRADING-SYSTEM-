# Tài liệu dự án Online Programming Grading System – Tuần 3

Thư mục này tập hợp tài liệu mô tả quá trình triển khai dự án **Online Programming Grading System (Online Judge)** trong tuần 3.

## Danh sách tài liệu

| Tệp | Nội dung |
|---|---|
| `week3-report.md` | Báo cáo tổng kết công việc tuần 3 |
| `implementation-details.md` | Mô tả kiến trúc và chi tiết triển khai kỹ thuật |
| `worklog.md` | Nhật ký công việc trong tuần 3 |

## Phạm vi triển khai tuần 3

Trong tuần 3, nhóm tập trung tích hợp luồng tiếp nhận bài nộp trên AWS, bổ sung cơ chế xử lý thông điệp lỗi và xây dựng thử nghiệm Sandbox cục bộ bằng Docker.

**Lưu ý về phạm vi:** Sandbox mới được xây dựng và kiểm thử ở môi trường Docker cục bộ. Sandbox chưa được tích hợp vào Worker chạy trên ECS và chưa được triển khai thành dịch vụ thực thi mã nguồn trên AWS. Worker hiện tại chỉ xử lý hai loại tác vụ `healthcheck` và `safe_demo`; tác vụ `safe_demo` chỉ tính tổng các giá trị mẫu, không thực thi mã nguồn do người dùng gửi lên.

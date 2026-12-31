# NHẬT KÝ CÔNG VIỆC – TUẦN 3

## 1. Thông tin

- **Dự án:** Online Programming Grading System (Online Judge)
- **Ngày làm việc được ghi nhận:** 31/12/2026
- **Thời gian:** 13:00–23:00
- **Tổng thời gian:** Khoảng 10 giờ

Nhật ký dưới đây tổng hợp công việc trong khung thời gian đã được ghi nhận. Các mốc nhỏ trong bảng là phân chia nội dung công việc để trình bày, không phải dữ liệu chấm công tự động.

## 2. Nhật ký thực hiện

| Thời gian | Nội dung công việc |
|---|---|
| 13:00–15:00 | Hoàn thiện Backend và cấu hình tích hợp API Gateway với Lambda; kiểm tra route và khả năng tiếp nhận yêu cầu. |
| 15:00–17:00 | Hoàn thiện luồng tích hợp S3, SQS và DynamoDB; kiểm tra việc lưu mã nguồn, gửi thông điệp và cập nhật trạng thái bài nộp. |
| 17:00–18:30 | Cấu hình DLQ, redrive policy và kiểm tra luồng thông điệp lỗi. |
| 18:30–20:30 | Hoàn thiện Worker đọc mã nguồn từ S3, kiểm tra kích thước, UTF-8, SHA-256 và cập nhật dữ liệu. |
| 20:30–22:00 | Xây dựng và kiểm thử Sandbox cục bộ bằng Docker; kiểm tra chương trình Python/C++, lỗi biên dịch, giới hạn đầu ra, thời gian, bộ nhớ và cô lập mạng. |
| 22:00–23:00 | Tổng hợp bằng chứng, rà soát kết quả, cập nhật tài liệu và hoàn tất các thay đổi tuần 3 trên GitHub. |

## 3. Kết quả

- Tích hợp API Gateway với Backend Lambda.
- Bổ sung luồng S3, SQS, DLQ và DynamoDB.
- Cập nhật Worker đọc và kiểm tra mã nguồn từ S3.
- Xây dựng Sandbox thử nghiệm cục bộ bằng Docker.
- Kiểm thử 7 trường hợp Sandbox.
- Kiểm tra cấu hình user, biến môi trường và volume mount của Docker image/container.
- Cập nhật báo cáo và tài liệu kỹ thuật.

## 4. Sử dụng AI

Nhóm có sử dụng ChatGPT để hỗ trợ giải thích kiến trúc AWS, rà soát/giải thích code, phân tích lỗi, gợi ý test case và biên soạn tài liệu. Nhóm trực tiếp thực hiện thao tác triển khai, chạy lệnh, kiểm thử Docker/AWS và đối chiếu kết quả trước khi đưa vào báo cáo.

## 5. Công việc chưa hoàn thành

- Chưa tích hợp Sandbox Docker vào Worker ECS.
- Chưa triển khai môi trường thực thi riêng cho từng bài nộp trên AWS.
- Worker chưa thực thi mã nguồn tùy ý do người dùng gửi lên.
- Cần tiếp tục hoàn thiện xác thực API, phân quyền IAM và kiểm thử end-to-end.

## 6. Lịch sử Git

Thời gian hiển thị theo múi giờ `+07:00`, lấy từ kết quả `git log`:

| Ngày giờ | Hash đầy đủ | Nội dung |
|---|---|---|
| 31/12/2026 21:41:48 | `90878a234ad601097351dd14b656d4c422088b75` | `feat(week3): integrate API Gateway, S3, SQS and DLQ` |
| 31/12/2026 21:45:37 | `b3c9cee054738d0dc1c11791090294747042a38b` | Merge Pull Request #1 – `week3-implementation` |
| 31/12/2026 22:47:03 | `e7137d3c14b81d6be8f7d81f8e52c949a44acdae` | `feat(week3): add secure sandbox execution and tests` |
| 31/12/2026 22:50:12 | `1e27c50e6e35b04787c5ec24cae95111bc2bb142` | Merge Pull Request #2 – `week3-sandbox` |
| 31/12/2026 23:11:17 | `3a4131610a1ef02f72a78c1b4448b97c27ab4836` | `docs(week3): add Vietnamese documentation` |

Các commit triển khai tuần 3 tập trung vào ngày 31/12/2026. Nhật ký giữ nguyên lịch sử Git thực tế, không thay đổi ngày giờ commit.

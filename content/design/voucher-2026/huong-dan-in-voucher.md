# Voucher FC 2026: hướng dẫn in (ép nhũ vàng + dập nổi)

Cập nhật 23/12/2026. Bản v1, chờ Khôi duyệt.

## Thiết kế
- 2 mẫu: giảm 15% và giảm 20%. Mặt sau dùng chung cho cả hai.
- Mặt trước: khung đôi và ô cửa vòm có tia nắng mặt trời mọc dập nổi không màu (blind emboss), logo FC, chữ GIFT VOUCHER và con số % ép nhũ vàng. Logo và con số vừa ép nhũ vừa dập nổi (ép nhũ nổi). Dòng "Giảm ...% trên tổng hoá đơn / ...% off your total bill" in offset màu nâu than.
- Mặt sau: điều kiện sử dụng song ngữ, ô ghi Số, Ngày phát hành, Hạn sử dụng, Xác nhận, chân trang địa chỉ, giờ mở cửa, hotline, website. In offset 1 màu nâu than + khung mảnh màu vàng đồng (có thể gộp làm 2 màu pha hoặc CMYK).

## Thông số đề xuất
| Hạng mục | Đề xuất |
|---|---|
| Kích thước thành phẩm | 170 x 80 mm (như mẫu cũ), file có tràn lề 3 mm mỗi cạnh (176 x 86 mm) |
| Giấy | Giấy mỹ thuật trắng ngà có vân nhẹ (kiểu cotton/felt), 300 – 350 gsm, **bồi 2 lớp** (khoảng 600 – 700 gsm) để mặt sau không bị lộ vết dập nổi và thẻ cứng, sang tay |
| Ép nhũ | Nhũ vàng (gold) bóng hoặc mờ, khuôn đồng |
| Dập nổi | Khuôn đồng âm dương, nổi khoảng 0.3 – 0.5 mm. Nét mảnh nhất 0.45 mm, khe hở nhỏ nhất khoảng 1 mm |
| Thứ tự | In offset → ép nhũ → dập nổi (logo + con số ép nhũ nổi khớp với khuôn nhũ) → bồi → cắt thành phẩm |
| Góc | Vuông, hoặc bo góc 3 mm nếu muốn mềm hơn |
| Số seri | Ô "Số / No." để viết tay, hoặc nhờ xưởng nhảy số (in đánh số) nếu cần quản lý |

## File in (thư mục print/)
- `*_00_PROOF_2-mat` : bản xem trước 2 mặt để duyệt và đối chiếu.
- `*_01_IN-OFFSET_mat-truoc` : chữ in offset mặt trước.
- `*_02_EP-NHU-VANG_mat-truoc` : khuôn ép nhũ, đen 100%.
- `*_03_DAP-NOI_mat-truoc` : khuôn dập nổi, đen 100% (gồm khung, cửa vòm, logo, con số).
- `fc-voucher_04_IN-OFFSET_mat-sau_dung-chung` : mặt sau, dùng chung 2 mẫu.

Mọi file cùng khổ 176 x 86 mm và cùng gốc toạ độ, chồng khớp góc trên trái. Hình là vector, font EB Garamond đã nhúng vào PDF. Nếu xưởng cần chữ chuyển nét (outline), mở PDF trong Illustrator/Affinity và Create Outlines.

Tiết kiệm khuôn: phần logo, GIFT VOUCHER, khung và cửa vòm giống nhau ở 2 mẫu, chỉ khác con số 15/20. Có thể hỏi xưởng làm một khuôn chung + khuôn con số riêng.

## Nguồn
`source/gen.py` dựng HTML từng lớp, `source/mock.py` dựng ảnh mô phỏng. Sửa số đo trong gen.py rồi xuất lại.

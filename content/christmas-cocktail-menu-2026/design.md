# Christmas Cocktail Menu 2026 (A5 in đặt bàn)
- Yêu cầu Khôi 2026-12-02: làm lại menu 4 cocktail Giáng sinh từ bản Canva của intern (source/intern-draft.png). Giữ ý chính: đường chữ S nối 4 ly.
- Khôi chọn: A5 in đặt bàn; mua 1 tặng 1 ghi nhẹ nhàng; đồng giá 250 (1.000 VNĐ).
- Tên ly (theo Khôi 2026-12-01): Elsa Frozen (xanh dương), Santa Claus (flute đỏ), The Grinch (ly cao xanh lá), Jack Frost (kem quế). Bản intern ghi nhầm ly xanh dương là The Grinch.
- Thành phần lấy từ menu Signature Cocktail (design/signature-cocktail-menu/menu_text.html).
- v1: nền navy đậm, đường vàng chữ S uốn quanh chân ly (đi trước chân ly, sau thân ly), sao 4 cánh, EB Garamond + Pinyon Script, logo vàng. Ảnh ly cắt nền bằng rembg (isnet) từ ảnh gốc posts/food-retouch-prompts/drinks/.
- Xuất: PNG 300dpi, PDF A5, PDF tràn lề 3mm (fonts nhúng CID). Render: `node source/final.js` trong thư mục source.
- v2 (2026-12-02): Khôi: đường S phải luồn ngay dưới đáy ly, không vung rộng 2 bên. Ly dời vào giữa (zigzag hẹp), tên ly ra mép ngoài, đường chạy sát dưới chân từng ly, quay đầu nhẹ ngay sau chân ly.
- v3 (2026-12-02): Khôi: đường méo, phải tròn trịa như chữ S và luồn dưới đáy ly. Vẽ lại bằng hình học: mỗi ly có một vòng elip phối cảnh quanh chân (nửa sau khuất sau ly, nửa trước chạy dưới đáy), nối các vòng bằng đường cong mềm tiếp tuyến ngang.
- v4 (2026-12-02): Khôi gửi lại bản intern làm mẫu chữ S. Mỗi vòng giờ ôm nửa dưới ly như mẫu: từ giữa thân ly (phía sau) vòng ra mép ngoài rồi luồn dưới đáy, nối sang ly kế bằng đường cong mềm.

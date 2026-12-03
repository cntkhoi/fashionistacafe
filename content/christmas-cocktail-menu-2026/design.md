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
- v5 (2026-12-02): Khôi: vẫn méo. Vẽ lại bằng 1 mẫu vòng Bezier duy nhất (lật trái/phải cho 4 ly, cùng kích thước), các đoạn nối khớp tiếp tuyến (G1) nên không còn gãy nhịp. Đã soi ảnh phóng to.
- v6 (2026-12-02): Khôi: phần trên vẫn méo (đường vào ly Elsa đứt nhịp). Sửa: đường đi xuyên sau ly và hiện ra ở mép đối diện đúng hướng (điểm E), vòng chữ C cao và tròn từ gần miệng ly xuống dưới đáy; mọi chỗ nối G1. Dời ly vào giữa thêm 2-4mm.
- v7 (2026-12-02): Khôi: đoạn cần thẳng lại bị méo. Đoạn nối giữa các ly giờ là đường thẳng thật (xuyên thẳng sau ly, hiện ra mép bên kia), chỉ uốn cong ở vòng chữ C quanh mỗi ly; nối khớp tiếp tuyến.
- Thành phần chính xác (Khôi 2026-12-02): Santa Claus: St Rémy Brandy, Hibiscus Syrup, Soligo. The Grinch: Midori, Cointreau, Vodka, Pineapple. Jack Frost: Chocolate Chip, Rémy Martin Cognac, Peach Liqueur, White Crème de Cacao, Milk. Elsa Frozen: Tequila, Cherry Brandy Liqueur, Blue Curaçao Liqueur, Pear.
- v8 (2026-12-02): Khôi chọn hướng đường theo bản intern. Đường S đồ lại từ ảnh bản intern (source/trace.py, spline làm mượt), 4 ly đặt đúng vị trí như mẫu. Ảnh ly đổi sang bộ đã chỉnh Khôi gửi (posts/food-retouch-prompts/drinks/retouched-final/, góc 3/4 từ trên). Nền đen theo yêu cầu Khôi: không cắt nền cứng, trừ nền ảnh về đen tuyệt đối rồi ghép chế độ screen để giữ kính/chân ly trong suốt (b_*.png), lớp che o_*.png giấu đường phía sau thân ly.
- v9 (2026-12-02): Khôi chọn texture A cho nền đen: quầng sáng ấm giữa trang + hạt mịn (source/bgA.png, tex.py). Đường S bị che sau thân ly bằng mask SVG nên texture hiện xuyên qua kính.
- Option chỉ tên món (Khôi 2026-12-02): files *_names* (không thành phần, tên 16pt).
- Option nền đỏ Giáng sinh (Khôi 2026-12-02): đỏ rượu nhung + bông tuyết tone-on-tone + ánh kim (source/bgR.png, texR.py). Ly: lớp screen cho phần kính + lớp thường c_*.png cho phần nước để giữ màu thật. Files *_red* (có thành phần) và *_names_red* (chỉ tên).
- Option nền burgundy (Khôi 2026-12-03): bỏ decor, burgundy #681624 ở giữa tối dần ra mép + hạt mịn (source/bgU.png, texU.py). Files *_burgundy* và *_names_burgundy*.
- 2026-12-03: thay ảnh Santa Claus bằng bản chỉnh mới của Khôi (retouched-final/santa-claus_top_v2.png) trong mọi bản (đen, đỏ, burgundy; có/không thành phần).

## v10 (2026-12-03)
- Removed tagline "One for you, one to share" (duplicated the offer). Header now: "Buy one, receive one" then "250" on its own line. Applied to all 6 variants.
- PDF fix: Apple Preview/iOS rendered the screen-blended photo layer with different colours (dull brown centre). PDFs are now exported by source/flatpdf.js: background, glasses and S-line flattened into one 300 dpi image, text stays vector, no blend modes. PDF now matches PNG on every viewer.

## v11 (2026-12-03)
- S-line rebuilt from clean geometry: 4 equal circular loops (r 9.6 mm) joined by perfectly straight tangent runs (source/sclean2.py), replacing the hand-traced spline that kinked around The Grinch. Stars snapped onto the new line.
- Burgundy background brightened (edge [74,16,28], centre [152,38,56]; was [34,6,12]/[104,22,36]), same grain + glow.
- Burgundy now FLAT (no centre glow) #641624 [100,22,36] + fine grain, between the dark and bright tries (Khôi: bright too bright, try without glow). Bright-glow PNG kept in older/.
- Burgundy flat darkened a touch: #56121f [86,18,31].
- Khôi picked darkness level 2 of 3: flat burgundy #3e0c16 [62,12,22] + fine grain, no glow. (Compare sheet: burgundy-darkness-compare.jpg)

## v12 (2026-12-03)
- S-line = Khoi own path drawn in Affinity (source/khoi-line.svg, viewBox 1119x1588 scaled to mm), with gold gradient + glow + stars added, passing under the glasses via the mask. All 6 variants. Editable line with effects: s-line_khoi_glow.svg.
- New variant _burgundyglow: first dark burgundy with centre glow (source/bgU_v1dark.png) + Khoi line. Flat _burgundy (#3e0c16) kept.

## Back side (2026-12-03)
- 2 mocktails: The Present (pink highball), Gingy (amber rocks). Side by side on one baseline, names + ingredients centred below. Header Christmas Mocktails / Buy one, receive one / 250 (price confirmed by Khoi: 250, BOGO). Variants burgundyglow + burgundy flat, with/without ingredients, in back/. Spelling fixed: Almond, Cinnamon; "1 vỏ tinh dầu cam" -> Orange Zest.
- Back v2: Khoi said centred side-by-side was too different from the front. Now zigzag like the front (glass sizes matched to front: highball 66mm, rocks 44mm), The Present upper-left with text left, Gingy lower-right with text right, no line.

## One-page option (2026-12-03)
- All 6 drinks on one A5 side for comparison: 3x2 grid (row 1 Elsa, Santa, Grinch; row 2 Jack Frost, The Present, Gingy), name + ingredients centred under each, small gold MOCKTAIL tag on the 2 mocktails. Title Christmas Cocktails & Mocktails, 250 BOGO. Glow + flat burgundy, with/without ingredients, in onepage/.
- Mocktail ingredients revised by Khoi: The Present = Cranberry, Passion Fruit, Orange Cinnamon Syrup, Milk; Gingy = Pear Juice, Apple Juice, Cinnamon Syrup. Applied to back + onepage.
- 2-sided PDFs in 2-sided/: old-design = S-line front + zigzag mocktail back; new-design = 6-drink one-page front + back with only the full FC logo in gold, 37mm wide (25% of page), centred. All on burgundy with centre glow.
- Prices (Khoi 2026-12-03): cocktails 250++, mocktails 220++. Front shows 250++, mocktail back 220++, one-page shows COCKTAILS 250++ / MOCKTAILS 220++. All variants + 2-sided PDFs re-exported.
- Price line now identical on every side: COCKTAILS 250++   MOCKTAILS 220++ (Khoi).
- Old design reverted to separate prices: cocktail front 250++, mocktail back 220++. One-page (new design) keeps the combined line.
- Prices written in full: 250.000++ VND / 220.000++ VND (Khoi). Footer changed to "All prices are excluded 8% VAT & 5% service charge" (dropped "quoted in 1,000 VND", now contradictory). Applied to old design, one-page too.
- Footer restored to "All prices are quoted in 1,000 VND and excluded..." at Khoi request (keep until he says to drop it). Prices stay 250.000++ VND / 220.000++ VND.
- Canva layered PDFs (canva/): no blend modes, layers = background | gold S-line PNG 600dpi (full, unmasked) | each glass as its own RGBA PNG 600dpi (bg baked into transparent glass) | frame | logo | live EB Garamond text. Uploaded to Khoi Canva uploads (fileIds oAHcs7n19Eo old, oAHcs-hu_1A new); Canva API cannot turn an uploaded file into a design, Khoi opens it from Uploads.

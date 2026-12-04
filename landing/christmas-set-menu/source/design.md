# Christmas Dinner landing page 2026
- 2026-12-04 Khôi: landing page on fashionistacafe.com only for the Christmas Dinner menu; Christmas mood + quiet luxury; target of IG/FB story Link sticker (mobile-first).
- Khôi: must have beautiful effects: 3D objects shown as 2D with shaders, interactive.
- Khôi: booking split into 2 buttons: Reserve online (https://fashionistacafe.com/reservations/) + Messenger deep link (https://m.me/fashionistacafe.official).
- Menu verified from Canva site (fashionistacafe.my.canva.site/fc-christmas-menu, 2026-12-04): 9 courses, 2.400++ /pax.
- v1: single HTML (christmas-dinner.html). Three.js r128 (cdnjs). Ornaments (ribbed gold/red/ivory baubles, brand 4-point star, drop finials) on gold threads, flat ink shader (3 light bands + halftone dots + hard highlight + candle rim + dark outline hull). Pendulum physics; pointer push, tap = spin + gold spark burst. Gold dust over the whole page, repelled by pointer. Big star in closing section tracks a DOM slot. Tapping a course = sheen + sparks. Sticky bottom bar after hero.
- Source with placeholders: source/tpl.html (logos inlined as webp base64 at build).
- v3 (2026-12-04): Khôi (phone test): rope detached from ornament when swinging, motion felt like no inertia/<60fps. Fixed: rope/ornament now share one Verlet pendulum (fixed 120 Hz substeps, gravity 24, air drag, length constraint), ornament oriented along the rope with a quaternion. Touching an ornament grabs it (page scroll blocked only on that touch), drag and release throws it; quick tap kicks + spins + sparks; ornaments collide with each other. Static site build in site/ for /christmas-set-menu/.
- v4 (2026-12-04): Khôi: it is a SIX-course menu. Canapés + Amuse Bouche (to begin) and Petit Fours (to close) are complimentary, not numbered courses. Numbering I-VI; copy says six courses.
- v5: removed the 'With our compliments' line (Khôi).

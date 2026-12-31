# À la Carte menu updates

Dishes are posts (post_type `restaurant-menu`, taxonomy `restaurant-menu-category`), shown on page 3816 by 7 Fidalgo menu-list widgets (one per category, sorted by date ASC). Price: meta `qodef_restaurant_menu_item_price`; Vietnamese line: `qodef_restaurant_menu_item_description`.

`alc-2026-12-31.php` = menu Khôi sent 31/12/2026 (MỚI.pdf). On the server, copy it to ~/fc-maintenance/2026-12-31/alc-menu/ and in /home/jkepedul/fashionistacafe.com:

    B=~/fc-maintenance/2026-12-31/alc-menu
    wp db export $B/db-before.sql                  # backup
    wp eval-file $B/alc-2026-12-31.php             # dry run
    FC_APPLY=1 wp eval-file $B/alc-2026-12-31.php  # apply (writes alc-2026-12-31.undo.json)
    wp litespeed-purge all

Undo: `FC_UNDO=1 wp eval-file $B/alc-2026-12-31.php && wp litespeed-purge all` (restores old titles, prices, VI lines, republishes removed dishes, drafts the 3 new ones). Full fallback: db-before.sql.

## Set Lunch (page 4041, /set-menus/)

`lunch-2026-12-31.php` replaces the Lunch starters/mains text, adds a text block after "Dessert Of The Day" (complimentary drinks, 2 courses VND 400,000++ / 3 courses VND 450,000++, VAT note), and swaps the 2 Lunch photos for `lunch-2026-12-31/fc-lunch-chicken-2026.jpg` and `fc-lunch-tuna-salad-2026.jpg` (square crops of Khôi's photos). Copy the script AND those 2 jpgs into the same folder on the server, then dry run / `FC_APPLY=1` / purge as above. Undo: `FC_UNDO=1` (restores the old page data; uploaded photos stay in the media library).

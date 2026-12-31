# À la Carte menu updates (WordPress page 3816)

`alc-2026-12-31.php` sets the page to the menu Khôi sent on 31/12/2026 (MỚI.pdf).

On the server, in /home/jkepedul/fashionistacafe.com:

    B=~/fc-maintenance/2026-12-31/alc-menu; mkdir -p $B
    wp post meta get 3816 _elementor_data > $B/elementor_data.before.json
    wp db export $B/db-before.sql
    wp eval-file alc-2026-12-31.php              # dry run, prints the plan
    FC_APPLY=1 wp eval-file alc-2026-12-31.php   # writes
    wp litespeed-purge all

Undo (puts the old menu back exactly):

    wp eval 'update_metadata("post",3816,"_elementor_data",wp_slash(file_get_contents(getenv("HOME")."/fc-maintenance/2026-12-31/alc-menu/elementor_data.before.json"))); delete_post_meta(3816,"_elementor_element_cache"); \Elementor\Plugin::$instance->files_manager->clear_cache();'
    wp litespeed-purge all

<?php
/*
 * Update the À la Carte menu to the menu of 31/12/2026 (MỚI.pdf).
 * Dishes are posts (post_type restaurant-menu, taxonomy restaurant-menu-category),
 * price in meta qodef_restaurant_menu_item_price, Vietnamese line in qodef_restaurant_menu_item_description.
 *   wp eval-file alc-2026-12-31.php            -> dry run, changes nothing
 *   FC_APPLY=1 wp eval-file alc-2026-12-31.php -> applies; writes an undo file next to the script
 * Removed dishes become drafts (not deleted). Undo: FC_UNDO=1 wp eval-file alc-2026-12-31.php
 */
$apply = getenv('FC_APPLY') === '1';
$undo  = getenv('FC_UNDO') === '1';
$PT = 'restaurant-menu'; $TAX = 'restaurant-menu-category';
$KP = 'qodef_restaurant_menu_item_price'; $KD = 'qodef_restaurant_menu_item_description';
$undo_file = __DIR__ . '/alc-2026-12-31.undo.json';

if ($undo) {
  $u = json_decode(file_get_contents($undo_file), true);
  foreach ($u['changed'] as $id => $c) {
    wp_update_post(['ID'=>$id, 'post_title'=>$c['title'], 'post_status'=>$c['status']]);
    update_post_meta($id, $KP, $c['price']);
    update_post_meta($id, $KD, wp_slash($c['desc']));
    echo "restored $id {$c['title']}\n";
  }
  foreach ($u['created'] as $id) { wp_update_post(['ID'=>$id, 'post_status'=>'draft']); echo "new dish $id -> draft\n"; }
  if (function_exists('do_action')) do_action('litespeed_purge_all');
  echo "UNDO done\n"; exit(0);
}

// [id, new price, optional new title, optional new VI line]; null id = new dish [null, price, title, vi, category slug]
$keep = [
  11909 => ['150'], 12372 => ['150'],                                   // soup
  11906 => ['250'], 11903 => ['290'], 11905 => ['300'], 11907 => ['300'], 11908 => ['390'], // entrees
  11913 => ['350', null, 'Phở lá vịt quay, bắp non, nấm đông cô hầm, nước dùng hương truffle'],
  11916 => ['300'], 11918 => ['300'],                                   // pasta
  11919 => ['370'], 11923 => ['400'],
  11925 => ['490', null, 'Vịt Long An hong khô, cà rốt mật ong, rau chân vịt bọc nếp than, xốt dâu tằm'],
  11926 => ['650', 'Angus Filet mignon, potato fondant, mushrooms, red wine sauce', 'Thăn nội bò, khoai ngàn lớp chiên, nấm nướng, xốt vang đỏ'],
  11933 => ['150'], 11934 => ['150'], 12374 => ['150'],                 // desserts
  11940 => ['250', 'Three cheeses'], 12659 => ['250'],                  // to share
  11935 => ['90'], 11936 => ['90'], 11937 => ['90'],                    // sides
];
$remove = [11904, 11917, 12373, 11920, 12375, 12376];
$new = [
  ['entrees',       '290', 'Chicken roulade mushroom, pistachio sauce and fermented green apple', 'Gà cuộn nấm sốt hạt dẻ cười và táo xanh lên men', 11905],
  ['pasta-noodles', '300', 'Pepperoni creamy spicy vodka', 'Nui Ý sốt kem rượu vodka cay và pepperoni', 11918],
  ['main-courses',  '400', 'Pan-seared Alaska black cod, white wine vinegar sauce, brussels sprouts and mashed potato', 'Cá tuyết Alaska áp chảo, sốt dấm rượu vang trắng, bắp cải baby và khoai tây nghiền', 11923],
];

$err = 0; $u = ['changed'=>[], 'created'=>[]];
$all = array_merge(array_keys($keep), $remove);
foreach ($all as $id) {
  $p = get_post($id);
  if (!$p || $p->post_type !== $PT || $p->post_status !== 'publish') { echo "!! $id missing / not a published dish\n"; $err++; continue; }
  $u['changed'][$id] = ['title'=>$p->post_title, 'status'=>$p->post_status, 'price'=>(string)get_post_meta($id,$KP,true), 'desc'=>(string)get_post_meta($id,$KD,true)];
}
foreach ($new as $n) {
  if (!term_exists($n[0], $TAX)) { echo "!! category {$n[0]} not found\n"; $err++; }
  $dup = get_posts(['post_type'=>$PT,'post_status'=>'any','title'=>$n[2],'numberposts'=>1]);
  if ($dup) { echo "!! '{$n[2]}' already exists (id {$dup[0]->ID})\n"; $err++; }
}
// VI line must be in the description meta for dishes whose VI line changes
foreach ($keep as $id => $k) if (!empty($k[2]) && isset($u['changed'][$id]) && $u['changed'][$id]['desc'] === '') { echo "!! $id has no $KD, VI line is stored elsewhere\n"; $err++; }

foreach ($keep as $id => $k) {
  if (!isset($u['changed'][$id])) continue; $b = $u['changed'][$id];
  $t = $k[1] ?? $b['title']; $d = $k[2] ?? $b['desc'];
  if ($b['price'] === $k[0] && $t === $b['title'] && $d === $b['desc']) { echo "= $id {$b['title']} | {$b['price']}\n"; continue; }
  echo "~ $id {$b['title']} | {$b['price']} | {$b['desc']}\n     -> $t | {$k[0]} | $d\n";
}
foreach ($remove as $id) if (isset($u['changed'][$id])) echo "- $id {$u['changed'][$id]['title']} | {$u['changed'][$id]['price']}  -> draft\n";
foreach ($new as $n) echo "+ NEW [{$n[0]}] {$n[2]} | {$n[1]} | {$n[3]}\n";

if ($err) { echo "STOP: $err problem(s), nothing written\n"; exit(1); }
if (!$apply) { echo "DRY RUN ok, nothing written (FC_APPLY=1 to write)\n"; exit(0); }
if (file_exists($undo_file)) { echo "STOP: undo file already exists, refusing to apply twice\n"; exit(1); }
file_put_contents($undo_file, wp_json_encode($u, JSON_PRETTY_PRINT|JSON_UNESCAPED_UNICODE));

foreach ($keep as $id => $k) {
  update_post_meta($id, $KP, $k[0]);
  if (!empty($k[1])) wp_update_post(['ID'=>$id, 'post_title'=>$k[1]]);
  if (!empty($k[2])) update_post_meta($id, $KD, wp_slash($k[2]));
}
foreach ($remove as $id) wp_update_post(['ID'=>$id, 'post_status'=>'draft']);
foreach ($new as $n) {
  $src = $n[4];
  $id = wp_insert_post(['post_type'=>$PT, 'post_status'=>'publish', 'post_title'=>$n[2], 'post_author'=>get_post($src)->post_author], true);
  if (is_wp_error($id)) { echo "!! insert failed: ".$id->get_error_message()."\n"; continue; }
  foreach (get_post_meta($src) as $mk => $vals) if (strpos($mk, 'qodef_') === 0) update_post_meta($id, $mk, maybe_unserialize($vals[0]));
  update_post_meta($id, $KP, $n[1]);
  update_post_meta($id, $KD, wp_slash($n[3]));
  wp_set_object_terms($id, $n[0], $TAX);
  $u['created'][] = $id;
  echo "created $id {$n[2]}\n";
}
file_put_contents($undo_file, wp_json_encode($u, JSON_PRETTY_PRINT|JSON_UNESCAPED_UNICODE));
if (class_exists('\Elementor\Plugin')) \Elementor\Plugin::$instance->files_manager->clear_cache();
delete_post_meta(3816, '_elementor_element_cache'); clean_post_cache(3816);
echo "WRITTEN. undo file: $undo_file\n";

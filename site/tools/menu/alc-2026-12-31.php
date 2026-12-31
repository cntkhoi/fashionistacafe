<?php
/*
 * Update the À la Carte page (post 3816) to the menu of 31/12/2026 (MỚI.pdf).
 * Run:  wp eval-file alc-2026-12-31.php            -> dry run, prints the plan, changes nothing
 *       FC_APPLY=1 wp eval-file alc-2026-12-31.php -> writes _elementor_data, clears Elementor CSS
 * Restore: see the backup command in the README next to this file.
 */
$post_id = 3816;
$apply   = getenv('FC_APPLY') === '1';

// New menu, per section. 'old' = existing dish title to reuse (keeps its item); null = new dish.
// Sections are found by a dish that is in the section today.
$menu = [
 'soup' => ['find' => 'Green pea soup', 'items' => [
  ['old'=>'Green pea soup', 'p'=>'150'],
  ['old'=>'Mushroom soup', 'p'=>'150'],
 ]],
 'entree' => ['find' => 'Tuna Nicoise', 'items' => [
  ['old'=>'Tuna Nicoise', 'p'=>'250'],
  ['old'=>'Tiger prawns, zucchini', 'p'=>'290'],
  ['old'=>null, 'p'=>'290', 't'=>'Chicken roulade mushroom, pistachio sauce and fermented green apple', 'd'=>'Gà cuộn nấm sốt hạt dẻ cười và táo xanh lên men'],
  ['old'=>'Shredded braised beef', 'p'=>'300'],
  ['old'=>'Japanese scallops', 'p'=>'300'],
  ['old'=>'Foie gras', 'p'=>'390'],
 ]],
 'pasta' => ['find' => 'Ricotta pasta', 'items' => [
  ['old'=>'Truffle-infused Pho', 'p'=>'350', 'd'=>'Phở lá vịt quay, bắp non, nấm đông cô hầm, nước dùng hương truffle'],
  ['old'=>'Tiger prawn pasta', 'p'=>'300'],
  ['old'=>null, 'p'=>'300', 't'=>'Pepperoni creamy spicy vodka', 'd'=>'Nui Ý sốt kem rượu vodka cay và pepperoni'],
  ['old'=>'Ricotta pasta', 'p'=>'300'],
 ]],
 'main' => ['find' => 'Braised beef short ribs', 'items' => [
  ['old'=>'Pan-seared salmon', 'p'=>'370'],
  ['old'=>null, 'p'=>'400', 't'=>'Pan-seared Alaska black cod, white wine vinegar sauce, brussels sprouts and mashed potato', 'd'=>'Cá tuyết Alaska áp chảo, sốt dấm rượu vang trắng, bắp cải baby và khoai tây nghiền'],
  ['old'=>'Braised beef short ribs', 'p'=>'400'],
  ['old'=>'Dry-aged duck breast', 'p'=>'490', 'd'=>'Vịt Long An hong khô, cà rốt mật ong, rau chân vịt bọc nếp than, xốt dâu tằm'],
  ['old'=>'Angus Filet', 'p'=>'650', 't'=>'Angus Filet mignon, potato fondant, mushrooms, red wine sauce', 'd'=>'Thăn nội bò, khoai ngàn lớp chiên, nấm nướng, xốt vang đỏ'],
 ]],
 'dessert' => ['find' => 'Crème caramel', 'items' => [
  ['old'=>'Crème caramel', 'p'=>'150'],
  ['old'=>'Chocolate hazelnut', 'p'=>'150'],
  ['old'=>'Yogurt parfait', 'p'=>'150'],
 ]],
 'share' => ['find' => 'Cold cuts', 'items' => [
  ['old'=>'Cold cuts', 'p'=>'250'],
  ['old'=>'Three Cheese', 'p'=>'250', 't'=>'Three cheeses'],
 ]],
 'sides' => ['find' => 'Grilled Asparagus', 'items' => [
  ['old'=>'Grilled Asparagus', 'p'=>'90'],
  ['old'=>'Mashed Potato', 'p'=>'90'],
  ['old'=>'French fries', 'p'=>'90'],
 ]],
];

function fc_norm($s){ return trim(preg_replace('/\s+/u',' ', wp_strip_all_tags((string)$s))); }

$raw = get_post_meta($post_id, '_elementor_data', true);
if (!$raw) { fwrite(STDERR, "no _elementor_data\n"); exit(1); }
$data = json_decode($raw, true);
if (!is_array($data)) { fwrite(STDERR, "json decode failed\n"); exit(1); }

// collect references to every menu list widget
$lists = [];
$walk = function (&$els) use (&$walk, &$lists) {
  foreach ($els as &$el) {
    if (($el['widgetType'] ?? '') === 'fidalgo_core_restaurant_menu_list') $lists[] = &$el;
    if (!empty($el['elements'])) $walk($el['elements']);
  }
};
$walk($data);
echo "menu list widgets: ".count($lists)."\n";

// figure out the repeater key and the title/price/description field names
function fc_repeater(&$settings){ foreach ($settings as $k=>$v) if (is_array($v) && isset($v[0]) && is_array($v[0])) return $k; return null; }

$errors = 0; $log = [];
foreach ($menu as $name => $sec) {
  $hit = null;
  foreach ($lists as $i => &$w) {
    $rk = fc_repeater($w['settings']); if (!$rk) continue;
    foreach ($w['settings'][$rk] as $it) foreach ($it as $v) if (is_string($v) && stripos(fc_norm($v), $sec['find']) === 0) { $hit = $i; break 2; }
  }
  unset($w);
  if ($hit === null) { echo "!! section $name not found\n"; $errors++; continue; }
  $w = &$lists[$hit];
  $rk = fc_repeater($w['settings']);
  $old = $w['settings'][$rk];
  // field names from the first item: the price is the short numeric one; title = field matching a known dish
  $tk = $pk = $dk = null;
  foreach ($old[0] as $k=>$v) {
    if ($k === '_id' || !is_string($v)) continue;
    if (preg_match('/^\s*\d{2,4}\s*$/', $v)) $pk = $k;
  }
  foreach ($old as $it) foreach ($it as $k=>$v) if (is_string($v) && $k!=='_id' && $k!==$pk) {
    foreach ($sec['items'] as $n) if ($n['old'] && stripos(fc_norm($v), $n['old']) === 0) $tk = $k;
  }
  foreach ($old[0] as $k=>$v) if (is_string($v) && !in_array($k, ['_id',$tk,$pk], true) && preg_match('/\p{L}{3}/u', $v)) { $dk = $dk ?? $k; }
  if (!$tk || !$pk || !$dk) { echo "!! $name: fields not found (t=$tk p=$pk d=$dk)\n"; $errors++; continue; }
  $new = []; $used = [];
  foreach ($sec['items'] as $n) {
    if ($n['old']) {
      $found = null;
      foreach ($old as $j=>$it) if (stripos(fc_norm($it[$tk]), $n['old']) === 0) { $found = $j; break; }
      if ($found === null) { echo "!! $name: dish '{$n['old']}' not on the page\n"; $errors++; continue; }
      $it = $old[$found]; $used[] = $found;
    } else {
      $it = $old[0]; $it['_id'] = substr(md5(uniqid('', true)), 0, 7);
    }
    $before = [fc_norm($it[$tk]), fc_norm($it[$pk]), fc_norm($it[$dk])];
    $it[$pk] = $n['p'];
    if (isset($n['t'])) $it[$tk] = $n['t'];
    if (isset($n['d'])) $it[$dk] = $n['d'];
    $after = [fc_norm($it[$tk]), fc_norm($it[$pk]), fc_norm($it[$dk])];
    if (!$n['old']) $log[] = "$name  + NEW  {$after[0]} | {$after[1]} | {$after[2]}";
    elseif ($before !== $after) $log[] = "$name  ~ {$before[0]} | {$before[1]} | {$before[2]}\n          -> {$after[0]} | {$after[1]} | {$after[2]}";
    else $log[] = "$name  = {$after[0]} | {$after[1]}";
    $new[] = $it;
  }
  foreach ($old as $j=>$it) if (!in_array($j, $used, true)) $log[] = "$name  - REMOVED  ".fc_norm($it[$tk])." | ".fc_norm($it[$pk])." | ".fc_norm($it[$dk]);
  $w['settings'][$rk] = $new;
  unset($w);
}
echo implode("\n", $log), "\n";
if ($errors) { echo "STOP: $errors problem(s), nothing written\n"; exit(1); }
if (!$apply) { echo "DRY RUN ok, nothing written (set FC_APPLY=1 to write)\n"; exit(0); }

$json = wp_json_encode($data);
update_metadata('post', $post_id, '_elementor_data', wp_slash($json));
if (class_exists('\Elementor\Plugin')) { \Elementor\Plugin::$instance->files_manager->clear_cache(); }
delete_post_meta($post_id, "_elementor_element_cache");
clean_post_cache($post_id);
echo "WRITTEN. new length ".strlen($json)."\n";

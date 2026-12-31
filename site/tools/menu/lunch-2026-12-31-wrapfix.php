<?php
// Set Menus (4041): keep phrases on one line in the new Lunch text (Khôi's rule: no phrase split across lines).
// wp eval-file lunch-2026-12-31-wrapfix.php  (dry run)  |  FC_APPLY=1 ... (write)
$post_id = 4041; $apply = getenv('FC_APPLY') === '1';
$map = [
  'Thịt Heo Muối' => 'Thịt&nbsp;Heo&nbsp;Muối',
  'Đậu Hà Lan' => 'Đậu&nbsp;Hà&nbsp;Lan',
  '5% service charge' => '5%&nbsp;service&nbsp;charge',
  '8% VAT' => '8%&nbsp;VAT',
];
$raw = get_post_meta($post_id, '_elementor_data', true); $data = json_decode($raw, true);
if (!is_array($data)) { echo "!! cannot read\n"; exit(1); }
$n = 0;
$walk = function (&$els) use (&$walk, &$n, $map) { foreach ($els as &$el) {
  if (($el['widgetType'] ?? '') === 'text-editor' && isset($el['settings']['editor']) && strpos($el['settings']['editor'], 'Corn Velout') !== false || (isset($el['settings']['editor']) && strpos($el['settings']['editor'], 'Complimentary Drinks') !== false)) {
    foreach ($map as $a => $b) { $c = substr_count($el['settings']['editor'], $a); if ($c) { echo "~ {$el['id']}: '$a' x$c\n"; $n += $c; $el['settings']['editor'] = str_replace($a, $b, $el['settings']['editor']); } }
  }
  if (!empty($el['elements'])) $walk($el['elements']); } };
$walk($data);
if ($n < 3) { echo "STOP: expected at least 3 replacements, got $n\n"; exit(1); }
if (!$apply) { echo "DRY RUN ok\n"; exit(0); }
file_put_contents(__DIR__.'/lunch-2026-12-31-wrapfix.undo.json', $raw);
update_metadata('post', $post_id, '_elementor_data', wp_slash(wp_json_encode($data)));
if (class_exists('\Elementor\Plugin')) \Elementor\Plugin::$instance->files_manager->clear_cache();
delete_post_meta($post_id, '_elementor_element_cache'); clean_post_cache($post_id);
echo "WRITTEN\n";

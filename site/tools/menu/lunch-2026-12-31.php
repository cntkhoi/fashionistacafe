<?php
/*
 * Set Menus page (post 4041): replace the Lunch section with the lunch menu of 31/12/2026
 * (set-lunch-menu_11x21.pdf) and its 2 photos with the new chicken / tuna salad photos.
 *   wp eval-file lunch-2026-12-31.php            -> dry run
 *   FC_APPLY=1 wp eval-file lunch-2026-12-31.php -> apply (saves undo file first)
 *   FC_UNDO=1 wp eval-file lunch-2026-12-31.php  -> put the old Lunch section back
 * Photos must sit next to this script: fc-lunch-chicken-2026.jpg, fc-lunch-tuna-salad-2026.jpg
 */
$post_id = 4041; $dir = __DIR__;
$apply = getenv('FC_APPLY') === '1'; $undo = getenv('FC_UNDO') === '1';
$undo_file = "$dir/lunch-2026-12-31.undo.json";
function fc_flush($id){ if (class_exists('\Elementor\Plugin')) \Elementor\Plugin::$instance->files_manager->clear_cache(); delete_post_meta($id,'_elementor_element_cache'); clean_post_cache($id); }
if ($undo) { update_metadata('post',$post_id,'_elementor_data', wp_slash(file_get_contents($undo_file))); fc_flush($post_id); echo "UNDO done\n"; exit(0); }

function fc_dish($en, $vi) { return '<p><span style="color: #dbdbdb;">'.esc_html($en).'</span></p><p><span style="color: #999999;"><em>'.esc_html($vi).'</em></span></p>'; }
$or = '<p><span style="color: #ffffff;">Or</span></p>';
$starter = fc_dish('Tuna Salad, Hue Chilli & Avocado', 'Salad Cá Ngừ, Ớt Huế & Bơ Xanh') . $or . fc_dish('Corn Velouté, Snap Peas & Ham', 'Súp Kem Bắp, Đậu Hà Lan & Thịt Heo Muối');
$main    = fc_dish('Chicken Roulade, Truffle & Flan', 'Gà Cuộn Nấm Truffle & Kem Flan') . $or . fc_dish('Sea Bass, Chilli Sambal & XO Sauce', 'Cá Chẽm, Sốt Ớt Sambal & Sốt XO');
$after   = '<p><span style="color: #dbdbdb;">Complimentary Drinks</span></p>'
         . '<p><span style="color: #dbdbdb;">2 Courses&nbsp;·&nbsp;VND&nbsp;400,000++<br />3 Courses&nbsp;·&nbsp;VND&nbsp;450,000++</span></p>'
         . '<p><span style="color: #999999;"><em>Prices exclude 8% VAT &amp; 5% service charge.</em></span></p>';
$imgs = ['9781a4b' => ['fc-lunch-chicken-2026.jpg', 'Chicken roulade with truffle and flan from the lunch set'],
         'adef655' => ['fc-lunch-tuna-salad-2026.jpg', 'Tuna salad with Hue chilli and avocado from the lunch set']];

$raw = get_post_meta($post_id, '_elementor_data', true);
$data = json_decode($raw, true);
if (!is_array($data)) { echo "!! cannot read _elementor_data\n"; exit(1); }

$err = 0; $found = [];
$walk = function (&$els) use (&$walk, &$found, &$err, $starter, $main, $after, $imgs, $apply) {
  foreach ($els as $i => &$el) {
    $id = $el['id'] ?? '';
    if ($id === '3ea9a4c' || $id === '62bb4e5') {
      if (!isset($el['settings']['editor'])) { echo "!! $id has no editor field\n"; $err++; }
      else { echo "~ $id text: ".trim(preg_replace('/\s+/',' ',wp_strip_all_tags($el['settings']['editor'])))."\n   -> ".wp_strip_all_tags($id==='3ea9a4c'?$starter:$main)."\n"; $el['settings']['editor'] = $id==='3ea9a4c'?$starter:$main; }
      $found[$id] = 1;
    }
    if (isset($imgs[$id])) {
      $k = null; foreach ($el['settings'] as $sk=>$sv) if (is_array($sv) && isset($sv['url'])) { $k = $sk; break; }
      if (!$k) { echo "!! $id: no image field\n"; $err++; }
      else { echo "~ $id image: {$el['settings'][$k]['url']} -> {$imgs[$id][0]}\n"; $found[$id] = $k; }
    }
    if ($id === 'e070ecf') {
      $found['e070ecf'] = 1;
    }
    if ($id === '3ea9a4c') $GLOBALS['fc_tpl'] = $el;
    if (!empty($el['elements'])) $walk($el['elements']);
  }
};
$walk($data);
foreach (['3ea9a4c','62bb4e5','9781a4b','adef655','e070ecf'] as $need) if (empty($found[$need])) { echo "!! widget $need not found\n"; $err++; }
foreach ($imgs as $f) if (!file_exists("$dir/{$f[0]}")) { echo "!! missing photo $dir/{$f[0]}\n"; $err++; }
echo "+ new text after 'Dessert Of The Day': ".wp_strip_all_tags(str_replace('<br />',' / ',$after))."\n";
if ($err) { echo "STOP: $err problem(s), nothing written\n"; exit(1); }
if (!$apply) { echo "DRY RUN ok, nothing written (FC_APPLY=1 to write)\n"; exit(0); }
if (file_exists($undo_file)) { echo "STOP: undo file exists, refusing to apply twice\n"; exit(1); }
file_put_contents($undo_file, $raw);

// insert the prices/drinks text widget after "Dessert Of The Day"
$new = $GLOBALS['fc_tpl']; $new['id'] = substr(md5(uniqid('',true)),0,7); $new['settings']['editor'] = $after;
$ins = function (&$els) use (&$ins, $new) {
  foreach ($els as $i => $el) {
    if (($el['id'] ?? '') === 'e070ecf') { array_splice($els, $i + 1, 0, [$new]); return true; }
    if (!empty($el['elements']) && $ins($els[$i]['elements'])) return true;
  }
  return false;
};
if (!$ins($data)) { echo "!! insert failed\n"; exit(1); }

// photos
require_once ABSPATH.'wp-admin/includes/image.php'; require_once ABSPATH.'wp-admin/includes/file.php'; require_once ABSPATH.'wp-admin/includes/media.php';
$set_img = function (&$els) use (&$set_img, $imgs, $found, $dir) {
  foreach ($els as &$el) {
    $id = $el['id'] ?? '';
    if (isset($imgs[$id])) {
      $tmp = wp_tempnam($imgs[$id][0]); copy("$dir/{$imgs[$id][0]}", $tmp);
      $att = media_handle_sideload(['name'=>$imgs[$id][0], 'tmp_name'=>$tmp], 0, $imgs[$id][1]);
      if (is_wp_error($att)) { echo "!! upload failed: ".$att->get_error_message()."\n"; continue; }
      update_post_meta($att, '_wp_attachment_image_alt', $imgs[$id][1]);
      $el['settings'][$found[$id]] = array_merge($el['settings'][$found[$id]], ['id'=>$att, 'url'=>wp_get_attachment_url($att)]);
      echo "uploaded $att ".wp_get_attachment_url($att)."\n";
    }
    if (!empty($el['elements'])) $set_img($el['elements']);
  }
};
$set_img($data);
update_metadata('post', $post_id, '_elementor_data', wp_slash(wp_json_encode($data)));
fc_flush($post_id);
echo "WRITTEN. undo file: $undo_file\n";

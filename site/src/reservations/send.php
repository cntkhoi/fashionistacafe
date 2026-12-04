<?php
/**
 * Fashionista Café: reservation form mailer (replaces Contact Form 7).
 *
 * Receives the form on /reservations/ (and the same form on Home, A la Carte,
 * Set Menus), checks it, emails it to the restaurant and keeps a copy in a
 * CSV file OUTSIDE the web root, so no request is lost if email fails.
 *
 * Optional settings file (outside the web root, never in git):
 *   <one folder above the document root>/fc-reserve-config.php
 *   <?php return ['to' => ['a@x.com','b@y.com'], 'from' => 'no-reply@fashionistacafe.com'];
 */
declare(strict_types=1);
header('Content-Type: application/json; charset=utf-8');
header('X-Robots-Tag: noindex');
header('Cache-Control: no-store');

function out(string $status, array $extra = []): void {
    echo json_encode(['status' => $status] + $extra, JSON_UNESCAPED_UNICODE);
    exit;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') { http_response_code(405); out('failed'); }

$docroot = rtrim((string)($_SERVER['DOCUMENT_ROOT'] ?? dirname(__DIR__)), '/');
$private = dirname($docroot);                 // one level above the web root
$config  = [
    'to'   => ['sales_fashionistacafe@enzo-leo.com'],
    'from' => 'no-reply@fashionistacafe.com',
    'subject_prefix' => '[Fashionista Café] Reservation',
];
if (is_file($private . '/fc-reserve-config.php')) {
    $c = include $private . '/fc-reserve-config.php';
    if (is_array($c)) $config = array_merge($config, $c);
}

/* ---- spam checks (replace the old image CAPTCHA / reCAPTCHA) ---- */
$hp   = trim((string)($_POST['website'] ?? ''));
$t    = (int)($_POST['fc_t'] ?? 0);           // ms the visitor spent on the page
$js   = (string)($_POST['fc_js'] ?? '');
if ($hp !== '' || $t < 3000 || strpos($js, 'fc-') !== 0) out('sent'); // pretend success to bots

// at most 5 requests per IP per 10 minutes
$ip   = (string)($_SERVER['REMOTE_ADDR'] ?? '0');
$rl   = sys_get_temp_dir() . '/fc-reserve-' . hash('sha256', $ip . __FILE__);
$hits = array_filter(array_map('intval', is_file($rl) ? explode(',', (string)file_get_contents($rl)) : []), fn($x) => $x > time() - 600);
if (count($hits) >= 5) out('failed', ['reason' => 'rate']);
$hits[] = time();
@file_put_contents($rl, implode(',', $hits), LOCK_EX);

/* ---- validate ---- */
function field(string $k, int $max = 400): string {
    $v = trim((string)($_POST[$k] ?? ''));
    $v = preg_replace('/[\r\n]+/', ' ', $v) ?? '';   // no header injection
    return mb_substr($v, 0, $max);
}
$d = [
    'name'   => field('customer_name'),
    'phone'  => field('customer_phone', 40),
    'email'  => field('customer_email', 200),
    'guests' => field('quantity_guest', 5),
    'date'   => field('date_order', 10),
    'time'   => field('time_order', 10),
    'notes'  => mb_substr(trim((string)($_POST['ghi_chu'] ?? '')), 0, 2000),
    'page'   => field('page', 200),
];
$errors = [];
if ($d['name'] === '')  $errors['customer_name'] = 'Please fill out this field.';
if (strlen(preg_replace('/\D/', '', $d['phone']) ?? '') < 8) $errors['customer_phone'] = 'Please enter a valid phone number.';
if (!filter_var($d['email'], FILTER_VALIDATE_EMAIL)) $errors['customer_email'] = 'Please enter a valid email address.';
if ((int)$d['guests'] < 1 || (int)$d['guests'] > 200) $errors['quantity_guest'] = 'Please enter the number of guests.';
if (!preg_match('/^\d{4}-\d{2}-\d{2}$/', $d['date'])) $errors['date_order'] = 'Please choose a date.';
if (!preg_match('/^\d{2}:\d{2} (AM|PM)$/', $d['time'])) $errors['time_order'] = 'Please choose a time.';
if ($errors) out('invalid', ['fields' => $errors]);

/* ---- keep a copy (outside web root) ---- */
date_default_timezone_set('Asia/Ho_Chi_Minh');
$dir = $private . '/fc-reservations';
if (!is_dir($dir)) @mkdir($dir, 0700, true);
if (is_dir($dir)) {
    $fh = @fopen($dir . '/' . date('Y-m') . '.csv', 'a');
    if ($fh) {
        fputcsv($fh, [date('Y-m-d H:i:s'), $d['name'], $d['phone'], $d['email'], $d['guests'], $d['date'], $d['time'], $d['notes'], $d['page'], $ip]);
        fclose($fh);
    }
}

/* ---- email ---- */
$dateNice = DateTime::createFromFormat('Y-m-d', $d['date']);
$dateNice = $dateNice ? $dateNice->format('l, d/m/Y') : $d['date'];
$body = "New reservation request from fashionistacafe.com\n\n"
      . "Name:    {$d['name']}\n"
      . "Phone:   {$d['phone']}\n"
      . "Email:   {$d['email']}\n"
      . "Guests:  {$d['guests']}\n"
      . "Date:    {$dateNice}\n"
      . "Time:    {$d['time']}\n"
      . "Notes:   " . ($d['notes'] !== '' ? $d['notes'] : '-') . "\n\n"
      . "Sent from page: {$d['page']}\n"
      . "Received: " . date('d/m/Y H:i') . " (Saigon time)\n";
$subject = $config['subject_prefix'] . ': ' . $d['name'] . ' · ' . $d['guests'] . ' pax · ' . $d['date'] . ' ' . $d['time'];
$headers = [
    'From: Fashionista Café Website <' . $config['from'] . '>',
    'Reply-To: ' . $d['name'] . ' <' . $d['email'] . '>',
    'MIME-Version: 1.0',
    'Content-Type: text/plain; charset=UTF-8',
    'Content-Transfer-Encoding: 8bit',
];
$ok = @mail(implode(', ', (array)$config['to']), '=?UTF-8?B?' . base64_encode($subject) . '?=', $body, implode("\r\n", $headers), '-f' . $config['from']);

/* ---- confirmation to the guest (Contact Form 7 used to send one too) ---- */
if ($ok && ($config['guest_copy'] ?? true)) {
    $guestBody = "Dear {$d['name']},\n\n"
        . "Thank you for your reservation request at Fashionista Café. We have received the details below, "
        . "and our team will contact you shortly to confirm your table.\n\n"
        . "Guests:  {$d['guests']}\n"
        . "Date:    {$dateNice}\n"
        . "Time:    {$d['time']}\n"
        . ($d['notes'] !== '' ? "Notes:   {$d['notes']}\n" : '')
        . "\nShould you wish to change anything, simply reply to this email or call us at 096 540 1488.\n\n"
        . "We look forward to welcoming you.\n\n"
        . "Fashionista Café\n22B Phung Khac Khoan, Sai Gon Ward, Ho Chi Minh City\n096 540 1488 · fashionistacafe.com\n";
    $replyTo = (array)$config['to'];
    $guestHeaders = [
        'From: Fashionista Café <' . $config['from'] . '>',
        'Reply-To: ' . ($config['guest_reply_to'] ?? end($replyTo)),
        'MIME-Version: 1.0',
        'Content-Type: text/plain; charset=UTF-8',
        'Content-Transfer-Encoding: 8bit',
    ];
    $guestSubject = ($config['guest_subject'] ?? 'Your reservation request at Fashionista Café');
    @mail($d['email'], '=?UTF-8?B?' . base64_encode($guestSubject) . '?=', $guestBody, implode("\r\n", $guestHeaders), '-f' . $config['from']);
}
out($ok ? 'sent' : 'failed');

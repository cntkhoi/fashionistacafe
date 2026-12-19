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
 *   <?php return [
 *     'to' => ['a@x.com', 'b@y.com'],
 *     'smtp_host' => 'smtp.gmail.com', 'smtp_port' => 587,
 *     'smtp_user' => 'hello.fashionistacafe@gmail.com',
 *     'smtp_pass' => '<Google App Password, 16 letters>',
 *   ];
 * The hosting disables PHP mail() (sendmail_path=/bin/true: it reports success but drops
 * the mail), so email goes through Google's SMTP server with an App Password.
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
    'from' => '',            // defaults to smtp_user (Gmail only sends as the signed-in account)
    'smtp_host' => 'smtp.gmail.com',
    'smtp_port' => 587,
    'smtp_user' => '',
    'smtp_pass' => '',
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

// at most 8 requests per IP per 10 minutes
$ip   = (string)($_SERVER['REMOTE_ADDR'] ?? '0');
$rl   = sys_get_temp_dir() . '/fc-reserve-' . hash('sha256', $ip . __FILE__);
$hits = array_filter(array_map('intval', is_file($rl) ? explode(',', (string)file_get_contents($rl)) : []), fn($x) => $x > time() - 600);
if (count($hits) >= 8) out('failed', ['reason' => 'rate']);
$hits[] = time();
@file_put_contents($rl, implode(',', $hits), LOCK_EX);

/* ---- SMTP (STARTTLS + AUTH LOGIN), no library needed ---- */
function smtp_send(array $c, array $to, string $subject, string $body, string $fromName, string $replyTo, ?string &$err = null): bool {
    $err = null;
    $from = $c['from'] !== '' ? $c['from'] : $c['smtp_user'];
    if ($c['smtp_user'] === '' || $c['smtp_pass'] === '') { $err = 'smtp not configured'; return false; }
    $ctx = stream_context_create(['ssl' => ['verify_peer' => $c['smtp_verify'] ?? true, 'verify_peer_name' => $c['smtp_verify'] ?? true, 'peer_name' => $c['smtp_host']]]);
    $fp = @stream_socket_client('tcp://' . $c['smtp_host'] . ':' . (int)$c['smtp_port'], $en, $es, 15, STREAM_CLIENT_CONNECT, $ctx);
    if (!$fp) { $err = "connect: $es"; return false; }
    stream_set_timeout($fp, 20);
    $read = function () use ($fp): string { $r = ''; while (($l = fgets($fp, 1024)) !== false) { $r .= $l; if (strlen($l) < 4 || $l[3] === ' ') break; } return $r; };
    $cmd = function (string $line, string $want) use ($fp, $read, &$err): bool {
        if ($line !== '') fwrite($fp, $line . "\r\n");
        $r = $read();
        if (strpos($r, $want) !== 0) { $err = 'expected ' . $want . ', got: ' . trim($r); return false; } // never logs credentials
        return true;
    };
    $host = preg_replace('/[^a-z0-9.-]/i', '', (string)($_SERVER['SERVER_NAME'] ?? 'localhost')) ?: 'localhost';
    $ok = $cmd('', '220') && $cmd("EHLO $host", '250') && $cmd('STARTTLS', '220')
        && @stream_socket_enable_crypto($fp, true, STREAM_CRYPTO_METHOD_TLSv1_2_CLIENT | STREAM_CRYPTO_METHOD_TLSv1_3_CLIENT)
        && $cmd("EHLO $host", '250') && $cmd('AUTH LOGIN', '334')
        && $cmd(base64_encode($c['smtp_user']), '334') && $cmd(base64_encode($c['smtp_pass']), '235')
        && $cmd('MAIL FROM:<' . $from . '>', '250');
    foreach ($to as $rcpt) { if ($ok) $ok = $cmd('RCPT TO:<' . $rcpt . '>', '25'); }
    if ($ok) $ok = $cmd('DATA', '354');
    if ($ok) {
        $enc = fn(string $t) => '=?UTF-8?B?' . base64_encode($t) . '?=';
        $msg = 'Date: ' . date('r') . "\r\n"
             . 'From: ' . $enc($fromName) . ' <' . $from . ">\r\n"
             . 'To: ' . implode(', ', $to) . "\r\n"
             . 'Reply-To: ' . $replyTo . "\r\n"
             . 'Subject: ' . $enc($subject) . "\r\n"
             . 'Message-ID: <' . bin2hex(random_bytes(12)) . '@fashionistacafe.com>' . "\r\n"
             . "MIME-Version: 1.0\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n"
             . chunk_split(base64_encode($body), 76, "\r\n");
        fwrite($fp, $msg . ".\r\n");
        $ok = $cmd('', '250');
    }
    @fwrite($fp, "QUIT\r\n"); fclose($fp);
    return $ok;
}

/* some PHP builds on the host have no mbstring extension */
function fc_substr(string $s, int $start, int $len): string {
    if (function_exists('mb_substr')) return mb_substr($s, $start, $len, 'UTF-8');
    return preg_match('/^.{0,' . (int)$len . '}/us', $s, $m) ? $m[0] : substr($s, 0, $len);
}

/* ---- validate ---- */
function field(string $k, int $max = 400): string {
    $v = trim((string)($_POST[$k] ?? ''));
    $v = preg_replace('/[\r\n]+/', ' ', $v) ?? '';   // no header injection
    return fc_substr($v, 0, $max);
}
$d = [
    'name'   => field('customer_name'),
    'phone'  => field('customer_phone', 40),
    'email'  => field('customer_email', 200),
    'guests' => field('quantity_guest', 5),
    'date'   => field('date_order', 10),
    'time'   => field('time_order', 10),
    'notes'  => fc_substr(trim((string)($_POST['ghi_chu'] ?? '')), 0, 2000),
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
$ok = smtp_send($config, (array)$config['to'], $subject, $body, 'Fashionista Café Website', '=?UTF-8?B?' . base64_encode($d['name']) . '?= <' . $d['email'] . '>', $mailErr);
if (!$ok) error_log('[fc-reserve] restaurant mail failed: ' . $mailErr);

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
    $to = (array)$config['to'];
    $guestSubject = ($config['guest_subject'] ?? 'Your reservation request at Fashionista Café');
    if (!smtp_send($config, [$d['email']], $guestSubject, $guestBody, 'Fashionista Café', (string)($config['guest_reply_to'] ?? end($to)), $gErr))
        error_log('[fc-reserve] guest mail failed: ' . $gErr);
}
out($ok ? 'sent' : 'failed');

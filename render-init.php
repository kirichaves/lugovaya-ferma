<?php
// First-start setup only. Credentials are supplied via private environment variables.
if (PHP_SAPI !== 'cli') exit(1);
function stop(string $message): never { fwrite(STDERR, $message . PHP_EOL); exit(1); }
function validSecret(string $value): bool {
    return strlen($value) >= 12 && strlen($value) <= 72 && !str_contains($value, "\0")
        && !in_array($value, ['FieldStaff2026!', 'FieldBuyer2026!'], true);
}
$dir = getenv('FERMA_DATA_DIR') ?: __DIR__ . '/var';
if (!is_dir($dir) && !mkdir($dir, 0700, true)) stop('Cannot create data directory.');
$real = realpath($dir); $web = realpath(__DIR__ . '/public');
if (!$real || !$web || $real === $web || str_starts_with($real, $web . DIRECTORY_SEPARATOR)) stop('Data directory must be outside public.');
$file = $real . '/state.json';
if (is_file($file)) {
    $existing = json_decode(file_get_contents($file), true);
    if (($existing['demo'] ?? null) !== false || ($existing['users']['staff']['role'] ?? null) !== 'staff') stop('Existing storage is not a valid public-mode state.');
    exit(0);
}
$staff = getenv('FERMA_STAFF_PASSWORD') ?: '';
$buyer = getenv('FERMA_BUYER_PASSWORD') ?: '';
if (!validSecret($staff) || !validSecret($buyer) || $staff === $buyer) stop('Set distinct FERMA_STAFF_PASSWORD and FERMA_BUYER_PASSWORD secrets (12–72 bytes; not local demo passwords).');
$state = ['users' => [
    'staff' => ['hash' => password_hash($staff, PASSWORD_DEFAULT), 'role' => 'staff'],
    'buyer' => ['hash' => password_hash($buyer, PASSWORD_DEFAULT), 'role' => 'buyer'],
], 'messages' => [], 'availability' => [], 'attempts' => [], 'demo' => false];
$tmp = tempnam($real, 'state-');
if (!$tmp) stop('Cannot create state file.');
chmod($tmp, 0600);
if (file_put_contents($tmp, json_encode($state, JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR)) === false || !rename($tmp, $file)) { @unlink($tmp); stop('Cannot save state.'); }
echo "Initial accounts configured.\n";

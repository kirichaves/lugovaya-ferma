<?php
// Render terminates TLS and redirects external HTTP requests to HTTPS.
if (str_starts_with(getenv('RENDER_EXTERNAL_URL') ?: '', 'https://')) {
    $_SERVER['HTTPS'] = 'on';
}
return require __DIR__ . '/router.php';

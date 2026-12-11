<?php
// Только явные публичные маршруты и статические файлы.
$path=rawurldecode(parse_url($_SERVER['REQUEST_URI'],PHP_URL_PATH)??'/');
if(preg_match('~^/assets/(?:[a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+\.(?:css|js|svg|png|jpe?g|webp)$~D',$path)&&is_file(__DIR__.'/public'.$path))return false;
if(in_array($path,['/robots.txt','/sitemap.xml'],true)&&is_file(__DIR__.'/public'.$path))return false;
if(!in_array($path,['/','/index.php'],true))$_GET['page']='404';
require __DIR__.'/public/index.php';

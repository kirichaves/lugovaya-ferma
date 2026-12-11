<?php
// Запускать из командной строки после получения реального HTTPS-адреса.
if(PHP_SAPI!=='cli')exit;
$base=rtrim($argv[1]??'','/');
if(!filter_var($base,FILTER_VALIDATE_URL)||parse_url($base,PHP_URL_SCHEME)!=='https'||parse_url($base,PHP_URL_QUERY)||parse_url($base,PHP_URL_FRAGMENT)){fwrite(STDERR,"Укажите действующий HTTPS-адрес сайта.\n");exit(1);}
$xml="<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<urlset xmlns=\"http://www.sitemaps.org/schemas/sitemap/0.9\">\n";
foreach(['home','about','catalog','guides','news','contacts','sitemap'] as $p)$xml.='  <url><loc>'.htmlspecialchars($base.'/index.php?page='.$p,ENT_XML1,'UTF-8')."</loc></url>\n";
$root=dirname(__DIR__).'/public';file_put_contents($root.'/sitemap.xml',$xml."</urlset>\n");$robots=file_get_contents($root.'/robots.txt');$robots=preg_replace('/^Sitemap:.*\R?/m','',$robots);file_put_contents($root.'/robots.txt',rtrim($robots)."\nSitemap: $base/sitemap.xml\n");echo "Карта сайта создана.\n";

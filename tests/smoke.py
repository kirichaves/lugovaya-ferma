"""Локальная проверка через HTTP. Python 3 + requests; запускает временный PHP-сервер."""
import os, re, subprocess, tempfile, time, socket
from pathlib import Path
import requests
ROOT=Path(__file__).resolve().parents[1]
def check(label, condition):
    assert condition, label
    print('OK — '+label)
def start(env):
    with socket.socket() as s:
        s.bind(('127.0.0.1',0)); port=s.getsockname()[1]
    base=f'http://127.0.0.1:{port}'
    p=subprocess.Popen(['php','-S',f'127.0.0.1:{port}','-t','public','router.php'],cwd=ROOT,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for _ in range(50):
        try: requests.get(base,timeout=.2);break
        except requests.RequestException:time.sleep(.1)
    return p,base
with tempfile.TemporaryDirectory() as d:
    proc,base=start(dict(os.environ,FERMA_DEMO='1',FERMA_DATA_DIR=d))
    try:
        b=requests.Session(); st=requests.Session(); other=requests.Session()
        def page(name='account',session=b,**kw):return session.get(base+'/index.php',params={'page':name,**kw},timeout=5)
        def token(session):return re.search(r'name="csrf" value="([^"]+)"',page(session=session).text)[1]
        def post(session,action,**kw):return session.post(base+'/index.php?page=account',data={'csrf':token(session),'action':action,**kw},timeout=5)
        for name in ['home','about','catalog','guides','news','contacts','account','sitemap']:
            r=page(name);check('страница '+name,r.status_code==200 and '<html lang="ru">' in r.text)
        check('404',requests.get(base+'/not-found',timeout=5).status_code==404)
        for path in ['/src/products.php','/catalog_articles.php','/var/state.json','/tools/sitemap.php','/assets/../index.php','/%2e%2e/src/content.php']:
            r=requests.get(base+path,timeout=5);check('служебный маршрут '+path,r.status_code in (404,403) or (path=='/assets/../index.php' and '<html lang="ru">' in r.text))
        r=page('catalog');check('18 товаров и 18 наборов характеристик',r.text.count('class="product"')==18 and r.text.count('class="spec"')==18)
        r=page('catalog',category='Овощи',sort='asc');prices=[int(x) for x in re.findall(r'<strong>(\d+) ₽</strong>',r.text)];check('сортировка и фильтр овощей',len(prices)==7 and prices==sorted(prices))
        r=page('catalog',max_price='100'); prices=[int(x) for x in re.findall(r'<strong>(\d+) ₽</strong>',r.text)];check('верхняя граница цены',bool(prices) and all(x<=100 for x in prices))
        check('нулевая граница цены',page('catalog',max_price='0').text.count('class="product"')==0)
        check('некорректная граница цены','Укажите целую неотрицательную цену' in page('catalog',max_price='-1').text)
        check('поиск', 'Молоко пастеризованное' in page('search',q='молоко').text)
        check('регистрация','Учётная запись создана' in post(b,'register',login='test_buyer',password='BuyerTestPass2026!').text)
        check('вход покупателя','Вход выполнен' in post(b,'login',login='buyer',password='FieldBuyer2026!').text)
        check('второй сеанс покупателя','Вход выполнен' in post(other,'login',login='buyer',password='FieldBuyer2026!').text)
        check('вход сотрудника','Вход выполнен' in post(st,'login',login='staff',password='FieldStaff2026!').text)
        check('профиль','Профиль обновлён' in post(b,'profile',display_name='Тестовый покупатель').text and 'Тестовый покупатель' in page().text)
        check('неверный текущий пароль','Текущий пароль неверен' in post(b,'password',old_password='invalid',new_password='NewBuyerPass2026!',confirm_password='NewBuyerPass2026!').text)
        check('смена пароля','Пароль изменён' in post(b,'password',old_password='FieldBuyer2026!',new_password='NewBuyerPass2026!',confirm_password='NewBuyerPass2026!').text)
        check('отзыв второго сеанса','Войдите или зарегистрируйтесь' in page(session=other).text)
        check('старый пароль отклонён','Неверный логин' in post(other,'login',login='buyer',password='FieldBuyer2026!').text)
        check('новый пароль принят','Вход выполнен' in post(other,'login',login='buyer',password='NewBuyerPass2026!').text)
        check('покупатель не может менять каталог',post(b,'availability',product='0',available='yes').status_code==403)
        check('сотрудник меняет наличие','Наличие обновлено' in post(st,'availability',product='0',available='yes').text)
        check('фильтр наличия',page('catalog',stock='yes').text.count('class="product"')==1)
        check('отправка обращения','Обращение принято' in post(b,'send',kind='Наличие',message='Тестовое обращение').text)
        mid=re.search(r'name="id" value="([^"]+)"',page(session=st).text)[1]
        check('ответ и статус','Обращение обновлено' in post(st,'reply',id=mid,reply='Тестовый ответ',status='done').text)
        check('ответ виден покупателю','Тестовый ответ' in page().text and 'Завершено' in page().text)
        check('сотрудник создаёт покупателя','Учётная запись создана' in post(st,'create',login='second_buyer',password='SecondBuyer2026!').text)
        outsider=requests.Session();check('вход другого покупателя','Вход выполнен' in post(outsider,'login',login='second_buyer',password='SecondBuyer2026!').text)
        check('изоляция обращений покупателей','Тестовое обращение' not in page(session=outsider).text and 'Тестовый ответ' not in page(session=outsider).text)
        check('покупатель не может создавать пользователей',post(outsider,'create',login='blocked_user',password='BlockedPass2026!').status_code==403)
        check('CSRF',b.post(base+'/index.php?page=account',data={'csrf':'wrong','action':'profile'},timeout=5).status_code==403)
        check('закрытый кабинет не кешируется','no-store' in page().headers.get('Cache-Control',''))
        check('выход','Вы вышли из кабинета' in post(b,'logout').text)
        for i in range(8): post(b,'login',login='unknown',password='wrong')
        check('ограничение попыток','Слишком много попыток' in post(b,'login',login='unknown',password='wrong').text)
        check('непубличное хранилище',Path(d,'state.json').is_file())
    finally:proc.terminate();proc.wait(timeout=5)
    proc,base=start(dict(os.environ,FERMA_DEMO='0',FERMA_DATA_DIR=d,FERMA_STAFF_PASSWORD='AnotherSecret2026!'))
    try:check('демо-хранилище нельзя использовать в публичном режиме',requests.get(base,timeout=5).status_code==503)
    finally:proc.terminate();proc.wait(timeout=5)
with tempfile.TemporaryDirectory() as d:
    proc,base=start(dict(os.environ,FERMA_DEMO='0',FERMA_DATA_DIR=d,FERMA_STAFF_PASSWORD=''))
    try:check('публичный запуск без пароля блокируется',requests.get(base,timeout=5).status_code==503 and not Path(d,'state.json').exists())
    finally:proc.terminate();proc.wait(timeout=5)
    proc,base=start(dict(os.environ,FERMA_DEMO='0',FERMA_DATA_DIR=d,FERMA_STAFF_PASSWORD='PrivateStaff2026!',FERMA_BASE_URL='https://example.com'))
    try:
        r=requests.get(base,timeout=5);check('инициализация публичного режима',r.status_code==200 and Path(d,'state.json').exists());check('canonical при заданном адресе','https://example.com/index.php?page=home' in r.text)
        import json
        users=json.loads(Path(d,'state.json').read_text())['users'];check('нет демонстрационного покупателя в публичном режиме',list(users)==['staff'])
    finally:proc.terminate();proc.wait(timeout=5)

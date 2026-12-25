"""Архив Арцахбанка: у него на сайте открыты курсы за любой прошедший день.

python3 archive.py --data папка [--since 2026-12-01] [--until 2026-12-31] [--pages папка]
Без --since берёт дни от последнего сохранённого. --pages хранит прочитанные страницы, чтобы не просить их второй раз.
Серверам GitHub сайт банка не отвечает, поэтому запускать с обычного компьютера.
"""
import argparse, datetime, gzip, html, os, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

from armenia import ACCOUNT, AGENT, CASH, CODES, sane
import history

NAME = 'Artsakhbank'
URL = 'https://www.artsakhbank.am/exchange-rates?day=%s'
DAY = datetime.timedelta(1)


def page(day, pages):
    path = pages and os.path.join(pages, '%s.gz' % day)
    if path and os.path.exists(path):
        with gzip.open(path) as f:
            return f.read().decode()
    for pause in (3, 15, 60, None):
        try:
            ask = urllib.request.Request(URL % day, headers={'User-Agent': AGENT, 'Accept-Encoding': 'gzip'})
            with urllib.request.urlopen(ask, timeout=30) as r:
                body = r.read()
            body = gzip.decompress(body) if body[:2] == b'\x1f\x8b' else body
            break
        except OSError as e:
            if pause is None or getattr(e, 'code', 0) in (401, 403, 429):  # отказ не обходим
                raise
            time.sleep(pause)
    if path:
        with gzip.open(path, 'wb') as f:
            f.write(body)
    return body.decode()


def read(text):
    """{вид: {код: [покупка, продажа]}} за одну единицу валюты; пустой словарь, если за этот день ничего нет."""
    out = {}
    text = text[text.index('tabs_container'):]
    for kind, name in ((CASH, 'cash_section'), (ACCOUNT, 'non_cash_section')):
        at = text.find('tab_block ' + name)
        if at < 0:  # в этот день у банка нет таблицы: страница целая, курсов нет
            continue
        for row in re.findall(r'(?is)<tr.*?</tr>', text[at:text.index('</table>', at)]):
            cell = [html.unescape(re.sub(r'<[^>]+>', '', x)).strip() for x in re.findall(r'(?is)<td.*?</td>', row)]
            code = cell[0].replace('RUR', 'RUB') if cell else ''
            if code not in CODES:  # заголовок таблицы или валюта, которой у нас нет
                continue
            v = [round(float(x or 0) / float(cell[1]), 6) for x in cell[2:4]]
            if sane(v):
                out.setdefault(kind, {})[code] = v
    return out


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--data', required=True)
    a.add_argument('--since', type=datetime.date.fromisoformat)
    a.add_argument('--until', type=datetime.date.fromisoformat, default=history.today())
    a.add_argument('--pages')
    a = a.parse_args()
    if a.pages:
        os.makedirs(a.pages, exist_ok=True)
    book = history.load(a.data)
    if not a.since:
        a.since = datetime.date.fromisoformat(max((d for d in book if NAME in book[d]), default=str(a.until)))
    until = min(a.until, history.today())  # на будущие дни сайт отвечает сегодняшним курсом
    days = [until - DAY * n for n in range((until - a.since).days + 1)]
    empty = got = 0
    with ThreadPoolExecutor(3) as pool:
        for at in range(0, len(days), 30):
            part = days[at:at + 30]
            for day, text in zip(part, pool.map(lambda d: page(d, a.pages), part)):
                rates = read(text)
                empty = 0 if rates else empty + 1
                if rates:
                    got += 1
                    book.setdefault(str(day), {})[NAME] = rates
            print(part[-1], got, flush=True)
            if empty >= 30:  # месяц пустых дней подряд: архив кончился
                break
    history.save(a.data, book)


if __name__ == '__main__':
    sys.exit(main())

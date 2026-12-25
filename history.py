"""История курсов по дням.

python3 history.py --data папка armenia.json   (добавить сегодняшние курсы)
В папке: history/2026.json, по строке на день, курсы в том же виде, что в armenia.json; и year.json, то же за последний год, сжатое для приложения.
"""
import argparse, datetime, glob, json, os, sys

YEREVAN = datetime.timezone(datetime.timedelta(hours=4))
SHORT = ('RUB', 'USD', 'EUR', 'CAD')  # что показывает приложение на графике
KINDS = ('cash', 'account')


def today():
    return datetime.datetime.now(YEREVAN).date()


def load(folder):
    book = {}
    for path in sorted(glob.glob(os.path.join(folder, 'history', '*.json'))):
        with open(path, encoding='utf-8') as f:
            book.update(json.load(f))
    return book


def write(path, text):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def packed(book, last):
    """Один список дней на всех; у банка ряд покупок и ряд продаж, 0 вместо повтора вчерашнего, null, если курса нет."""
    first = str(last - datetime.timedelta(366))
    days = [d for d in sorted(book) if first <= d <= str(last)]
    banks = {}
    for name in sorted({n for d in days for n in book[d]}):
        for kind in KINDS:
            for code in SHORT:
                rows = []
                for side in (0, 1):
                    row, before = [], None
                    for d in days:
                        v = book[d].get(name, {}).get(kind, {}).get(code)
                        v = v and v[side]
                        row.append(0 if v and v == before else v)
                        before = v
                    rows.append(row)
                if any(rows[0]):
                    banks.setdefault(name, {}).setdefault(kind, {})[code] = rows
    return {'days': days, 'banks': banks}


def save(folder, book):
    line = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':'))
    years = {}
    for day in sorted(book):
        years.setdefault(day[:4], []).append('"%s":%s' % (day, line({n: book[day][n] for n in sorted(book[day])})))
    for year, lines in years.items():
        write(os.path.join(folder, 'history', year + '.json'), '{\n%s\n}\n' % ',\n'.join(lines))
    write(os.path.join(folder, 'year.json'), line(packed(book, today())) + '\n')


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--data', required=True)
    a.add_argument('json')
    a = a.parse_args()
    with open(a.json, encoding='utf-8') as f:
        now = json.load(f)
    day = str(datetime.datetime.fromisoformat(now['time']).astimezone(YEREVAN).date())
    book = load(a.data)
    for name, bank in now['banks'].items():
        if bank['rates']:  # второй сбор за день заменяет первый, а молчание банка ничего не стирает
            book.setdefault(day, {})[name] = bank['rates']
    save(a.data, book)


if __name__ == '__main__':
    sys.exit(main())

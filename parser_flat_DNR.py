import requests
from bs4 import BeautifulSoup
import csv
import time
import random
from concurrent.futures import ThreadPoolExecutor, as_completed

# Настройки
MIN_DELAY = 0.5
MAX_DELAY = 1.5
MAX_WORKERS = 8
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}


def parse_property_details(url, row_num):
    """Парсит дополнительные данные со страницы объявления"""
    try:
        delay = random.uniform(MIN_DELAY, MAX_DELAY)
        print(f"[Строка {row_num}] Обработка URL: {url} | Задержка: {delay:.2f} сек")
        time.sleep(delay)

        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        items = soup.find_all('div', class_='vw-dynprops-item')
        details = {}

        for item in items:
            attr = item.find('span', class_='vw-dynprops-item-attr')
            val = item.find('span', class_='vw-dynprops-item-val')

            if attr and val:
                attr_text = attr.get_text(strip=True).replace(':', '')
                val_text = val.get_text(strip=True).replace('&nbsp;', ' ').strip()
                details[attr_text] = val_text

        return {
            'Количество комнат': details.get('Количество комнат'),
            'Общая площадь': details.get('Общая площадь'),
            'Жилая площадь': details.get('Жилая площадь'),
            'Площадь кухни': details.get('Площадь кухни'),
            'Тип дома': details.get('Тип дома'),
            'Этаж': details.get('Этаж'),
            'Этажность дома': details.get('Этажность дома')
        }

    except Exception as e:
        print(f"[Строка {row_num}] Ошибка при парсинге {url}: {str(e)}")
        return None


def process_row(row, row_num):
    """Обрабатывает одну строку данных"""
    try:
        print(f"[Строка {row_num}] Начало обработки: {row['title']}")

        address_parts = [part.strip() for part in row['address'].split(',')]
        city = address_parts[0] if address_parts else None
        district = address_parts[1] if len(address_parts) > 1 else None

        details = parse_property_details(row['url'], row_num)

        if details is None:
            print(f"[Строка {row_num}] Не удалось получить данные для {row['url']}")
            return None

        result = {
            'title': row['title'],
            'price': row['price'],
            'Город': city,
            'Район': district,
            'market_type': row['market_type'],
            'url': row['url'],
            **details
        }

        print(f"[Строка {row_num}] Успешно обработано: {row['title']}")
        return result

    except Exception as e:
        print(f"[Строка {row_num}] Ошибка обработки строки: {str(e)}")
        return None


def process_csv(input_file, output_file):
    with open(input_file, 'r', encoding='utf-8') as infile:
        reader = csv.DictReader(infile)
        rows = list(reader)

    fieldnames = [
        'title', 'price', 'Город', 'Район', 'market_type', 'url',
        'Количество комнат', 'Общая площадь', 'Жилая площадь',
        'Площадь кухни', 'Тип дома', 'Этаж', 'Этажность дома'
    ]

    with open(output_file, 'w', newline='', encoding='utf-8') as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = []
            for i, row in enumerate(rows, 1):
                futures.append(executor.submit(process_row, row, i))

            for future in as_completed(futures):
                result = future.result()
                if result:
                    writer.writerow(result)


if __name__ == "__main__":
    input_csv = 'zemli.csv'
    output_csv = 'apartments_processed_zemli.csv'

    print(f"Начало обработки с {MAX_WORKERS} потоками...")
    start_time = time.time()

    process_csv(input_csv, output_csv)

    end_time = time.time()
    print(f"Обработка завершена за {end_time - start_time:.2f} сек. Результат в {output_csv}")
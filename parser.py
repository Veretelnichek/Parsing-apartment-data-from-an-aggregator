import requests
from bs4 import BeautifulSoup
import time
import random
import csv

base_url = "https://dnr.red/search/nedvizhimost/prodazha-nedvizhimosti/prodazha-garazhey-stoyanok/"
params = {
    "lt": "list",
    "cur": "2"
}
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

# Настройки задержки
MIN_DELAY = 1
MAX_DELAY = 3


def parse_page(page_num):
    """Парсит одну страницу и возвращает данные объявлений"""
    try:
        current_params = params.copy()
        if page_num > 1:
            current_params["page"] = str(page_num)


        response = requests.get(base_url, params=current_params, headers=headers)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        listings_container = soup.find('div', class_='it-list')
        if not listings_container:
            print("Не найден контейнер с объявлениями!")
            return []

        listings = listings_container.find_all('div', class_='it-list-item')
        page_data = []

        for i, listing in enumerate(listings, 1):
            if not listing.find_parent('div', class_='it-list'):
                continue

            # Парсим данные
            link_tag = listing.find('a', class_='it-img-box')
            url = link_tag['href'] if link_tag and 'href' in link_tag.attrs else None

            price_tag = listing.find('span', class_='it-price')
            price = price_tag.get_text(strip=True) if price_tag else None

            address_tag = listing.find('div', class_='it-item-address')
            address = address_tag.get_text(strip=True) if address_tag else None

            market_tag = listing.find('div', class_='it-list-item-cat')
            market_type = market_tag.get_text(strip=True) if market_tag else None

            title_tag = listing.find('div', class_='it-list-item-title')
            title = title_tag.get_text(strip=True) if title_tag else None

            if all([url, price, address]):
                data = {
                    'title': title,
                    'price': price,
                    'address': address,
                    'market_type': market_type,
                    'url': url
                }
                page_data.append(data)

        print(f"Найдено объявлений: {len(page_data)}")
        return page_data

    except Exception as e:
        print(f"\nошибка при парсинге страницы {page_num}: {e}")
        return []


def main():
    print(f"Задержка между запросами: {MIN_DELAY}-{MAX_DELAY} секунд")

    all_data = []
    max_pages = 15

    for page_num in range(1, max_pages + 1):
        page_data = parse_page(page_num)

        if not page_data:
            break

        all_data.extend(page_data)

        if page_num < max_pages:
            delay = random.uniform(MIN_DELAY, MAX_DELAY)
            time.sleep(delay)

    # Сохранение в CSV
    if all_data:
        with open('garash.csv', 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['title', 'price', 'address', 'market_type', 'url']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(all_data)

        print(f"Всего собрано объявлений: {len(all_data)}")
        print(f"Результаты сохранены в файл: garash.csv")
    else:
        print("\nНе удалось собрать данные")


if __name__ == "__main__":
    main()
# Imports
import pandas as pd
import requests
import sqlite3
from bs4 import BeautifulSoup

def extract():
    # Extraction : CSV
    try:
        sales_raw = pd.read_csv("sales_raw.csv")
    except FileNotFoundError:
        print("Erreur : le fichier sales_raw.csv est introuvable")

    sales_raw['order_date'] = pd.to_datetime(sales_raw['order_date'])

    # Extraction : base SQLite
    conn = sqlite3.connect("bookworld_reference.db")
    countries = pd.read_sql_query("SELECT * FROM countries", conn)
    conn.close()

    # Extraction : scraping
    try:
        website = requests.get("https://books.toscrape.com/")
        website.raise_for_status()
    except requests.exceptions.RequestException:
        print("Erreur : le site books.toscrape.com ne répond pas")

    website.encoding = "utf-8"
    soup = BeautifulSoup(website.text, "html.parser")
    books = soup.find_all("article", class_="product_pod")

    books_data = []
    for x in books:
        title = x.find("h3").find("a")["title"]
        price = x.find("p", class_="price_color").text
        books_data.append({"book_name": title, "price": price})

    books_df = pd.DataFrame(books_data)

    # Extraction : API taux de change
    try:
        conversion_rate = requests.get("https://api.frankfurter.dev/v1/latest?from=GBP&to=EUR")
        conversion_rate.raise_for_status()
    except requests.exceptions.RequestException:
        print("Erreur : le site api.frankfurter.dev ne répond pas")

    data_rate = conversion_rate.json()
    gbp_to_eur = data_rate["rates"]["EUR"]
    return sales_raw, countries, books_df, gbp_to_eur


def transform(sales_raw, countries, books_df, gbp_to_eur):
    # Nettoyage
    books_df['price'] = books_df['price'].str.replace("£", "").astype(float)
    sales = sales_raw.merge(books_df, on='book_name', how='left')
    sales_countries = sales.merge(countries, on='country_code', how='left')
    sales_countries.loc[sales_countries['country_code'] == 'NL', 'country_name'] = 'Netherlands'

    sales_countries['revenue_gbp'] = sales_countries['quantity'] * sales_countries['price'] * (1 -           sales_countries['discount_rate'])
    sales_countries['revenue_eur'] = sales_countries['revenue_gbp'] * gbp_to_eur

    # Agrégation
    sales_by_country = sales_countries.groupby(['country_code', 'country_name']).agg(
        total_quantity=('quantity', 'sum'),
        total_revenue_gbp=('revenue_gbp', 'sum'),
        total_revenue_eur=('revenue_eur', 'sum'),
        total_orders=('order_id', 'count')
    ).reset_index()

    sales_by_country['total_revenue_gbp'] = sales_by_country['total_revenue_gbp'].round(2)
    sales_by_country['total_revenue_eur'] = sales_by_country['total_revenue_eur'].round(2)
    sales_by_country['avg_order_eur'] = (sales_by_country['total_revenue_eur'] /       sales_by_country['total_orders']).round(2)

    # Suppression des colonnes personnelles (RGPD)
    sales_clean = sales_countries.drop(columns=['customer_first_name', 'customer_last_name', 'currency_code',  'vat_rate', 'region', 'is_active'])
    return sales_clean, sales_by_country


def load(sales_clean, sales_by_country):
    # Chargement dans la base finale
    conn_final = sqlite3.connect("bookworld_final.db")
    sales_clean.to_sql("sales_clean", conn_final, if_exists="replace", index=False)
    sales_by_country.to_sql("sales_by_country", conn_final, if_exists="replace", index=False)
    conn_final.close()


def main():
    sales_raw, countries, books_df, gbp_to_eur = extract()
    sales_clean, sales_by_country = transform(sales_raw, countries, books_df, gbp_to_eur)
    load(sales_clean, sales_by_country)
    print("Pipeline terminé")

if __name__ == "__main__":
    main()

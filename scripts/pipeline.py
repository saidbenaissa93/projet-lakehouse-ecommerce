"""Load local Olist CSVs or a deterministic, synthetic shop into DuckDB."""
import argparse
import csv
import datetime as dt
import json
import os
from pathlib import Path
import random
import subprocess
import duckdb

ROOT = Path(__file__).resolve().parents[1]
FILES = {
    name: 'olist_' + name + '_dataset.csv' for name in
    ('orders', 'order_items', 'order_payments', 'customers', 'sellers', 'products')
}
FILES['product_category_name_translation'] = 'product_category_name_translation.csv'


def demo(folder):
    rng = random.Random(42)
    folder.mkdir(parents=True, exist_ok=True)
    def save(table, fields, rows):
        with (folder / FILES[table]).open('w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(fields.split())
            writer.writerows(rows)
    save('sellers', 'seller_id seller_zip_code_prefix seller_city seller_state',
         [('s1','01000','São Paulo','SP'), ('s2','20000','Rio','RJ')])
    save('products', 'product_id product_category_name product_weight_g product_length_cm product_height_cm product_width_cm',
         [('p1','livros',400,20,4,15), ('p2','casa',900,30,15,25), ('p3','roupas',200,20,5,18)])
    save('product_category_name_translation','product_category_name product_category_name_english',
         [('livros','books'),('casa','home'),('roupas','clothing')])
    orders, customers, items, payments = [], [], [], []
    for i in range(720):
        order, customer = f'o{i:04}', f'c{i:04}'
        date = dt.date(2018,1,1) + dt.timedelta(days=i//2)
        city, state = rng.choice([('São Paulo','SP'),('Rio','RJ'),('Belo Horizonte','MG')])
        customers.append((customer, f'u{rng.randrange(520)}','01000',city,state))
        cancelled = i % 17 == 0
        delivery = date + dt.timedelta(days=rng.randint(2,12))
        orders.append((order,customer,'canceled' if cancelled else 'delivered',date,date,
                       None if cancelled else date+dt.timedelta(days=1), None if cancelled else delivery,
                       date+dt.timedelta(days=10)))
        if cancelled:
            continue
        total = 0
        for j in range(1,rng.randint(1,3)+1):
            price = rng.randint(15,130)
            items.append((order,j,rng.choice(['p1','p2','p3']),rng.choice(['s1','s2']),date,price,8))
            total += price + 8
        if i % 5 == 0:
            payments.append((order,2,'voucher',1,10))
            total -= 10
        payments.append((order,1,'credit_card',3,total))
    save('orders','order_id customer_id order_status order_purchase_timestamp order_approved_at order_delivered_carrier_date order_delivered_customer_date order_estimated_delivery_date',orders)
    save('customers','customer_id customer_unique_id customer_zip_code_prefix customer_city customer_state',customers)
    save('order_items','order_id order_item_id product_id seller_id shipping_limit_date price freight_value',items)
    save('order_payments','order_id payment_sequential payment_type payment_installments payment_value',payments)


def load(folder, path):
    missing = [f for f in FILES.values() if not (folder/f).is_file()]
    if missing:
        raise SystemExit('Fichiers absents dans '+str(folder)+' : '+', '.join(missing))
    with duckdb.connect(str(path)) as db:
        db.execute('begin')
        db.execute('create schema if not exists raw')
        for table, filename in FILES.items():
            db.execute(f"create or replace table raw.{table} as select * from read_csv(?, header=true, all_varchar=true)",[str(folder/filename)])
        db.execute('commit')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data',type=Path,help='Répertoire des sept CSV Olist')
    args = parser.parse_args()
    mode = 'olist' if args.data else 'demo'
    out = ROOT/'exports'/mode
    out.mkdir(exist_ok=True,parents=True)
    folder = args.data or out/'synthetic'
    if not args.data:
        demo(folder)
    path = out/'shop.duckdb'
    load(folder,path)
    env = dict(os.environ, OLIST_DB=str(path),DBT_SEND_ANONYMOUS_USAGE_STATS='false')
    subprocess.run(['dbt','run','--profiles-dir',str(ROOT/'profiles'),'--target','local'],
                   cwd=ROOT/'lakehouse_dbt',env=env,check=True)
    with duckdb.connect(str(path),read_only=True) as db:
        for relation in ['kpi_mensuels','features_reachat']:
            cur = db.execute(f"select * from marts.{relation} order by 1,2")
            with (out/(relation+'.csv')).open('w',newline='',encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow([col[0] for col in cur.description])
                writer.writerows(cur.fetchall())
        rows = db.execute("""select strftime(month_start,'%Y-%m'),customer_state,orders_delivered,
            orders_priced,gmv,late_orders,dated_orders from marts.kpi_mensuels order by 1,2""").fetchall()
    template = (ROOT/'scripts/dashboard.html').read_text(encoding='utf-8')
    payload = json.dumps(rows,default=float).replace('<',r'\u003c')
    (out/'dashboard.html').write_text(template.replace('DATA_ROWS',payload).replace('DATA_LABEL',
        'Olist · CSV locaux' if args.data else 'Démonstration · données simulées'),encoding='utf-8')
    print(out/'dashboard.html')


if __name__ == '__main__':
    main()

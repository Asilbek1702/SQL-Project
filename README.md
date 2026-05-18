# Sales Analytics

Учебный end-to-end проект по аналитике продаж: SQLite база, SQL-запросы, pandas-агрегации, визуализации, Streamlit dashboard и автоматический Excel-отчёт.

## Стек

- Database: SQLite, схема совместима для дальнейшей миграции в PostgreSQL
- Analytics: Python, pandas, SQLAlchemy, raw SQL
- Dashboard: Streamlit, Plotly Express
- Charts: matplotlib, seaborn, plotly
- Reports: pandas ExcelWriter, xlsxwriter, openpyxl
- Data generation: Faker

## Структура

```text
sales-analytics/
├── data/
│   ├── db.sqlite3
│   └── seed_data.py
├── sql/
│   ├── schema.sql
│   └── queries/
├── analytics/
│   ├── db.py
│   ├── sales.py
│   ├── customers.py
│   └── products.py
├── reports/
│   ├── charts.py
│   └── generate_excel.py
├── dashboard/
│   └── app.py
├── generate_report.py
├── requirements.txt
└── README.md
```

## Быстрый старт

```bash
cd sales-analytics
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python data/seed_data.py
python generate_report.py
streamlit run dashboard/app.py
```

На Windows можно заменить `python` на `py`, если Python Launcher настроен:

```bash
cd sales-analytics
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
py data/seed_data.py
py generate_report.py
streamlit run dashboard/app.py
```

После генерации:

- база данных: `data/db.sqlite3`
- Excel-отчёт: `reports/output/sales_report.xlsx`
- PNG-графики: команда `python reports/charts.py`

## База данных

Схема находится в `sql/schema.sql` и содержит таблицы:

- `users`: клиенты, возраст, город, дата регистрации
- `products`: товары, категории, цена, остаток
- `orders`: заказы, количество, дата, статус

Seed-скрипт создаёт 240 пользователей, 20 товаров и 1200 заказов за последние 12 месяцев. Статусы заказов: `completed`, `pending`, `cancelled`.

## SQL-аналитика

В `sql/queries` лежит 12 запросов:

1. выручка по месяцам и MoM рост
2. топ продуктов по выручке
3. продажи по категориям
4. LTV клиентов
5. конверсия по статусам
6. средний чек по городам
7. новые vs повторные клиенты
8. дневная активность
9. риск по остаткам
10. выручка по городам
11. цена vs количество
12. cohort retention

## Pandas-аналитика

Модули в `analytics/` загружают данные из SQLite через SQLAlchemy и рассчитывают:

- KPI: revenue, orders, customers, AOV, cancel rate
- monthly revenue и MoM growth
- activity heatmap по дням недели и месяцам
- top products, category sales, stock risk
- customer LTV, city distribution
- new vs repeat customers
- cohort retention pivot table

## Dashboard

`dashboard/app.py` содержит Streamlit-приложение с:

- sidebar-фильтрами по дате, городу, категории и статусу
- KPI-карточками
- интерактивными Plotly-графиками
- вкладками Sales, Customers, Products, Orders
- таблицей топ-заказов

## Excel-отчёт

Команда:

```bash
python generate_report.py
```

создаёт `reports/output/sales_report.xlsx` с несколькими листами, форматированием и встроенными графиками.

## PostgreSQL migration notes

Для миграции на PostgreSQL достаточно заменить connection string в `analytics/db.py`, адаптировать `strftime` в SQL-запросах на `date_trunc`/`to_char`, а типы `INTEGER PRIMARY KEY` при необходимости заменить на `SERIAL` или `GENERATED AS IDENTITY`.

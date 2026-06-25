# Sales & Revenue Dashboard

A sales analytics dashboard built with Streamlit and MySQL. I built this to learn database design and SQL while working with real data.

Uses the Sample Superstore dataset (2014-2017) with about 10k sales records.

## What it does

- Shows sales trends, revenue by region/product/customer
- Has filters so you can slice the data different ways
- You can add new sales and the dashboard updates immediately
- Downloads data as CSV if you need it

## Getting Started

1. Install packages:
```
pip install -r requirements.txt
```

2. Create the database:
```
mysql -u root -p < sql/schema.sql
```

3. Load the data:
```
python etl__data_pipeline.py
```

4. Create `.env` file with your DB credentials:
```
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=localhost
DB_NAME=sales_db
```

5. Run it:
```
streamlit run app.py
```

Opens at http://localhost:8501

## Database Structure

4 tables:
- **products** - product names, categories, prices
- **customers** - customer names, regions, segments (Retail/Wholesale/Online)
- **sales_rep** - rep names and territories
- **sales** - the actual transactions linking everything together

## What's in the Dashboard

**Main Charts:**
- Monthly revenue trend
- Revenue by category, region, segment
- Top products and customers
- Year-over-year and month-over-month growth
- Payment method breakdown

**Filters:**
Region, Segment, Category, Payment Method, Sales Rep, Date Range

**Add New Sale:**
Form in the sidebar to insert sales directly. All charts refresh when you add something.

## The Code

- `app.py` - Streamlit dashboard
- `db_con.py` - Database connection and helpers
- `etl__data_pipeline.py` - Processes raw data and creates CSVs
- `schema.sql` - Database tables
- `kpi_queries.sql` - All the SQL queries
- `Sample - Superstore` Sample raw data 

## SQL Queries

14 queries that track:
1. Total revenue
2. Orders and units sold
3. Monthly trends
4. By category, region, segment, payment method
5. Top products and customers
6. Year-over-year and month-over-month growth
7. Last 30 days metrics

Uses JOINs, window functions (LAG), CTEs, and aggregations.

## Tech Stack

- MySQL - database
- Python - backend
- Streamlit - dashboard
- Plotly - charts
- SQLAlchemy - database connection

## Important

- `.env` is in `.gitignore` - never push your password
- `data/` folder is ignored too
- Database credentials should always be local only

## Troubleshooting

**Can't connect to MySQL**
- Make sure MySQL is running
- Check your `.env` credentials

**No data showing**
- Run `python etl__data_pipeline.py` first
- Check data loaded: `SELECT COUNT(*) FROM sales;`

**Module not found**
- Make sure `db_con.py` is in the same folder as `app.py`

That's pretty much it. It's a working dashboard with real database, real queries, real data.
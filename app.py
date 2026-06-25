"""
app.py — Sales & Revenue Analysis Dashboard
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from datetime import date
from db_con import run_query, run_insert, get_products, get_customers, get_sales_reps

# --- Page Setup ---
st.set_page_config(
    page_title="Sales & Revenue Dashboard",
    page_icon="📊",
    layout="wide",
)

# --- Dashboard Title & Currency Notice ---
st.title("📊 Sales & Revenue Analysis Dashboard")
st.info("ℹ️ **Note:** All financial metrics on this dashboard are displayed in **US Dollars ($)**.")

# --- Filters Section (Moved to main dashboard) ---
with st.expander("🔍 Filter Dashboard Data", expanded=True):
    col1, col2, col3 = st.columns(3)
    col4, col5 = st.columns(2)

    # Load dynamic data for dropdowns
    with st.spinner("Loading filter options..."):
        rep_list = get_sales_reps()
        rep_names = ["All"] + sorted(rep_list["rep_name"].unique().tolist())
        products_df = get_products()
        customers_df = get_customers()

    with col1:
        filter_region = st.selectbox("Region", ["All", "Central", "East", "South", "West"])
    with col2:
        filter_segment = st.selectbox("Segment", ["All", "Online", "Retail", "Wholesale"])
    with col3:
        filter_category = st.selectbox("Category", ["All", "Furniture", "Office Supplies", "Technology"])
    with col4:
        filter_payment = st.selectbox("Payment Method", ["All", "Cash", "Credit Card", "Debit Card", "Net Banking", "UPI"])
    with col5:
        filter_rep = st.selectbox("Sales Rep", rep_names)
        
    col_date1, col_date2 = st.columns([1, 1])
    with col_date1:
        date_start = st.date_input("Start Date", value=date(2014, 1, 1))
    with col_date2:
        date_end = st.date_input("End Date", value=date(2017, 12, 31))

# --- Build SQL WHERE clause ---
where_conditions = [f"s.sale_date BETWEEN '{date_start}' AND '{date_end}'"]
if filter_region != "All": where_conditions.append(f"c.region = '{filter_region}'")
if filter_segment != "All": where_conditions.append(f"c.segment = '{filter_segment}'")
if filter_category != "All": where_conditions.append(f"p.category = '{filter_category}'")
if filter_payment != "All": where_conditions.append(f"s.payment_method = '{filter_payment}'")
if filter_rep != "All": where_conditions.append(f"r.rep_name = '{filter_rep}'")

where_clause = "WHERE " + " AND ".join(where_conditions)

# --- Fetch Top Metrics ---
revenue_formula = "s.quantity * s.unit_price * (1 - s.discount / 100)"

kpi_df = run_query(f"""
    SELECT 
        ROUND(SUM({revenue_formula}), 2) AS total_revenue,
        COUNT(*) AS total_orders,
        SUM(s.quantity) AS total_units,
        ROUND(AVG(s.discount), 1) AS avg_discount,
        ROUND(SUM({revenue_formula}) / NULLIF(COUNT(*), 0), 2) AS avg_order_value,
        ROUND(SUM(s.quantity) / NULLIF(COUNT(*), 0), 2) AS avg_units_per_order
    FROM sales s
    JOIN customers c ON s.customer_id = c.customer_id
    JOIN products p ON s.product_id = p.product_id
    JOIN sales_rep r ON s.rep_id = r.rep_id
    {where_clause}
""")

trailing_df = run_query(f"""
    SELECT 
        ROUND(SUM({revenue_formula}), 2) AS revenue_30d,
        COUNT(*) AS orders_30d
    FROM sales s
    JOIN customers c ON s.customer_id = c.customer_id
    JOIN products p ON s.product_id = p.product_id
    JOIN sales_rep r ON s.rep_id = r.rep_id
    {where_clause} AND s.sale_date >= DATE_SUB('{date_end}', INTERVAL 30 DAY)
""")

if not kpi_df.empty:
    kpi = kpi_df.iloc[0]
    trail = trailing_df.iloc[0]
    
    st.markdown("---")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Revenue", f"${kpi['total_revenue']:,.2f}")
    m2.metric("Total Orders", f"{kpi['total_orders']:,}")
    m3.metric("Total Units Sold", f"{kpi['total_units']:,}")
    m4.metric("Avg. Discount", f"{kpi['avg_discount']}%")
    
    m5, m6, m7, m8 = st.columns(4)
    m5.metric("Avg. Order Value", f"${kpi['avg_order_value']:,.2f}")
    m6.metric("Avg. Units / Order", f"{kpi['avg_units_per_order']}")
    m7.metric("30-Day Revenue", f"${trail['revenue_30d']:,.2f}")
    m8.metric("30-Day Orders", f"{trail['orders_30d']:,}")

# --- Tabs for Charts ---
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Trends", "📦 Products", "🌍 Regions & Segments", "🧾 Transactions"
])

# ---------- TAB 1: TRENDS ----------
with tab1:
    col_chart1, col_chart2 = st.columns(2)
    
    # Monthly Trend
    trend_df = run_query(f"""
        SELECT 
            DATE_FORMAT(s.sale_date, '%Y-%m') AS month,
            ROUND(SUM({revenue_formula}), 2) AS revenue,
            COUNT(*) AS orders
        FROM sales s
        JOIN customers c ON s.customer_id = c.customer_id
        JOIN products p ON s.product_id = p.product_id
        JOIN sales_rep r ON s.rep_id = r.rep_id
        {where_clause}
        GROUP BY month
        ORDER BY month ASC
    """)
    
    if not trend_df.empty:
        fig_trend = px.line(trend_df, x="month", y="revenue", markers=True)
        fig_trend.update_layout(
            title="Monthly Revenue Trend", 
            yaxis_title="Revenue ($)",
            xaxis_tickangle=-45,
            height=320
        )
        col_chart1.plotly_chart(fig_trend, use_container_width=True)
    else:
        col_chart1.info("No data available for selected filters.")

    # Month-over-Month Growth
    mom_df = run_query(f"""
        WITH monthly AS (
            SELECT DATE_FORMAT(s.sale_date, '%Y-%m') AS month, ROUND(SUM({revenue_formula}), 2) AS revenue
            FROM sales s
            JOIN customers c ON s.customer_id = c.customer_id
            JOIN products p ON s.product_id = p.product_id
            JOIN sales_rep r ON s.rep_id = r.rep_id
            {where_clause}
            GROUP BY month
        )
        SELECT month, revenue,
               ROUND((revenue - LAG(revenue) OVER (ORDER BY month)) / NULLIF(LAG(revenue) OVER (ORDER BY month), 0) * 100, 2) AS growth
        FROM monthly ORDER BY month DESC LIMIT 12
    """)
    mom_df = mom_df.sort_values("month")
    
    if not mom_df.empty:
        colors = ["#16A34A" if v >= 0 else "#DC2626" for v in mom_df["growth"].fillna(0)]
        fig_mom = go.Figure(go.Bar(x=mom_df["month"], y=mom_df["growth"], marker_color=colors))
        fig_mom.add_hline(y=0, line_dash="dot", line_color="gray")
        fig_mom.update_layout(title="Month-over-Month Growth (%)", yaxis_ticksuffix="%", xaxis_tickangle=-45, height=320)
        col_chart2.plotly_chart(fig_mom, use_container_width=True)

    # Year-over-Year Growth
    yoy_df = run_query(f"""
        WITH yearly AS (
            SELECT YEAR(s.sale_date) AS year, ROUND(SUM({revenue_formula}), 2) AS revenue
            FROM sales s
            JOIN customers c ON s.customer_id = c.customer_id
            JOIN products p ON s.product_id = p.product_id
            JOIN sales_rep r ON s.rep_id = r.rep_id
            {where_clause}
            GROUP BY year
        )
        SELECT year, revenue, 
               ROUND((revenue - LAG(revenue) OVER (ORDER BY year)) / NULLIF(LAG(revenue) OVER (ORDER BY year), 0) * 100, 2) AS growth
        FROM yearly ORDER BY year ASC
    """)
    
    if not yoy_df.empty and len(yoy_df) > 1:
        fig_yoy = go.Figure()
        fig_yoy.add_bar(x=yoy_df["year"].astype(str), y=yoy_df["revenue"], name="Revenue", marker_color="#2563EB")
        fig_yoy.add_scatter(x=yoy_df["year"].astype(str), y=yoy_df["growth"], name="Growth (%)", mode="lines+markers+text", 
                            text=yoy_df["growth"].apply(lambda x: f"{x:+.1f}%"), textposition="top center", yaxis="y2", marker_color="#D97706")
        fig_yoy.update_layout(title="Year-over-Year Revenue & Growth", yaxis_title="Revenue ($)", yaxis2=dict(overlaying="y", side="right", ticksuffix="%"), height=350, legend=dict(orientation="h", y=-0.15, x=0.5, xanchor="center"))
        col_chart1.plotly_chart(fig_yoy, use_container_width=True)

# ---------- TAB 2: PRODUCTS ----------
with tab2:
    col_prod1, col_prod2 = st.columns([1, 2])
    
    prod_cat_df = run_query(f"""
        SELECT p.category, ROUND(SUM({revenue_formula}), 2) AS revenue
        FROM sales s
        JOIN products p ON s.product_id = p.product_id
        JOIN customers c ON s.customer_id = c.customer_id
        JOIN sales_rep r ON s.rep_id = r.rep_id
        {where_clause}
        GROUP BY p.category
    """)
    
    if not prod_cat_df.empty:
        fig_cat = px.pie(prod_cat_df, names="category", values="revenue", hole=0.4)
        fig_cat.update_layout(title="Revenue by Category", height=320)
        col_prod1.plotly_chart(fig_cat, use_container_width=True)

    top_prod_df = run_query(f"""
        SELECT p.product_name, p.category, ROUND(SUM({revenue_formula}), 2) AS revenue
        FROM sales s
        JOIN products p ON s.product_id = p.product_id
        JOIN customers c ON s.customer_id = c.customer_id
        JOIN sales_rep r ON s.rep_id = r.rep_id
        {where_clause}
        GROUP BY s.product_id, p.product_name, p.category
        ORDER BY revenue DESC LIMIT 10
    """)
    
    if not top_prod_df.empty:
        fig_prod = px.bar(top_prod_df.sort_values("revenue"), x="revenue", y="product_name", orientation="h", color="category")
        fig_prod.update_layout(title="Top 10 Products", xaxis_title="Revenue ($)", height=450)
        col_prod2.plotly_chart(fig_prod, use_container_width=True)

# ---------- TAB 3: REGIONS & SEGMENTS ----------
with tab3:
    col_reg1, col_reg2 = st.columns(2)
    
    region_df = run_query(f"""
        SELECT c.region, ROUND(SUM({revenue_formula}), 2) AS revenue
        FROM sales s
        JOIN customers c ON s.customer_id = c.customer_id
        JOIN products p ON s.product_id = p.product_id
        JOIN sales_rep r ON s.rep_id = r.rep_id
        {where_clause}
        GROUP BY c.region
    """)
    
    if not region_df.empty:
        fig_reg = px.bar(region_df, x="region", y="revenue", color="region", color_discrete_sequence=px.colors.qualitative.Pastel)
        fig_reg.update_layout(title="Revenue by Region", xaxis_title="Region", yaxis_title="Revenue ($)", height=320)
        col_reg1.plotly_chart(fig_reg, use_container_width=True)
        
    seg_df = run_query(f"""
        SELECT c.segment, ROUND(SUM({revenue_formula}), 2) AS revenue
        FROM sales s
        JOIN customers c ON s.customer_id = c.customer_id
        JOIN products p ON s.product_id = p.product_id
        JOIN sales_rep r ON s.rep_id = r.rep_id
        {where_clause}
        GROUP BY c.segment
    """)
    
    if not seg_df.empty:
        fig_seg = px.pie(seg_df, names="segment", values="revenue")
        fig_seg.update_layout(title="Revenue by Customer Segment", height=320)
        col_reg2.plotly_chart(fig_seg, use_container_width=True)

# ---------- TAB 4: TRANSACTIONS ----------
with tab4:
    ledger_df = run_query(f"""
        SELECT 
            s.sale_date, p.product_name, c.customer_name, c.region,
            s.quantity, s.unit_price, s.discount,
            ROUND(s.quantity * s.unit_price * (1 - s.discount/100), 2) AS net_revenue,
            s.payment_method
        FROM sales s
        JOIN products p ON s.product_id = p.product_id
        JOIN customers c ON s.customer_id = c.customer_id
        JOIN sales_rep r ON s.rep_id = r.rep_id
        {where_clause}
        ORDER BY s.sale_id DESC
        LIMIT 100
    """)
    
    if not ledger_df.empty:
        display_df = ledger_df.copy()
        display_df["unit_price"] = display_df["unit_price"].apply(lambda x: f"${x:,.2f}")
        display_df["net_revenue"] = display_df["net_revenue"].apply(lambda x: f"${x:,.2f}")
        display_df["discount"] = display_df["discount"].apply(lambda x: f"{x}%")
        
        st.dataframe(display_df, use_container_width=True, height=500)
        
        csv = ledger_df.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download Filtered Data (CSV)", data=csv, file_name=f"sales_data_{date_start}_{date_end}.csv", mime="text/csv")
    else:
        st.write("No transactions match your current filter selections.")

# ---------- TRANSACTION ENTRY (Sidebar) ----------
with st.sidebar:
    st.header("➕ Add New Transaction")
    with st.form("new_transaction"):
        p_data = get_products()
        p_names = [f"{row['product_name']} (${row['unit_price']})" for _, row in p_data.iterrows()]
        p_idx = st.selectbox("Product", range(len(p_names)), format_func=lambda i: p_names[i])
        prod = p_data.iloc[p_idx]
        
        cust_data = get_customers()
        cust_names = [f"{row['customer_name']} - {row['region']}" for _, row in cust_data.iterrows()]
        c_idx = st.selectbox("Customer", range(len(cust_names)), format_func=lambda i: cust_names[i])
        cust = cust_data.iloc[c_idx]
        
        rep_data = get_sales_reps()
        rep_names = [f"{row['rep_name']} ({row['territory']})" for _, row in rep_data.iterrows()]
        r_idx = st.selectbox("Sales Rep", range(len(rep_names)), format_func=lambda i: rep_names[i])
        rep = rep_data.iloc[r_idx]
        
        date_sale = st.date_input("Sale Date", date.today())
        qty = st.number_input("Quantity", min_value=1, value=1)
        price = st.number_input("Unit Price ($)", min_value=0.01, value=float(prod['unit_price']), step=0.01)
        disc = st.selectbox("Discount (%)", [0, 5, 10, 15, 20, 30, 40, 50])
        payment = st.selectbox("Payment Method", ["Cash", "Credit Card", "Debit Card", "Net Banking", "UPI"])
        
        if st.form_submit_button("Commit Sale"):
            try:
                new_id = run_insert("""
                    INSERT INTO sales (sale_date, product_id, customer_id, rep_id, quantity, unit_price, discount, payment_method)
                    VALUES (:d, :pid, :cid, :rid, :q, :p, :disc, :pay)
                """, {
                    "d": str(date_sale), "pid": int(prod['product_id']),
                    "cid": int(cust['customer_id']), "rid": int(rep['rep_id']),
                    "q": int(qty), "p": float(price), "disc": float(disc), "pay": payment
                })
                st.success(f"Transaction logged! ID: #{new_id}")
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")
from django.shortcuts import render
import pandas as pd
import matplotlib.pyplot as plt
import io
import base64
from pathlib import Path


def dashboard(request):

    # 1. Dataset ka path
    base_dir = Path(__file__).resolve().parent.parent
    file_path = base_dir / "analytics" / "templates" / "analytics" / "data"/ "Online Retail.xlsx"

    # Agar filename underscore wala hai toh woh bhi check karna
    if not file_path.exists():
        file_path = base_dir /  "analytics" / "templates" / "analytics" /"data"/ "Online_Retail.xlsx"

    # 2. Dataset read karna
    df = pd.read_excel(file_path)

    # 3. Column names ko standard banana
    column_map = {
        "invoiceno": "InvoiceNo",
        "stockcode": "StockCode",
        "description": "Description",
        "quantity": "Quantity",
        "invoicedate": "InvoiceDate",
        "unitprice": "UnitPrice",
        "customerid": "CustomerID",
    }

    df.columns = [
        column_map.get(str(col).replace(" ", "").replace("_", "").lower(), col)
        for col in df.columns
    ]

    # 4. Data cleaning
    df = df.dropna(subset=["Description"])
    df = df[df["Quantity"] > 0]
    df = df[df["UnitPrice"] > 0]

    # 5. Sales calculate karna
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["Sales"] = df["Quantity"] * df["UnitPrice"]

    #KPI cards
    revenue=round(df["Sales"].sum(),2)
    orders=df["InvoiceNo"].nunique()
    products=df["Description"].nunique()
    customers=df["CustomerID"].nunique()
    # 6. Month-wise sales
    df["Month"] = df["InvoiceDate"].dt.to_period("M")
    monthly_sales = df.groupby("Month")["Sales"].sum()
    top_products = df.groupby("Description")["Quantity"].sum().sort_values(ascending=False).head(10)
    #Monthly wise graph
    plt.figure(figsize=(10, 5))
    top_products.sort_values().plot(kind="barh", color="skyblue")
    plt.title("Top 10 Best Selling Products")
    plt.xlabel("Quantity Sold")
    plt.ylabel("Product")
    plt.tight_layout()

    #Top 10 products
    top_products =(
        df.groupby("Description")["Quantity"]
    .sum().sort_values(ascending=False).head(10)
    .sort_values(ascending=True)
    )

    #top 10 products graph
    plt.figure(figsize=(10, 6))
    top_products.plot(kind="barh", color="skyblue")
    plt.title("Top 10 Best Selling Products")   
    plt.xlabel("Quantity Sold")
    plt.ylabel("Product")
    plt.tight_layout()

    buffer = io.BytesIO()
    plt.savefig(buffer, format="png",bbox_inches='tight')
    buffer.seek(0)

    top_graph = base64.b64encode(buffer.getvalue()).decode("utf-8")
    plt.close()
    buffer.close()

    country_sales = (df.groupby("Country")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)
    # 7. Graph banana
    plt.figure(figsize=(10, 5))
    monthly_sales.index = monthly_sales.index.astype(str)

    plt.plot(monthly_sales.index, monthly_sales.values, marker="o")
    plt.title("Monthly Sales Trend")
    plt.xlabel("Month")
    plt.ylabel("Revenue")
    plt.xticks(rotation=45)
    plt.grid(True)
    plt.tight_layout()
    plt.figure(figsize=(10, 5))


    country_sales.sort_values().plot(kind="barh", color="lightgreen")
    plt.title("Top 10 Countries by Revenue")
    plt.xlabel("Revenue")
    plt.ylabel("Country")
    plt.tight_layout()

    best_product = top_products.index[0]

    best_country = country_sales.index[0]
    best_month = monthly_sales.idxmax()

    insights = {
        "best_product": best_product,
        "best_country": best_country,
        "best_month": best_month,
    }

    # 8. Graph ko image mein convert karna
    buffer1 = io.BytesIO()
    plt.savefig(buffer1, format="png")
    buffer1.seek(0)

    image_png = buffer1.getvalue()
    graph = base64.b64encode(image_png).decode("utf-8")

    buffer1.close()
    plt.close()

    buffer2 = io.BytesIO()
    plt.savefig(buffer2, format="png")
    buffer2.seek(0)

    top_graph=base64.b64encode(buffer2.getvalue()).decode("utf-8")
    buffer2.close()
    plt.close()

    buffer3 = io.BytesIO()
    plt.savefig(buffer3, format="png")
    buffer3.seek(0)

    country_graph=base64.b64encode(buffer3.getvalue()).decode("utf-8")
    buffer3.close()
    plt.close()

    
    # 9. Dashboard metrics
    total_revenue = df["Sales"].sum()
    total_orders = df["InvoiceNo"].nunique()
    total_products = df["StockCode"].nunique()
    total_customers = df["CustomerID"].nunique()

    # 10. HTML ko data bhejna
    context = {
        "revenue": round(total_revenue, 2),
        "orders": total_orders,
        "products": total_products,
        "customers": total_customers,
        "sales_graph": graph,
        "top_graph": top_graph,
        "country_graph": country_graph,
        "insights": insights,
    }

    return render(request, "analytics/dashboard.html", context)

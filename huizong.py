from flask import Flask, render_template
import pandas as pd

app = Flask(__name__)
EXCEL_PATH = r"C:\Users\Administrator\Desktop\keshihua\huizongbiao.xlsx"

def get_chart_data():
    df = pd.read_excel(EXCEL_PATH)
    # 区域销售额
    region_group = df.groupby("Region")["TotalSale"].sum().round(2)
    region_names = list(region_group.index)
    region_sales = list(region_group.values)
    # 年度销售额
    df["Year"] = pd.to_datetime(df["OrderDate"]).dt.year
    year_group = df.groupby("Year")["TotalSale"].sum().round(2)
    year_list = list(year_group.index)
    year_sales = list(year_group.values)
    # 订单明细
    table_rows = df.to_dict("records")
    return region_names, region_sales, year_list, year_sales, table_rows

@app.route("/")
def index():
    x_data, sale_data, year_x, year_y, table = get_chart_data()
    # 一次性把所有数据传给页面，前端直接取用，不再循环解析表格
    return render_template("index.html", 
                           region_x=x_data, 
                           region_y=sale_data,
                           year_x=year_x,
                           year_y=year_y,
                           table=table)

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
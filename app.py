import streamlit as st
import pandas as pd
from streamlit_echarts import st_echarts

# --- 1. 页面基础配置与暗黑主题 CSS ---
st.set_page_config(page_title="销售数据可视化大屏", page_icon="📊", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
    .stApp { background-color: #0B1120; color: #E0E6ED; }
    /* 顶部标题渐变发光效果 */
    .main-title { 
        text-align: center; 
        background: linear-gradient(90deg, #00C9FF, #92FE9D); 
        -webkit-background-clip: text; 
        -webkit-text-fill-color: transparent; 
        font-size: 36px; 
        font-weight: bold;
        margin-bottom: 20px;
    }
    /* 指标卡片玻璃拟物化样式 */
    .metric-card {
        background: rgba(30, 41, 59, 0.7); 
        backdrop-filter: blur(10px);
        padding: 20px; border-radius: 12px; 
        text-align: center; 
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
    .metric-value { font-size: 32px; font-weight: bold; color: #00FFCC; text-shadow: 0 0 10px rgba(0, 255, 204, 0.5); }
    .metric-label { font-size: 14px; color: #94A3B8; margin-top: 5px; }
    
    /* 调整 Streamlit 默认表格在暗黑模式下的样式 */
    .stDataFrame { border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 8px; }
</style>
""", unsafe_allow_html=True)

# --- 2. 智能加载与处理数据 ---
@st.cache_data
def load_data():
    # 读取 Excel 文件 (无需处理编码问题)
    df = pd.read_excel("huizongbiao.xlsx")
    
    # 将日期字符串转换为真正的日期格式，并提取"年-月"用于趋势图
    df['OrderDate'] = pd.to_datetime(df['OrderDate'])
    df['YearMonth'] = df['OrderDate'].dt.to_period('M').astype(str)
    return df

df = load_data()

# --- 3. 页面渲染 ---
st.markdown("<div class='main-title'>📊 集团全渠道销售态势感知大屏</div>", unsafe_allow_html=True)

# (1) 顶部：核心 KPI 指标卡片
col1, col2, col3 = st.columns(3)
total_sales = df['TotalSale'].sum()
total_qty = df['Quantity'].sum()
avg_order_value = total_sales / len(df) if len(df) > 0 else 0

with col1:
    st.markdown(f"<div class='metric-card'><div class='metric-label'>💰 总销售额 (元)</div><div class='metric-value'>¥{total_sales:,.2f}</div></div>", unsafe_allow_html=True)
with col2:
    st.markdown(f"<div class='metric-card'><div class='metric-label'>📦 总销售数量 (件)</div><div class='metric-value'>{total_qty:,}</div></div>", unsafe_allow_html=True)
with col3:
    st.markdown(f"<div class='metric-card'><div class='metric-label'>🛒 平均客单价 (元)</div><div class='metric-value'>¥{avg_order_value:,.2f}</div></div>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# (2) 中部：图表区 (左侧趋势，右侧分布)
left_col, right_col = st.columns([3, 2])

with left_col:
    st.markdown("#### 📈 月度销售趋势")
    # 按年月聚合销售额
    trend_df = df.groupby('YearMonth')['TotalSale'].sum().reset_index()
    
    line_option = {
        "tooltip": {"trigger": "axis", "backgroundColor": "rgba(15, 23, 42, 0.9)", "borderColor": "#334155", "textStyle": {"color": "#E2E8F0"}},
        "grid": {"left": "3%", "right": "4%", "bottom": "3%", "containLabel": True},
        "xAxis": {"type": "category", "data": trend_df['YearMonth'].tolist(), "axisLine": {"lineStyle": {"color": "#475569"}}, "axisLabel": {"color": "#94A3B8"}},
        "yAxis": {"type": "value", "splitLine": {"lineStyle": {"color": "#1E293B"}}, "axisLabel": {"color": "#94A3B8"}},
        "series": [{
            "data": trend_df['TotalSale'].tolist(), "type": "line", "smooth": True, "symbol": "circle", "symbolSize": 8,
            "areaStyle": {"color": {"type": "linear", "x": 0, "y": 0, "x2": 0, "y2": 1, "colorStops": [{"offset": 0, "color": "rgba(0, 201, 255, 0.4)"}, {"offset": 1, "color": "rgba(0, 201, 255, 0)"}]}},
            "lineStyle": {"color": "#00C9FF", "width": 3}, "itemStyle": {"color": "#00C9FF", "borderWidth": 2, "borderColor": "#FFF"}
        }]
    }
    st_echarts(options=line_option, height="350px")

with right_col:
    st.markdown("#### 🌍 地区销售分布")
    # 按地区聚合销售额
    region_df = df.groupby('Region')['TotalSale'].sum().reset_index()
    pie_data = [{"value": round(row['TotalSale'], 2), "name": row['Region']} for _, row in region_df.iterrows()]
    
    pie_option = {
        "tooltip": {"trigger": "item", "backgroundColor": "rgba(15, 23, 42, 0.9)", "borderColor": "#334155", "textStyle": {"color": "#E2E8F0"}},
        "legend": {"bottom": "0%", "textStyle": {"color": "#94A3B8"}},
        "series": [{
            "type": "pie", "radius": ["40%", "70%"], "center": ["50%", "45%"], "avoidLabelOverlap": False,
            "itemStyle": {"borderRadius": 10, "borderColor": "#0B1120", "borderWidth": 2},
            "label": {"show": False},
            "emphasis": {"label": {"show": True, "fontSize": "16", "fontWeight": "bold", "color": "#FFF"}},
            "data": pie_data,
            "color": ["#00C9FF", "#92FE9D", "#F472B6", "#FBBF24"] # 自定义科技感配色
        }]
    }
    st_echarts(options=pie_option, height="350px")

# (3) 底部：热销产品排行与明细
bottom_left, bottom_right = st.columns([2, 3])

with bottom_left:
    st.markdown("#### 🏆 热销产品 Top 5 (按销量)")
    # 按产品聚合销量并取前5
    product_df = df.groupby('ProductID')['Quantity'].sum().sort_values(ascending=True).tail(5).reset_index()
    
    bar_option = {
        "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
        "grid": {"left": "3%", "right": "10%", "bottom": "3%", "top": "5%", "containLabel": True},
        "xAxis": {"type": "value", "splitLine": {"lineStyle": {"color": "#1E293B"}}, "axisLabel": {"color": "#94A3B8"}},
        "yAxis": {"type": "category", "data": product_df['ProductID'].tolist(), "axisLine": {"lineStyle": {"color": "#475569"}}, "axisLabel": {"color": "#E2E8F0"}},
        "series": [{
            "type": "bar", "data": product_df['Quantity'].tolist(), "barWidth": "60%",
            "itemStyle": {"color": {"type": "linear", "x": 0, "y": 0, "x2": 1, "y2": 0, "colorStops": [{"offset": 0, "color": "#00C9FF"}, {"offset": 1, "color": "#92FE9D"}]}, "borderRadius": [0, 4, 4, 0]}
        }]
    }
    st_echarts(options=bar_option, height="300px")

with bottom_right:
    st.markdown("#### 📋 实时订单明细")
    # 格式化表格展示
    display_df = df[['OrderID', 'OrderDate', 'ProductID', 'Quantity', 'TotalSale', 'Region']].copy()
    display_df['OrderDate'] = display_df['OrderDate'].dt.strftime('%Y-%m-%d')
    display_df.rename(columns={
        'OrderID': '订单号', 'OrderDate': '日期', 'ProductID': '产品ID', 
        'Quantity': '数量', 'TotalSale': '总金额', 'Region': '地区'
    }, inplace=True)
    
    # 使用 Streamlit 原生表格
    st.dataframe(display_df, use_container_width=True, hide_index=True, height=300)

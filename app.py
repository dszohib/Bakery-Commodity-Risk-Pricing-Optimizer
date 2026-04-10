import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Bakery Optimizer", layout="wide")
st.title("🥐 Bakery Commodity Risk & Pricing Optimizer")

@st.cache_data
def load_data():
    products = pd.read_csv('bakery_products.csv')
    sales = pd.read_csv('bakery_sales.csv', parse_dates=['week'])
    commodity = pd.read_csv('commodity_prices.csv', parse_dates=['week'])
    return products, sales, commodity

products, sales, commodity = load_data()

st.sidebar.header("Ingredient Prices")
butter_price = st.sidebar.number_input("Butter price ($/lb)", 2.0, 8.0, commodity['butter_price'].iloc[-1], step=0.1)
egg_price = st.sidebar.number_input("Egg price ($/dozen)", 1.5, 6.0, commodity['egg_price'].iloc[-1], step=0.1)

# Recalculate unit costs with new prices
def recalc_cost(row, butter, egg):
    butter_cost = row['butter_lb'] * butter
    egg_cost = row['eggs_dozen'] * egg
    return butter_cost + egg_cost + row['other_cost']

products['unit_cost'] = products.apply(lambda r: recalc_cost(r, butter_price, egg_price), axis=1)
products['retail_margin'] = (products['retail_price'] - products['unit_cost']) / products['retail_price']
products['wholesale_margin'] = (products['wholesale_price'] - products['unit_cost']) / products['wholesale_price']

st.subheader("Product Margins Under Current Prices")
fig = px.bar(products, x='product', y=['retail_margin', 'wholesale_margin'], barmode='group', title='Margin by Channel')
st.plotly_chart(fig)

st.subheader("Wholesale Loss‑Making Products")
loss_products = products[products['wholesale_margin'] < 0]['product'].tolist()
if loss_products:
    st.error(f"Loss-making wholesale items: {', '.join(loss_products)}")
else:
    st.success("No wholesale items are currently loss‑making.")

st.subheader("Recommended Actions")
if loss_products:
    st.warning("Consider: (1) Negotiate contract reopens with cafes; (2) Raise retail prices by 5‑10%; (3) Promote low‑butter/egg items like baguettes.")
else:
    st.info("Current margins are positive. Monitor commodity prices weekly.")

# Historical trend
st.subheader("Butter Price History")
fig2 = px.line(commodity, x='week', y='butter_price', title='Weekly Butter Price')
st.plotly_chart(fig2)
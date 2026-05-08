import streamlit as st
import pandas as pd

def calculate_intraday_charges(buy_price, sell_price, qty):
    """Mimics Zerodha Intraday Equity calculations for an accurate net profit."""
    turnover = (buy_price * qty) + (sell_price * qty)

    # Brokerage: 0.03% or Rs. 20 (whichever is lower) per order
    brokerage_buy = min(20.0, buy_price * qty * 0.0003)
    brokerage_sell = min(20.0, sell_price * qty * 0.0003)
    brokerage = brokerage_buy + brokerage_sell

    # STT/CTT: 0.025% on the sell side for intraday
    stt = round(sell_price * qty * 0.00025)

    # Transaction charges (NSE): 0.00322% on total turnover
    exc_trans_charge = turnover * 0.0000322

    # SEBI charges: Rs 10 per crore
    sebi_charges = turnover * 0.000001

    # Stamp duty: 0.003% on buy side only
    stamp_charges = round(buy_price * qty * 0.00003)

    # GST: 18% on (Brokerage + SEBI + Transaction charges)
    gst = (brokerage + exc_trans_charge + sebi_charges) * 0.18

    total_charges = brokerage + stt + exc_trans_charge + sebi_charges + stamp_charges + gst
    gross_profit = (sell_price - buy_price) * qty
    net_profit = gross_profit - total_charges

    return net_profit, total_charges

def find_required_sell_price(buy_price, qty, target_net_profit):
    """Uses binary search to reverse-calculate the exact sell price."""
    low = buy_price
    high = buy_price + (target_net_profit * 2) / qty + 100
    best_sell = high
    charges_at_best = 0

    for _ in range(60):
        mid = (low + high) / 2
        current_profit, charges = calculate_intraday_charges(buy_price, mid, qty)

        if current_profit < target_net_profit:
            low = mid
        else:
            best_sell = mid
            charges_at_best = charges
            high = mid

    return round(best_sell, 2), round(charges_at_best, 2)

# --- Web UI Setup ---
st.set_page_config(page_title="Intraday Profit Target Calculator", layout="centered")

st.title("📈 Intraday Profit Target Calculator")

st.markdown("### Trade Details")

# Input layout
col1, col2 = st.columns(2)

with col1:
    qty_options = [100,200,300,400,500, 800, 900, 1000, 2000, 3000, 4000, 5000]
    qty = st.selectbox("Quantity:", options=qty_options, index=3) # Defaults to 1000

with col2:
    buy_price = st.number_input("Buy Price (₹):", min_value=0.01, value=100.00, step=1.0)

# Calculate Button
if st.button("Calculate Target Selling Prices", type="primary"):
    
    results = []
    
    # Progress bar for visual feedback (since 500 iterations happens fast, this is optional but nice)
    with st.spinner("Calculating targets..."):
        for target in range(100, 50100, 100):
            sell_price, total_charges = find_required_sell_price(buy_price, qty, target)
            points_req = round(sell_price - buy_price, 2)

            results.append({
                "Target Net Profit (₹)": f"₹ {target:,}",
                "Required Sell Price (₹)": f"₹ {sell_price:,.2f}",
                "Points Required": f"+ {points_req:,.2f}",
                "Est. Taxes/Charges (₹)": f"₹ {total_charges:,.2f}"
            })

    # Display as a dataframe (table)
    if results:
        df = pd.DataFrame(results)
        st.dataframe(df, use_container_width=True, hide_index=True)

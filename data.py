import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt
import os

script_dir = os.path.dirname(os.path.abspath(__file__))

df = yf.download("BTC-USD", start="2020-01-01", end="2026-01-01", progress=False)
if isinstance(df.columns, pd.MultiIndex):
    df.columns = df.columns.get_level_values(0)

df_close = df[['Close']].dropna()

data_dict = {
    "Beginning_of_Month": df_close[df_close.index.day == 1],
    "Quarterly": df_close[(df_close.index.day == 1) & (df_close.index.month.isin([1, 4, 7, 10]))],
    "Bi_annually": df_close[(df_close.index.day == 1) & (df_close.index.month.isin([1, 7]))],
    "Annually": df_close[(df_close.index.day == 1) & (df_close.index.month == 1)]
}

for name, filtered_df in data_dict.items():
    save_path = os.path.join(script_dir, f"BTC_Data_{name}.csv")
    filtered_df.to_csv(save_path)

def calculate_xirr(cashflows, guess=0.1):
    def npv(rate):
        d0 = cashflows[0][0]
        total = 0.0
        for d, amt in cashflows:
            days = (d - d0).days
            total += amt / ((1.0 + rate) ** (days / 365.0))
        return total

    rate = guess
    for _ in range(100):
        current_npv = npv(rate)
        if abs(current_npv) < 1e-4:
            return rate
        eps = 1e-6
        derivative = (npv(rate + eps) - current_npv) / eps
        rate = rate - current_npv / derivative
    return None

investment_per_period = 100
final_price = float(df_close['Close'].iloc[-1])
final_date = df_close.index[-1]
roi_results = []
irr_results = []

for name, filtered_df in data_dict.items():
    num_periods = len(filtered_df)
    if num_periods > 0:
        total_invested = num_periods * investment_per_period
        btc_accumulated = float((investment_per_period / filtered_df['Close']).sum())
        final_portfolio_value = btc_accumulated * final_price
        
        roi_percentage = ((final_portfolio_value - total_invested) / total_invested) * 100
        roi_results.append({
            "Time_Period": name,
            "ROI_Percentage": round(float(roi_percentage), 2)
        })

        cashflows = [(date, -investment_per_period) for date in filtered_df.index]
        cashflows.append((final_date, final_portfolio_value))
        
        irr_value = calculate_xirr(cashflows)
        irr_percentage = (irr_value * 100) if irr_value is not None else 0.0
        irr_results.append({
            "Time_Period": name,
            "IRR_Percentage": round(float(irr_percentage), 2)
        })

roi_summary_path = os.path.join(script_dir, "DCA_ROI_Summary.csv")
df_roi = pd.DataFrame(roi_results)
df_roi.to_csv(roi_summary_path, index=False)

irr_summary_path = os.path.join(script_dir, "DCA_IRR_Summary.csv")
df_irr = pd.DataFrame(irr_results)
df_irr.to_csv(irr_summary_path, index=False)

for name, filtered_df in data_dict.items():
    plt.figure(figsize=(12, 6))
    plt.plot(df_close.index, df_close['Close'], color='lightgray', label='BTC Price')
    plt.scatter(filtered_df.index, filtered_df['Close'], color='red', s=20, label='Buy Point')
    plt.title(f"{name.replace('_', ' ')} Strategy: Purchase Points", fontsize=14, fontweight='bold')
    plt.xlabel('Date')
    plt.ylabel('Price (USD)')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()

fig2, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

time_periods = df_roi['Time_Period'].str.replace('_', ' ')
roi_vals = df_roi['ROI_Percentage']
irr_vals = df_irr['IRR_Percentage']

ax1.bar(time_periods, roi_vals, color='royalblue')
ax1.set_title('ROI Percentage by DCA Strategy', fontweight='bold')
ax1.set_ylabel('ROI (%)')
ax1.tick_params(axis='x', rotation=45)

ax2.bar(time_periods, irr_vals, color='seagreen')
ax2.set_title('IRR Percentage by DCA Strategy', fontweight='bold')
ax2.set_ylabel('IRR (%)')
ax2.tick_params(axis='x', rotation=45)

plt.tight_layout()
plt.show()

print("Done!")






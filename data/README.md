# Data README

The data in this folder is synthetic and generated from `scripts/score_operating_data.py` with a fixed random seed. It is intended for portfolio demonstration only and does not represent real company, customer, dealer, marketplace, product, or competitor performance.

## Files

- `products.csv` contains product-channel master records with category, vehicle family, lifecycle, channel, price, cost, MAP floor, competitor price, base demand, elasticity seed, repair mix, and owner.
- `weekly_channel_metrics.csv` contains weekly sessions, conversion, units, revenue, gross margin, average selling price, discount rate, competitor price index, stock factor, return rate, and channel conflict score.
- `competitive_intel.csv` contains summarized competitor pressure and promotional watch signals.
- `pricefx_execution_queue.csv` contains proposed system-rule actions, prices, MAP floors, margin after change, readiness, QA flags, status, and next step.
- `data_quality_checks.csv` contains source readiness checks for cost, MAP, competitor price, and channel rule completeness.

## Generation Assumptions

The model uses synthetic product categories that are common in off-road and powersports accessories. Channel behavior differs by Retail DTC, Dealer, and Marketplace:

- Retail DTC has higher traffic, stronger margin control, and moderate conversion.
- Dealer has lower traffic, higher conversion, and lower channel margin because of wholesale economics.
- Marketplace has meaningful demand but higher discounting, greater competitive pressure, and greater channel conflict risk.

Category-level elasticity is more negative for discretionary or comparison-shopped categories and less negative for repair-oriented categories. MAP and margin guardrails prevent automated recommendations from becoming a simple price-cut queue.

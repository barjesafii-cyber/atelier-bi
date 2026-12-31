# ATELIER. | Commerce analytics
**Abdelmalek Barje · Business intelligence portfolio**

Atelier is a fictional home-decor business. All records are generated. No company, client or advertising account was accessed. This is a demonstration of decision support, not a report on real brands.

## Open the project
* **Dashboard.html** opens in a desktop browser offline. Select a year, market and channel. Hover over bars for context, click an order-based mark or table row for product detail, and use Export CSV for the active breakdown. The products page exports the full ranking. Change adjusts spend on Profitability and revenue on Forecast.
* **SmallStore/Dashboard-1440.html** runs independently with 1,440 sampled orders, averaging 60 per month. First order, segment and recency are recalculated within the sample. Customers are reindexed. Shared dimensions remain in data. Forecast this sample at store level only. The sample is for scale comparison, not representative retention analysis.
* **Atelier-Case-Study.pdf** contains a decision brief, eight dashboards and methods. It uses the web implementation. The profitability page illustrates +10% spend at fixed demand. The outlook page uses a +5% scenario. Both sliders start at zero online.
* **PowerBI/Atelier.pbip** is the editable Power BI Desktop project. Extract the entire ZIP to a short path before opening it. Keep both sibling folders together. Use Refresh to materialize the embedded Power Query data. If needed open Atelier.Report/definition.pbir in Desktop. Use a single value for Scenario Change. There is no PBIX or cached binary model. The report and model were checked structurally but neither loaded nor executed in Power BI Desktop. No deployment or account access is needed for the web report.
* **src/** contains Python scripts, the exported DAX query, optional Power Query CSV loader and SQLite views. **analysis/** contains monthly analysis, cohort retention and a historical forecast test. **screenshots/** contains the eight web report renders.

## What the numbers suggest
Sales grew 9.2% in 2025, short of the 10% target. Contribution rose by 3.6%. Contribution margin slipped from 21.13% to 20.05%. Test higher basket values for cushions and examine rug returns. Affiliate shows high attributed ROAS but a smaller base than search. Use a controlled experiment before moving significant budget.

## Model and assumptions
The Orders grain is one order of one SKU, with one or more units. Calendar, Markets, Channels, Products and Customers each filter Orders one way by integer keys. Forecast and Scenario are disconnected. Targets stores the aggregate annual-growth benchmark by month. Dynamic targets use 110% of prior-year revenue for the selected slice. Growth needs one year in context. The native forecast is precomputed at store level. The web edition recomputes its forecast by market or channel. Interactive drill details and custom tooltips are web features.

All monetary amounts are USD. Gross less discounts and full refunds gives net sales. Returned units carry a partial product loss and extra shipping. Contribution deducts COGS, shipping, fees and channel spend. The illustrative net result subtracts $10 overhead per order and 20% of positive pre-tax earnings at the selected level. This is a simulation, not an accounting or tax estimate. Amounts round independently at display time.

Spend, clicks and impressions are attributed to orders by construction. Blended CAC uses all spend divided by first orders. Conversion uses orders per click. ROAS uses net sales over spend. Customers may appear in multiple channel, product or period rows. Distinct buyers cannot be summed across these groups.

RFM uses days from last purchase to 31 December 2025, number of orders and net sales. Champions have at least four orders, $350 in revenue and recency within 90 days. Inactive for over 180 days means at risk for repeat customers and dormant for others. The remaining buyers are repeat or recent one-time. Historical contribution per buyer is an observed value proxy, not predictive CLV. Retention groups orders by first purchase month. Missing cohort-month rows mean no activity or a month outside the observation window.

For January–June 2026 multiply the matching 2025 month by H2 2025 sales divided by H2 2024 sales. For the historical holdout, train only through June 2025 and predict H2 2025 from H2 2024 with H1 growth. Weighted absolute percentage error = sum of absolute forecast errors divided by total actual sales. The ±10% bounds are scenarios. Two years are insufficient to validate long-term seasonality.

## Rebuild from source
Run these commands from this folder using Python 3.12. Data, SQL, web and Power BI build scripts use the standard library. Run on a copy, as the Power BI builder rewrites generated files. Run verification without Python’s optimization flag so assertions remain enabled. The printed report and screenshots are reviewed snapshots of the baseline run.

    python src/python/generate.py
    python src/python/check.py
    python src/python/build_web.py
    python src/python/small.py
    python src/python/build_powerbi.py
    python src/python/validate.py
    python src/python/margin.py
    python src/python/verify_release.py

Seed 71629 controls the main data. The comparison sample uses seed 102. The generator simulates order seasonality and variation in product costs, returns, acquisition and basket size. Any conclusions apply only to this simulation.

## Validation
The baseline passed SQLite reconciliation, model snapshot decompression against all nine CSVs, 93 report and project schema checks, and field reference checks across 79 visuals. Both web reports were tested offline in Chromium. An independent decimal audit checked 351 values and labels in the ten-page PDF. Runtime validation in Power BI Desktop remains outstanding.

# ATELIER | E-commerce profitability

**Why did sales grow 9.2% while contribution margin fell?**

ATELIER is a fictional home décor retailer. All 50,000 orders across six markets are synthetic. No customer records or private business data were used.

[Read the case study](Atelier-Case-Study.pdf) · [Explore the SQL](analysis/queries.sql) · [Review the DAX](analysis/Measures.dax) · [Model and methods](METHODS.md)

![Overview of the interactive web dashboard](screenshots/01.png)

## Where the margin went

| Metric | 2024 | 2025 |
|---|---:|---:|
| Net sales | $2,344,028 | $2,560,201 |
| Contribution | $495,358 | $513,247 |
| Contribution margin | 21.13% | 20.05% |
| Marketing spend as a share of sales | 17.39% | 18.71% |

Marketing took an additional 1.32 percentage points of net sales. Lower product, shipping and fee costs as a share of sales offset part of that increase. Contribution still grew 3.6% in dollars.

**Next decision** — Test a small budget shift from search to affiliates against a control group. Compare incremental contribution after returns and marketing costs. Attributed return on ad spend alone cannot establish which orders the campaign caused.

## Explore the project

1. [Download the complete project](ATELIER.zip) and extract it to a short path. Open the extracted `atelier-bi` folder. The archive includes the full Power BI folder tree.
2. Open `Dashboard.html` locally in a desktop browser. Select a year, market or channel. On Profitability, raise spend by 10% to see the impact at fixed demand.
3. Run `python src/margin.py` from the project folder to reproduce the annual comparison with Python 3.12. Run `python src/validate.py` to check model snapshots and visual references.

**Power BI** — Inside [ATELIER.zip](ATELIER.zip), `PowerBI/Atelier.pbip` includes an editable report and semantic model. Keep the adjacent folders together and refresh in Power BI Desktop. Structural checks passed. Desktop execution is still unverified. The PDF and screenshots show the companion web dashboard.

## Further analysis

[Customer retention](analysis/Retention.csv) · [Forecast backtest](analysis/Backtest.csv) · [Data generator](src/generate.py) · [Full rebuild instructions](METHODS.md#rebuild-from-source)

[Abdelmalek Barje](https://www.linkedin.com/in/abdelmalek-brj/)

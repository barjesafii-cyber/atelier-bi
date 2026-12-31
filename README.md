# ATELIER | E-commerce profitability in Power BI

[![Power BI project](https://img.shields.io/badge/Power_BI-PBIP-F2C811?style=flat-square)](PowerBI/) [![44 DAX measures](https://img.shields.io/badge/DAX-44_measures-684693?style=flat-square)](src/dax/Measures.dax) [![Power Query](https://img.shields.io/badge/Power_Query-09786D?style=flat-square)](src/power-query/PowerQuery.pq) [![SQL](https://img.shields.io/badge/SQL-19566A?style=flat-square)](src/sql/queries.sql) [![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square)](src/python/) [![JavaScript](https://img.shields.io/badge/JavaScript-725811?style=flat-square)](web/dashboard.js)

**Why did sales grow 9.2% while contribution margin fell?**

ATELIER is a fictional home décor retailer. All 50,000 orders across six markets are synthetic. No customer records or private business data were used.

The [Power BI project](PowerBI/) includes an eight-page report and a [semantic model](PowerBI/Atelier.SemanticModel/model.bim) with nine tables and 44 DAX measures. The analysis tracks how marketing spend, product costs and returns affect contribution margin.

[Open the Power BI project folder](PowerBI/) · [Read the case study](Atelier-Case-Study.pdf) · [Explore the SQL](src/sql/queries.sql) · [Model and methods](METHODS.md)

*Companion web dashboard preview · Synthetic data*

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

1. [Download the complete project](https://github.com/barjesafii-cyber/atelier-bi/raw/main/ATELIER.zip) and extract it to a short path. Open the extracted `atelier-bi` folder. The archive includes the full Power BI folder tree.
2. Open `Dashboard.html` locally in a desktop browser. Select a year, market or channel. On Profitability, raise spend by 10% to see the impact at fixed demand.
3. Run `python src/python/margin.py` from the project folder to reproduce the annual comparison with Python 3.12. Run `python src/python/validate.py` to check model snapshots and visual references.

**Power BI** — [Atelier.pbip](PowerBI/Atelier.pbip) includes an editable report and semantic model. Keep the adjacent folders together and refresh in Power BI Desktop. Structural checks passed. Desktop execution is still unverified. The PDF and screenshots show the companion web dashboard.

## Source guide

| Component | Where to start |
| --- | --- |
| Python | [Generate orders](src/python/generate.py) · [Reconcile metrics](src/python/check.py) · [Build the report](src/python/build_powerbi.py) |
| Analytics | [SQLite views](src/sql/queries.sql) · [44 DAX measures](src/dax/Measures.dax) · [Optional CSV loader](src/power-query/PowerQuery.pq) |
| Power BI | [Report pages](PowerBI/Atelier.Report/definition/pages) · [Semantic model](PowerBI/Atelier.SemanticModel/model.bim) |
| Offline web | [HTML template](web/template.html) · [CSS](web/dashboard.css) · [JavaScript](web/dashboard.js) |
| Smaller example | [1,440-order dashboard](SmallStore/Dashboard-1440.html) |

Edit the files in **web/** and run **python src/python/build_web.py** and **python src/python/small.py** to regenerate both self-contained dashboards. [.gitattributes](.gitattributes) marks these two exports as generated and includes the hand-written SQLite views in language statistics. GitHub detects the languages and calculates their shares.

## Verification

Run from the extracted project folder with Python 3.12. These checks use the standard library and do not require a Power BI account.

~~~sh
python src/python/margin.py
python src/python/validate.py
python src/python/verify_release.py
~~~

The checks reconcile contribution, compare the model snapshots to the source CSVs, inspect visual references and validate both web exports. The small sample supports forecasts at store level only. Export is disabled when no breakdown is available.

## Further analysis

[Customer retention](analysis/Retention.csv) · [Forecast backtest](analysis/Backtest.csv) · [Data generator](src/python/generate.py) · [Full rebuild instructions](METHODS.md#rebuild-from-source)

[Abdelmalek Barje](https://www.linkedin.com/in/abdelmalek-brj/)

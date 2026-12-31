from generate_paths import root, D
import json, csv, base64, gzip, hashlib

for subdir in ("dax", "power-query"):
    (root / "src" / subdir).mkdir(parents=True, exist_ok=True)
P = root / "PowerBI"
R = P / "Atelier.Report"
S = P / "Atelier.SemanticModel"
F = R / "definition"
schema = "https://developer.microsoft.com/json-schemas/fabric/item/"


def dump(p, obj):
    p.parent.mkdir(exist_ok=True, parents=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf8", newline="\n")


def meta(k, v, **kw):
    return {
        "$schema": schema + "report/definition/" + k + "/" + v + "/schema.json",
        **kw,
    }


dump(
    P / "Atelier.pbip",
    {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0",
        "artifacts": [{"report": {"path": R.name}}],
        "settings": {"enableAutoRecovery": True},
    },
)
dump(
    R / "definition.pbir",
    {
        "$schema": schema + "report/definitionProperties/2.0.0/schema.json",
        "version": "4.0",
        "datasetReference": {"byPath": {"path": "../" + S.name}},
    },
)
dump(
    S / "definition.pbism",
    {
        "$schema": schema + "semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "1.0",
        "settings": {},
    },
)
tables = []
rels = []
measures = []
fields = {}
for path in sorted(D.glob("*.csv")):
    t = path.stem
    cols = next(csv.reader(path.open(encoding="utf8")))
    fields[t] = cols
    columns = []
    casts = []
    for k in cols:
        typ = (
            "string"
            if k
            in "Market Region Category Channel Product Cohort Segment Month Quarter".split()
            else "dateTime"
            if k == "Date"
            else "decimal"
            if k
            in "Base Low High Target ListUSD Gross Discount Refund Revenue COGS Shipping Fees Spend Profit Monetary ObservedValue".split()
            else "int64"
        )
        mtype = {
            "dateTime": "type date",
            "string": "type text",
            "int64": "Int64.Type",
            "decimal": "Currency.Type",
        }[typ]
        casts.append('{"' + k + '", ' + mtype + "}")
        co = {
            "name": k,
            "sourceColumn": k,
            "dataType": typ,
            "summarizeBy": "none" if typ != "decimal" else "sum",
        }
        if typ == "dateTime":
            co["formatString"] = "yyyy-MM-dd"
        if k.endswith("ID") and t != "Orders":
            co["isHidden"] = True
        if k.endswith("ID") and k != "OrderID" and t == "Orders":
            dim = {
                "DayID": "Calendar",
                "ProductID": "Products",
                "CustomerID": "Customers",
                "MarketID": "Markets",
                "ChannelID": "Channels",
            }[k]
            rels.append(
                {
                    "name": "Orders_" + dim,
                    "fromTable": t,
                    "fromColumn": k,
                    "toTable": dim,
                    "toColumn": k,
                    "crossFilteringBehavior": "oneDirection",
                }
            )
        columns.append(co)
    b = base64.b64encode(gzip.compress(path.read_bytes(), mtime=0)).decode()
    chunks = [b[j : j + 24000] for j in range(0, len(b), 24000)]
    expr = (
        ["let", "    Encoded = Text.Combine({"]
        + [
            '        "' + part + '"' + ("," if i < len(chunks) - 1 else "")
            for i, part in enumerate(chunks)
        ]
        + [
            "    }),",
            "    Raw = Binary.Decompress(Binary.FromText(Encoded, BinaryEncoding.Base64), Compression.GZip),",
            '    Source = Csv.Document(Raw, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
            "    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
            "    Typed = Table.TransformColumnTypes(Headers, {"
            + ", ".join(casts)
            + '}, "en-US")',
            "in",
            "    Typed",
        ]
    )
    tables.append(
        {
            "name": t,
            "columns": columns,
            "partitions": [
                {
                    "name": t,
                    "mode": "import",
                    "source": {"type": "m", "expression": expr},
                }
            ],
        }
    )
money = '"$"#,0;("$"#,0);"$"0'
percent = "0.0%;(0.0%);0.0%"
integer = "#,0"


def measure(n, e, fmt=money, folder="Commercial"):
    measures.append(dict(name=n, expression=e, formatString=fmt, displayFolder=folder))


for n, col in [
    ("Net Revenue", "Revenue"),
    ("Gross Sales", "Gross"),
    ("Discounts", "Discount"),
    ("Refunds", "Refund"),
    ("Product Cost", "COGS"),
    ("Delivery Cost", "Shipping"),
    ("Payment Fees", "Fees"),
    ("Media Spend", "Spend"),
    ("Contribution", "Profit"),
]:
    measure(n, "SUM('Orders'[" + col + "])")
for n, e in [
    ("Order Count", "COUNTROWS('Orders')"),
    ("Buyers", "DISTINCTCOUNT('Orders'[CustomerID])"),
    ("New Buyers", "SUM('Orders'[FirstOrder])"),
    ("Units Sold", "SUM('Orders'[Units])"),
    ("Active SKUs", "DISTINCTCOUNT('Orders'[ProductID])"),
    ("Market Count", "DISTINCTCOUNT('Orders'[MarketID])"),
    ("Clicks Total", "SUM('Orders'[Clicks])"),
    ("Impressions Total", "SUM('Orders'[Impressions])"),
]:
    measure(n, e, integer)
measure("AOV", "DIVIDE([Net Revenue],[Order Count])")
measure("Allocated Overhead", "[Order Count]*10", money, "Simulation")
measure(
    "Modelled Net Profit",
    "VAR EBT = [Contribution]-[Allocated Overhead] RETURN EBT-MAX(0, EBT)*0.20",
    money,
    "Simulation",
)
measure(
    "Modelled Net Margin",
    "DIVIDE([Modelled Net Profit],[Net Revenue])",
    percent,
    "Simulation",
)
measure("Gross Profit", "[Net Revenue]-[Product Cost]")
measure("Margin", "DIVIDE([Contribution],[Net Revenue])", percent)
measure("Gross Margin", "DIVIDE([Gross Profit],[Net Revenue])", percent)
measure("Return Rate", "DIVIDE(SUM('Orders'[Returned]),[Order Count])", percent)
measure(
    "Prior Revenue",
    "VAR PriorMonths = SELECTCOLUMNS(VALUES('Calendar'[MonthNo]), \"PriorIndex\", 'Calendar'[MonthNo]-12) RETURN CALCULATE([Net Revenue], REMOVEFILTERS('Calendar'), TREATAS(PriorMonths,'Calendar'[MonthNo]))",
    money,
    "Time",
)
measure(
    "Growth YoY",
    "IF(HASONEVALUE('Calendar'[Year]),DIVIDE([Net Revenue]-[Prior Revenue],[Prior Revenue]))",
    percent,
    "Time",
)
measure("Sales Target", "[Prior Revenue]*1.10", money, "Time")
measure("ROAS", "DIVIDE([Net Revenue],[Media Spend])", '0.00"x"', "Marketing")
measure("Blended CAC", "DIVIDE([Media Spend],[New Buyers])", money, "Marketing")
measure("CTR", "DIVIDE([Clicks Total],[Impressions Total])", percent, "Marketing")
measure("Conversion", "DIVIDE([Order Count],[Clicks Total])", percent, "Marketing")
measure("Observed Value", "DIVIDE([Contribution],[Buyers])", money, "Customers")
measure("Order Frequency", "DIVIDE([Order Count],[Buyers])", "0.00", "Customers")
measure(
    "Repeat Rate",
    "DIVIDE(COUNTROWS(FILTER(VALUES('Orders'[CustomerID]), [Order Count] > 1)), [Buyers])",
    percent,
    "Customers",
)
measure(
    "Scenario Change",
    "DIVIDE(SELECTEDVALUE('Scenario'[Change],0),100)",
    percent,
    "Simulation",
)
measure(
    "Adjusted Contribution",
    "[Contribution]-[Media Spend]*[Scenario Change]",
    money,
    "Simulation",
)
for n, k in [("Baseline", "Base"), ("Downside", "Low"), ("Upside", "High")]:
    measure(n, "SUM('Forecast'[" + k + "])", money, "Forecast")
measure("Scenario Sales", "[Baseline]*(1+[Scenario Change])", money, "Forecast")
measure(
    "Target Gap",
    "IF(NOT ISBLANK([Prior Revenue]),[Net Revenue]-[Sales Target])",
    money,
    "Time",
)
measure(
    "Revenue Share",
    "DIVIDE([Net Revenue],CALCULATE([Net Revenue],ALLSELECTED('Products')))",
    percent,
    "Products",
)
measure(
    "Product Rank",
    "RANKX(ALLSELECTED('Products'[Product]),[Contribution],,DESC,Dense)",
    integer,
    "Products",
)
next(t for t in tables if t["name"] == "Orders")["measures"] = measures
dump(
    S / "model.bim",
    {
        "name": "Atelier",
        "compatibilityLevel": 1567,
        "model": {
            "culture": "en-US",
            "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "sourceQueryCulture": "en-US",
            "tables": tables,
            "relationships": rels,
            "annotations": [{"name": "__PBI_TimeIntelligenceEnabled", "value": "0"}],
        },
    },
)
(root / "src/dax/Measures.dax").write_text(
    "DEFINE\n"
    + "\n".join(
        "    MEASURE 'Orders'[" + m["name"] + "] = " + m["expression"] for m in measures
    )
    + '\nEVALUATE SUMMARIZECOLUMNS(\'Calendar\'[Year], "Revenue", [Net Revenue], "Contribution", [Contribution], "Growth", [Growth YoY])\n',
    encoding="utf8", newline="\n",
)
(root / "src/power-query/PowerQuery.pq").write_text(
    """// Optional editable query for a CSV file. The PBIP already includes compressed snapshots.
(path as text) as table =>
let
    Source = Csv.Document(File.Contents(path),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source,[PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, """
    + next(t for t in tables if t["name"] == "Orders")["partitions"][0]["source"][
        "expression"
    ][-3].split("Headers, ")[1]
    + "\nin Typed\n",
    encoding="utf8", newline="\n",
)
dump(F / "version.json", meta("versionMetadata", "1.0.0", version="2.0.0"))
theme = {
    "name": "Atelier",
    "dataColors": ["#52E2BC", "#77B6FF", "#FFAC88", "#C8B6FF", "#FFE19D", "#49B8CB"],
    "background": "#102139",
    "foreground": "#F4F6FB",
    "tableAccent": "#52E2BC",
    "visualStyles": {
        "*": {
            "*": {
                "background": [
                    {
                        "show": True,
                        "color": {"solid": {"color": "#102139"}},
                        "transparency": 0,
                    }
                ],
                "title": [
                    {
                        "show": True,
                        "fontColor": {"solid": {"color": "#F4F6FB"}},
                        "fontSize": 12,
                    }
                ],
            }
        },
        "page": {
            "*": {
                "background": [
                    {"color": {"solid": {"color": "#091526"}}, "transparency": 0}
                ]
            }
        },
    },
}
dump(R / "StaticResources/RegisteredResources/Atelier.json", theme)
dump(
    F / "report.json",
    meta(
        "report",
        "2.1.0",
        themeCollection={
            "customTheme": {
                "name": "Atelier.json",
                "reportVersionAtImport": "5.55",
                "type": "RegisteredResources",
            }
        },
        resourcePackages=[
            {
                "name": "RegisteredResources",
                "type": "RegisteredResources",
                "items": [
                    {
                        "name": "Atelier.json",
                        "path": "Atelier.json",
                        "type": "CustomTheme",
                    }
                ],
            }
        ],
    ),
)
pages = [
    (
        "Executive overview",
        "Net Revenue|Order Count|Contribution|Buyers",
        "Calendar.Month",
        "Net Revenue|Contribution",
        "Markets.Market",
        "Net Revenue",
        "Products.Category",
        "Order Count|Net Revenue|AOV|Return Rate|Contribution|Margin",
    ),
    (
        "Sales and targets",
        "Net Revenue|Order Count|AOV|Sales Target",
        "Calendar.Month",
        "Net Revenue|Sales Target",
        "Calendar.Quarter",
        "Order Count",
        "Calendar.Quarter",
        "Order Count|Net Revenue|Prior Revenue|Growth YoY|Target Gap|Contribution",
    ),
    (
        "Marketing efficiency",
        "Media Spend|ROAS|Blended CAC|Conversion",
        "Channels.Channel",
        "ROAS",
        "Channels.Channel",
        "Blended CAC",
        "Channels.Channel",
        "Media Spend|Net Revenue|CTR|Conversion|ROAS|Blended CAC|Contribution",
    ),
    (
        "Customer value",
        "Buyers|Repeat Rate|Observed Value|Order Frequency",
        "Customers.Segment",
        "Buyers",
        "Customers.Segment",
        "Observed Value",
        "Customers.Segment",
        "Buyers|Order Count|Net Revenue|Order Frequency|Contribution|Observed Value",
    ),
    (
        "Product performance",
        "Active SKUs|Units Sold|Return Rate|Gross Profit",
        "Products.Category",
        "Contribution",
        "Products.Category",
        "Return Rate",
        "Products.Product",
        "Product Rank|Units Sold|Net Revenue|Revenue Share|Return Rate|Contribution|Margin",
    ),
    (
        "Market performance",
        "Market Count|Net Revenue|Contribution|Margin",
        "Markets.Market",
        "Net Revenue",
        "Markets.Market",
        "Margin",
        "Markets.Market",
        "Order Count|Buyers|Net Revenue|Delivery Cost|Media Spend|Contribution|Margin",
    ),
    (
        "Profitability and spend",
        "Net Revenue|Modelled Net Profit|Contribution|Adjusted Contribution",
        "Calendar.Month",
        "Contribution|Adjusted Contribution",
        "Products.Category",
        "Margin",
        "Products.Category",
        "Gross Sales|Discounts|Refunds|Product Cost|Delivery Cost|Payment Fees|Media Spend|Contribution",
    ),
    (
        "Revenue outlook",
        "Baseline|Downside|Upside|Scenario Sales",
        "Forecast.Month",
        "Baseline|Scenario Sales",
        "Forecast.Month",
        "Downside|Upside",
        "Forecast.Month",
        "Downside|Baseline|Upside|Scenario Sales",
    ),
]


def uid(x):
    return hashlib.sha1(str(x).encode()).hexdigest()[:20]


def prop(value):
    return {"expr": {"Literal": {"Value": value}}}


def project(ref):
    if "." in ref:
        t, k = ref.split(".")
        typ = "Column"
        assert k in fields[t]
    else:
        t, k = "Orders", ref
        typ = "Measure"
        assert k in [m["name"] for m in measures]
    return {
        "field": {typ: {"Expression": {"SourceRef": {"Entity": t}}, "Property": k}},
        "queryRef": t + "." + k,
        "nativeQueryRef": k,
    }


def visual(kind, title, x, y, w, h, roles):
    global idx
    idx += 1
    vid = uid((i, idx))
    obj = {
        "title": [
            {"properties": {"show": prop("true"), "text": prop("'" + title + "'")}}
        ]
    }
    visual = {
        "visualType": kind,
        "query": {
            "queryState": {
                role: {"projections": [project(a) for a in args.split("|")]}
                for role, args in roles.items()
            }
        },
        "visualContainerObjects": obj,
        "drillFilterOtherVisuals": True,
    }
    dump(
        pd / "visuals" / vid / "visual.json",
        meta(
            "visualContainer",
            "2.1.0",
            name=vid,
            position=dict(x=x, y=y, z=idx, width=w, height=h, tabOrder=idx),
            visual=visual,
        ),
    )


order = []
for i, (title, cards, x1, y1, x2, y2, x3, y3) in enumerate(pages):
    pn = uid(i)
    order.append(pn)
    pd = F / "pages" / pn
    idx = 0
    dump(
        pd / "page.json",
        meta(
            "page",
            "2.0.0",
            name=pn,
            displayName=f"{i + 1:02}   {title}",
            displayOption="FitToPage",
            width=1280,
            height=820,
        ),
    )
    filters = ["Calendar.Year", "Markets.Market", "Channels.Channel"]
    if i == 6:
        filters += ["Scenario.Change"]
    if i == 7:
        filters = ["Scenario.Change"]
    width = 1256 / len(filters)
    for j, f in enumerate(filters):
        visual(
            "slicer",
            (
                "Change % · single selection"
                if f == "Scenario.Change"
                else f.split(".")[1]
            ),
            16 + j * width,
            10,
            width - 8,
            108,
            {"Values": f},
        )
    for j, k in enumerate(cards.split("|")):
        visual("card", k, 16 + j * 314, 128, 305, 114, {"Values": k})
    for j, (dim, metric) in enumerate([(x1, y1), (x2, y2)]):
        visual(
            "lineChart" if dim.endswith(".Month") else "clusteredBarChart",
            metric.replace("|", " and ") + " by " + dim.split(".")[1].lower(),
            16 + 628 * j,
            253,
            619,
            284,
            {"Category": dim, "Y": metric},
        )
    visual(
        "tableEx",
        "Atelier   /   " + title + "   ·   Simulated data   ·   USD",
        16,
        548,
        1247,
        258,
        {"Values": x3 + "|" + y3},
    )
dump(
    F / "pages/pages.json",
    meta("pagesMetadata", "1.0.0", pageOrder=order, activePageName=order[0]),
)
print(len(measures), len(list(F.rglob("visual.json"))))

// The offline builder injects the synthetic dataset before this script.
const $ = s => document.querySelector(s),
    names = ['Overview', 'Sales', 'Marketing', 'Customers', 'Products', 'Markets', 'Profitability', 'Forecast'],
    titles = ['Revenue and contribution', 'Sales and seasonality', 'Marketing efficiency', 'Customer value and retention', 'Product economics', 'Market performance', 'Cost and margin analysis', 'Six-month revenue outlook'],
    M = data.Markets.map(a => a[1]),
    C = data.Channels.map(a => a[1]),
    P = data.Products,
    U = data.Customers,
    O = data.Orders,
    D = data.Calendar,
    months = Array.from({
        length: 24
    }, (_, i) => D.find(d => d[5] == i)[3]),
    num = x => Math.round(x + 1e-7).toLocaleString('en-US'),
    money = x => (x < 0 ? '−' : '') + '$' + num(Math.abs(x)),
    pct = x => (x * 100).toFixed(1) + '%',
    ratio = (x, y) => y ? x / y : 0,
    short = x => Math.abs(x) >= 1e6 ? '$' + (x / 1e6).toFixed(2) + 'm' : Math.abs(x) >= 1000 ? (x < 0 ? '−' : '') + '$' + (Math.abs(x) / 1000).toFixed(1) + 'k' : money(x),
    sum = (a, f) => a.reduce((v, r) => v + f(r), 0),
    mint = '#52e2bc',
    sky = '#77b6ff',
    warm = '#ffac88',
    mon = r => D[r[1]][5],
    group = (a, key) => {
        let g = new Map;
        for (let r of a) {
            let k = key(r);
            if (!g.has(k)) g.set(k, []);
            g.get(k).push(r)
        }
        return [...g].map(([k, v]) => agg(v, k))
    };

function agg(rows, k) {
    let z = i => Math.round(sum(rows, r => r[i]) * 100) / 100,
        n = rows.length,
        v = z(12),
        p = z(17),
        s = z(16),
        b = new Set(rows.map(r => r[2])).size,
        f = z(7),
        u = z(6),
        j = z(18);
    return {
        k,
        rows,
        n,
        v,
        p,
        s,
        b,
        f,
        u,
        click: j,
        imp: z(19),
        ctr: ratio(j, z(19)),
        cv: ratio(n, j),
        cac: ratio(s, f),
        roas: ratio(v, s),
        margin: ratio(p, v),
        aov: ratio(v, n),
        ret: ratio(z(8), n),
        cost: z(13),
        ship: z(14),
        fees: z(15),
        gross: z(9),
        disc: z(10),
        refund: z(11)
    }
}

function options(id, a) {
    $('#' + id).innerHTML = a.map(x => '<option>' + x + '</option>').join('');
    $('#' + id).onchange = render
}
options('year', ['All', 2024, 2025]);
options('market', ['All', ...M]);
options('channel', ['All', ...C]);
options('delta', data.Scenario.map(r => r[0] + '%'));
$('#delta').value = '0%';
let page = 0,
    scope = [],
    csv = [],
    drills = [];

function choose(i) {
    page = i;
    render()
}
$('nav').innerHTML = names.map((s, i) => '<button onclick="choose(' + i + ')">' + s + '</button>').join('');
$('#reset').onclick = () => {
    for (let id of ['year', 'market', 'channel']) $('#' + id).value = 'All';
    $('#delta').value = '0%';
    render()
};

function panel(title, sub, body) {
    return '<div class="panel"><h2>' + title + '</h2><p class="note">' + sub + '</p><div class="plots">' + body + '</div></div>'
}

function hook(r) {
    return r.rows ? ' data-hint="' + num(r.n) + ' orders · ' + money(r.v) + ' revenue · ' + pct(r.margin) + ' margin" onclick="drill(' + (drills.push(r) - 1) + ')"' : ''
}

function bars(arr, key, fmt = short, color = mint) {
    let hi = Math.max(...arr.map(x => x[key]), 0),
        lo = Math.min(...arr.map(x => x[key]), 0),
        w = hi - lo || 1;
    return arr.map(r => {
        let v = r[key];
        return '<div class="bar" ' + hook(r) + ' title="' + r.k + ' · ' + fmt(v) + '"><span>' + r.k + '</span><div class="rail"><i class="fill" style="left:' + 100 * (Math.min(v, 0) - lo) / w + '%;width:' + 100 * Math.abs(v) / w + '%;background:' + (v < 0 ? warm : color) + '"></i></div><b>' + fmt(v) + '</b></div>'
    }).join('')
}

function line(arr, key, alt, fmt = short) {
    let vals = arr.flatMap(r => [r[key], r[alt]]).filter(x => Number.isFinite(x)),
        max = Math.max(1, ...vals) * 1.1,
        min = Math.min(0, ...vals),
        x = i => 77 + 466 * i / Math.max(1, arr.length - 1),
        y = v => 184 - (v - min) / (max - min) * 162,
        s = '<svg viewBox="0 0 562 236">';
    for (let i = 0; i <= 4; i++) {
        let v = min + (max - min) * i / 4;
        s += '<text x="64" text-anchor="end" y="' + (y(v) + 4) + '">' + fmt(v) + '</text><path stroke="#29415b" d="M72 ' + y(v) + 'H550"/>'
    }
    for (let [a, c] of [
            [alt, sky],
            [key, mint]
        ]) {
        if (!a) continue;
        let pts = arr.map((r, i) => Number.isFinite(r[a]) ? x(i) + ',' + y(r[a]) : '').filter(Boolean);
        s += '<polyline points="' + pts.join(' ') + '" stroke="' + c + '" stroke-width="3" fill="none"/>';
        arr.forEach((r, i) => {
            if (Number.isFinite(r[a])) s += '<circle ' + hook(r) + ' cx="' + x(i) + '" cy="' + y(r[a]) + '" r="4" fill="' + c + '"><title>' + r.k + ' · ' + fmt(r[a]) + '</title></circle>'
        })
    }
    arr.forEach((r, i) => {
        if (i % Math.ceil(arr.length / 7) == 0 || i == arr.length - 1 && arr.length != 12) s += '<text x="' + x(i) + '" y="208" text-anchor="middle">' + ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][+r.k.slice(5) - 1] + ' ' + r.k.slice(2, 4) + '</text>'
    });
    return s + '</svg>'
}

function grid(head, rows, items = []) {
    return '<div class="scroll"><table><thead><tr>' + head.map(h => '<th>' + h + '</th>').join('') + '</tr></thead><tbody>' + rows.map((row, i) => '<tr ' + (items[i] ? hook(items[i]) : '') + '>' + row.map(v => '<td class="' + (/^(−|-)/.test(v) ? 'negative' : '') + '">' + v + '</td>').join('') + '</tr>').join('') + '</tbody></table></div>'
}

function dialog(h) {
    $('#more').innerHTML = h;
    $('dialog').showModal()
}

function drill(i) {
    let a = drills[i];
    if (!a) return;
    let z = group(a.rows, r => P[r[3]][2]).sort((a, b) => b.v - a.v).slice(0, 10);
    dialog('<h2>' + a.k + '</h2><p>' + num(a.n) + ' orders · ' + money(a.v) + ' net sales · ' + money(a.p) + ' contribution. Top products by revenue in this selection.</p>' + grid(['Product', 'Orders', 'Revenue', 'Margin'], z.map(r => [r.k, num(r.n), money(r.v), pct(r.margin)])))
}

function method() {
    dialog('<h2>Reading this report</h2><p>Fictional retailer · 2024–25 · ' + num(O.length) + ' single-product orders. All amounts in USD. Select bars, chart points or rows to inspect products. The CSV includes the full breakdown for the active table.</p><p>Revenue = gross less discounts and full refunds. Contribution deducts product costs, shipping, transaction fees and attributed media spend. It excludes overhead and taxes. Modelled net profit separately charges $10 overhead per order and 20% of positive pre-tax profit. Both are fictional assumptions.</p><p>Blended CAC divides total spend by first-time buyers. ROAS uses attributed revenue. Clicks and impressions are simulated funnel totals allocated to orders, not separate event logs.</p><p>Segments use all purchases through December 2025. Repeat rate uses purchases in the current filter. Observed value is historical contribution per buyer, not lifetime profit. Forecast uses prior-year sales scaled by trailing six-month growth. Scenarios are sensitivities, not confidence intervals.</p>')
}

function exportFile() {
    if (!csv.length) return;
    let a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([csv.map(r => r.map(x => '"' + x + '"').join(',')).join('\n')], {
        type: 'text/csv'
    }));
    a.download = names[page] + '.csv';
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000)
}

function render() {
    $('#export').disabled = true;
    drills = [];
    let year = $('#year').value,
        market = $('#market').value,
        channel = $('#channel').value,
        shift = parseInt($('#delta').value) / 100;
    $('#year').disabled = page == 7;
    $('#what').style.display = page >= 6 ? '' : 'none';
    $('#pn').textContent = '0' + (page + 1) + ' / 08';
    document.querySelectorAll('nav button').forEach((b, i) => b.classList.toggle('active', page == i));
    let all = O.filter(r => (market == 'All' || market == M[r[4]]) && (channel == 'All' || channel == C[r[5]]));
    scope = all.filter(r => page == 7 || year == 'All' || D[r[1]][2] == year);
    let custom = data.small || scope.length != O.length || page >= 6 && shift != 0;
    if (data.small) document.querySelector('header small.mint').textContent = 'Small store · 1,440 synthetic orders · USD';
    $('#title').textContent = titles[page];
    $('#context').textContent = [page == 7 ? 'Jan–Jun 2026 · trained through Dec 2025' : year == 'All' ? 'Jan 2024 – Dec 2025' : year, market == 'All' ? 'All markets' : market, channel == 'All' ? 'All channels' : channel].join('   /   ');
    $('#foot').textContent = page == 7 ? 'Growth-adjusted seasonal baseline  ·  scenarios ±10%' : 'Net sales after discounts and refunds  ·  contribution before overhead and tax';
    if (!scope.length) {
        $('.metrics').innerHTML = '';
        $('.charts').innerHTML = '';
        $('#table').innerHTML = 'No orders match. Try another selection.';
        $('aside').textContent = 'Reset filters to see all orders.';
        csv = [];
        return
    }
    let by = (f, key = 'v') => group(scope, f).sort((a, b) => b[key] - a[key]),
        mkt = by(r => M[r[4]]),
        ch = by(r => C[r[5]]),
        cat = by(r => P[r[3]][1]),
        a = agg(scope),
        hist = months.map((m, i) => agg(all.filter(r => mon(r) == i), m)),
        mo = hist.filter(r => page == 7 || year == 'All' || r.k.startsWith(year)),
        kpis, L, R, T, heads, items, values, insight;
    const four = [
            ['Net revenue', money(a.v), num(a.u) + ' units ordered'],
            ['Orders', num(a.n), money(a.aov) + ' average order'],
            ['Contribution', money(a.p), pct(a.margin) + ' margin'],
            ['Customers', num(a.b), num(a.f) + ' first orders']
        ],
        standard = (ar, topic) => {
            heads = [topic, 'Orders', 'Buyers', 'Net revenue', 'Avg. order', 'Returns', 'Contribution', 'Margin'];
            items = ar;
            values = ar.map(r => [r.k, num(r.n), num(r.b), money(r.v), money(r.aov), pct(r.ret), money(r.p), pct(r.margin)])
        };
    let h1 = hist.slice(0, 12),
        h2 = hist.slice(12),
        trend = ratio(sum(h2, x => x.v), sum(h1, x => x.v)) - 1;
    if (page == 0) {
        kpis = four;
        L = panel('Monthly performance', '<span class="mint">● Net revenue</span>　<span style="color:#77b6ff">● Contribution</span>', line(mo, 'v', 'p'));
        R = panel('Revenue by market', 'Ranked by net sales', bars(mkt, 'v'));
        T = 'Category performance';
        standard(cat, 'Category');
        insight = custom ? cat[0].k + ' leads sales in this selection. Compare its margin with ' + cat.at(-1).k + ' before expanding the range.' : 'Sales grew ' + pct(trend) + ' in 2025, but contribution margin fell from 21.13% to 20.05%. Review media costs and cushion pricing before scaling acquisition.'
    }
    if (page == 1) {
        let peak = mo.reduce((x, y) => x.v > y.v ? x : y),
            qs = group(scope, r => D[r[1]][4]).sort((x, y) => x.k.localeCompare(y.k)),
            g = ratio(sum(h2, r => r.v), sum(h1, r => r.v));
        kpis = [four[0], four[1],
            ['Peak month', peak.k, money(peak.v) + ' in sales'],
            ['2025 vs 2024', pct(g - 1), 'Full years · same market & channel']
        ];
        L = panel('Revenue by month', 'Selected period · USD', line(mo, 'v'));
        R = panel('Orders by quarter', 'Order volume, including refunded orders', bars(qs, 'n', num, sky));
        T = 'Quarterly performance';
        standard(qs, 'Quarter');
        insight = 'Peak sales came in ' + peak.k + '. Across both full years this segment ' + (g >= 1.1 ? 'exceeded' : 'missed') + ' the 10% growth target by ' + money(Math.abs(sum(h2, r => r.v) - 1.1 * sum(h1, r => r.v))) + '.'
    }
    if (page == 2) {
        let ranked = [...ch].sort((x, y) => y.roas - x.roas);
        kpis = [
            ['Media spend', money(a.s), num(a.click) + ' attributed clicks'],
            ['ROAS', a.roas.toFixed(2) + '×', 'Revenue per dollar spent'],
            ['Blended CAC', money(a.cac), num(a.f) + ' first orders'],
            ['Click conversion', pct(a.cv), pct(a.ctr) + ' click-through rate']
        ];
        L = panel('Return on ad spend', 'Net sales ÷ media spend', bars(ranked, 'roas', x => x.toFixed(2) + '×'));
        R = panel('Blended acquisition cost', 'Total spend ÷ first orders', bars([...ch].sort((a, b) => b.cac - a.cac), 'cac', money, sky));
        T = 'Attribution by channel';
        items = ch;
        heads = ['Channel', 'Spend', 'Revenue', 'CTR', 'Conversion', 'ROAS', 'CAC', 'Contribution'];
        values = ch.map(r => [r.k, money(r.s), money(r.v), pct(r.ctr), pct(r.cv), r.roas.toFixed(2) + '×', money(r.cac), money(r.p)]);
        insight = ch.length > 1 ? 'Test a modest budget shift from ' + ranked.at(-1).k + ' to ' + ranked[0].k + '. Compare incremental contribution in a holdout test before expanding.' : 'Compare ' + channel + ' with all channels to assess acquisition cost and contribution together.'
    }
    if (page == 3) {
        let seg = by(r => U[r[2]][6], 'b'),
            clients = by(r => r[2]),
            repeat = clients.filter(x => x.n > 1).length;
        seg.forEach(r => r.val = r.p / r.b);
        kpis = [four[3],
            ['Repeat buyers', pct(repeat / a.b), num(repeat) + ' with 2+ orders in scope'],
            ['Observed value', money(a.p / a.b), 'Contribution per buyer'],
            ['Purchase frequency', (a.n / a.b).toFixed(2), 'Orders per buyer']
        ];
        L = panel('RFM segments', 'Full-period segments as of Dec 2025 · buyers in scope', bars(seg, 'b', num));
        R = panel('Observed contribution per buyer', 'Historical value in the selected period', bars(seg, 'val', money, sky));
        T = 'Customer segments';
        standard(seg, 'Segment');
        insight = 'Test a win-back campaign with ' + num(seg.find(r => r.k == 'At risk')?.b || 0) + ' at-risk buyers. Compare repeat purchases against an untreated group. Segment definitions use the full 24 months.'
    }
    if (page == 4) {
        let sk = by(r => P[r[3]][2], 'p'),
            rc = [...cat].sort((x, y) => y.ret - x.ret);
        kpis = [
            ['Active SKUs', num(sk.length), 'Across ' + cat.length + ' categories'],
            ['Units ordered', num(a.u), (a.u / a.n).toFixed(2) + ' per order'],
            ['Return rate', pct(a.ret), num(a.ret * a.n) + ' orders refunded'],
            ['Top contribution', sk[0].k, money(sk[0].p)]
        ];
        L = panel('Contribution by category', 'After variable costs and media', bars([...cat].sort((a, b) => b.p - a.p), 'p'));
        R = panel('Return rate', 'Share of orders with a full refund', bars(rc, 'ret', pct, sky));
        T = 'Top six products by contribution';
        standard(sk, 'Product');
        insight = rc[0].k + ' have the highest return rate at ' + pct(rc[0].ret) + '. Review fit, specifications and customer expectations before increasing inventory.'
    }
    if (page == 5) {
        let z = [...mkt].sort((x, y) => y.margin - x.margin);
        kpis = [
            ['Markets', mkt.length, 'Reporting currency: USD'], four[0],
            ['Top market', mkt[0].k, pct(mkt[0].v / a.v) + ' of selected sales'],
            ['Best margin', pct(z[0].margin), z[0].k]
        ];
        L = panel('Market revenue', 'Net revenue after returns', bars(mkt, 'v'));
        R = panel('Contribution margin', 'Ranked by margin, not sales', bars(z, 'margin', pct, sky));
        T = 'Market comparison';
        standard(mkt, 'Market');
        insight = mkt.length > 1 ? z[0].k + ' leads on margin. Compare its shipping and media costs with those in ' + (['United States', 'United Kingdom'].includes(z.at(-1).k) ? 'the ' : '') + z.at(-1).k + ' before changing regional budgets.' : 'Check the channel mix in ' + market + ' against the all-market baseline.'
    }
    if (page == 6) {
        let costs = [
                ['Gross sales', a.gross],
                ['Discounts', -a.disc],
                ['Refunds', -a.refund],
                ['Product costs', -a.cost],
                ['Shipping', -a.ship],
                ['Payment fees', -a.fees],
                ['Media spend', -a.s]
            ].map(([k, v]) => ({
                k,
                v
            })),
            zz = a.p - a.s * shift;
        kpis = [four[0],
            ['Modelled net profit', money(a.p - 10 * a.n - Math.max(0, a.p - 10 * a.n) * .20), '$10/order overhead · 20% tax on gains'], four[2],
            ['Adjusted contribution', money(zz), pct(shift) + ' spend change · sales fixed']
        ];
        L = panel('Where gross sales go', 'Deductions from gross sales · USD', bars(costs.slice(1).map(r => ({
            k: r.k,
            v: -r.v
        })), 'v', short, sky));
        R = panel('Margin by category', 'Including allocated marketing costs', bars([...cat].sort((x, y) => y.margin - x.margin), 'margin', pct));
        T = 'Contribution bridge';
        let bal = 0;
        items = [];
        heads = ['Component', 'Amount', 'Share of gross', 'Remaining'];
        values = costs.map(r => [r.k, money(r.v), pct(r.v / a.gross), money(bal = Math.round((bal + r.v) * 100) / 100)]);
        insight = 'A ' + pct(shift) + ' change in media spend yields ' + money(zz) + ' contribution if revenue and other costs stay fixed. This isolates cost sensitivity, not demand effects.'
    }
    if (page == 7 && data.small && (channel != 'All' || market != 'All')) {
        $('.metrics').innerHTML = '';
        $('.charts').innerHTML = '';
        $('#table').textContent = 'The small sample supports a forecast at total-store level only.';
        $('aside').textContent = 'Reset filters to see the forecast.';
        csv = [];
        return
    }
    if (page == 7) {
        let total = (i, j) => sum(hist.slice(i, j), r => r.v),
            g = ratio(total(18, 24), total(6, 12)),
            check = ratio(total(12, 18), total(0, 6)),
            err = sum(hist.slice(18), (r) => Math.abs(r.v - hist[months.indexOf(r.k) - 12].v * check)) / total(18, 24),
            f = hist.slice(12, 18).map(r => ({
                k: r.k.replace('2025', '2026'),
                base: r.v * g,
                last: r.v,
                low: r.v * g * .9,
                high: r.v * g * 1.1,
                v: r.v * g * (1 + shift)
            })),
            base = sum(f, r => r.base);
        kpis = [
            ['H1 2026 baseline', money(base), 'Six-month net sales'],
            ['Growth rate', pct(g - 1), 'H2 2025 vs H2 2024'],
            ['Scenario', money(base * (1 + shift)), pct(shift) + ' versus baseline'],
            ['Holdout WAPE', pct(err), 'Jul–Dec 2025 · 6 months']
        ];
        L = panel('Monthly outlook', '<span class="mint">● Selected scenario</span>　<span style="color:#77b6ff">● Same month last year</span>', line(f, 'v', 'last'));
        R = panel('Baseline by month', 'Prior-year revenue × trailing growth factor', bars(f, 'base'));
        T = 'Revenue scenarios · fixed ±10% sensitivity';
        items = [];
        heads = ['Month', 'Prior year', 'Downside', 'Baseline', 'Upside', 'Selected'];
        values = f.map(r => [r.k, ...[r.last, r.low, r.base, r.high, r.v].map(money)]);
        insight = 'Plan for ' + money(base * .9) + ' to ' + money(base * 1.1) + ' across H1 2026. These are planning scenarios, not confidence bounds. Update monthly.'
    }
    $('.metrics').innerHTML = kpis.map(([k, v, d]) => '<div class="panel"><span class="micro">' + k + '</span><strong ' + (String(v).length >= 13 ? 'style="font-size:23px"' : '') + '>' + v + '</strong><p>' + d + '</p></div>').join('');
    $('.charts').innerHTML = L + R;
    $('#table').innerHTML = '<h2>' + T + '</h2>' + grid(heads, values.slice(0, 8).slice(0, page == 4 ? 6 : 8), items);
    csv = [heads, ...values];
    $('#export').disabled = values.length === 0;
    $('aside').innerHTML = '<b>' + (page == 6 ? 'Sensitivity' : 'Decision') + '</b>' + insight
}
const tip = document.createElement('div');
document.body.appendChild(tip);
tip.style.cssText = 'display:none;position:fixed;pointer-events:none;z-index:30;background:#f6fbff;color:#0b2138;padding:10px 14px;border-radius:6px;font:13px Segoe UI;box-shadow:0 5px 20px #05101d55';
document.addEventListener('mousemove', event => {
    let item = event.target.closest('[data-hint]');
    tip.style.display = item ? 'block' : 'none';
    if (item) {
        tip.textContent = item.dataset.hint;
        tip.style.left = Math.min(event.clientX + 14, innerWidth - tip.offsetWidth - 10) + 'px';
        tip.style.top = Math.max(6, event.clientY - 46) + 'px'
    }
});
window.onbeforeprint = () => tip.style.display = 'none';
render()

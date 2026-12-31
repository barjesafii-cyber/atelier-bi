from generate_paths import *
import csv,json
def coerce(x):
 try:return int(x)
 except ValueError:
  try:return float(x)
  except ValueError:return x
data={p.stem:[[coerce(x) for x in r] for r in list(csv.reader(p.open()))[1:]] for p in sorted(D.glob('*.csv'))}
(root/'Dashboard.html').write_text((root/'src/dashboard.html').read_text(encoding='utf8').replace('__DATA__',json.dumps(data,separators=(',',':'))),encoding='utf8')

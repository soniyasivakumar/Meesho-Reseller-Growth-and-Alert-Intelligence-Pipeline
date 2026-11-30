import csv, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
orders=list(csv.DictReader((ROOT/'data/orders.csv').open()))
resellers=list(csv.DictReader((ROOT/'data/resellers.csv').open()))
ids={x['reseller_id'] for x in resellers}
checks={
'900 orders':len(orders)==900,
'24 resellers':len(ids)==24,
'unique order IDs':len({x['order_id'] for x in orders})==len(orders),
'reseller foreign keys':all(x['reseller_id'] in ids for x in orders),
'positive quantity':all(int(x['quantity'])>0 for x in orders),
'positive price':all(float(x['unit_price'])>0 for x in orders),
'five categories':len({x['category'] for x in orders})==5,
'no blank order fields':all(all(v!='' for v in x.values()) for x in orders)}
report={'checks':checks,'passed':sum(checks.values()),'total':len(checks),'dataset':'synthetic','orders':len(orders),'resellers':len(ids)}
(ROOT/'validation_report.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
sys.exit(0 if all(checks.values()) else 1)

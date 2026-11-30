import sqlite3, csv, json, time, statistics, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
checks={}
def check(name, condition):
    checks[name]=bool(condition)
def benchmark(con, query, index):
    def measure():
        plan=con.execute('EXPLAIN QUERY PLAN '+query).fetchall()
        result=con.execute(query).fetchall()
        times=[]
        for _ in range(7):
            t=time.perf_counter(); con.execute(query).fetchall(); times.append((time.perf_counter()-t)*1000)
        return result, {'plan':plan,'median_ms':round(statistics.median(times),3)}
    a,before=measure(); con.execute(index); b,after=measure(); check('index preserves query results',a==b)
    return {'query':query,'index':index,'before':before,'after':after,'note':'Seven warm-cache runs; timings vary by machine.'}
def finish(extra):
    report={'checks':checks,'passed':sum(checks.values()),'total':len(checks),**extra}
    (ROOT/'validation_report.json').write_text(json.dumps(report,indent=2)); print(json.dumps(report,indent=2)); sys.exit(0 if all(checks.values()) else 1)
orders=list(csv.DictReader((ROOT/'data/orders.csv').open())); resellers=list(csv.DictReader((ROOT/'data/resellers.csv').open())); ids={x['reseller_id'] for x in resellers}
check('900 orders',len(orders)==900); check('24 resellers',len(ids)==24); check('unique order IDs',len({x['order_id'] for x in orders})==len(orders)); check('reseller foreign keys',all(x['reseller_id'] in ids for x in orders)); check('positive quantity',all(int(x['quantity'])>0 for x in orders)); check('positive price',all(float(x['unit_price'])>0 for x in orders)); check('five categories',len({x['category'] for x in orders})==5); check('no blank order fields',all(all(v!='' for v in x.values()) for x in orders)); finish({'dataset':'synthetic','orders':len(orders),'resellers':len(ids)})

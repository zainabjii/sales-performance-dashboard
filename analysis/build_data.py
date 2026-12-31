"""Reproduce the synthetic source and independently clean it. Python standard library only."""
from pathlib import Path
import csv, random, datetime, json, collections, decimal
from decimal import Decimal as D
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'; DATA.mkdir(exist_ok=True)
RANDOM_SEED=20261231
rng=random.Random(RANDOM_SEED)
REGIONS=['North','South','East','West','Central']
CATALOG={
 'Electronics Accessories':[('USB Cable',199,115),('Phone Stand',249,136),('Earbuds Case',299,193),('Charging Adapter',399,245)],
 'Fashion Accessories':[('Wallet',249,135),('Hair Band Set',119,56),('Sunglasses',299,160),('Keychain',99,45)],
 'Home & Kitchen':[('Storage Box',229,135),('Coffee Mug',199,106),('Kitchen Towels',179,89),('Water Bottle',349,205)],
 'Office Supplies':[('Notebook',129,65),('Pen Set',99,48),('Desk Organizer',249,151),('Sticky Notes',89,37)],
 'Personal Care':[('Hand Wash',149,86),('Face Towel',119,62),('Travel Kit',249,148),('Body Lotion',249,135)]
}
COLS=['OrderID','OrderDate','Region','Category','Product','Quantity','UnitPrice','UnitCost','Discount']
CLEAN_COLS=COLS+['Month','Revenue','Cost','Profit']
def money(v):return D(v).quantize(D('0.01'),rounding=decimal.ROUND_HALF_UP)
def raw_row(i,invalid=False):
    region=rng.choices(REGIONS,[25,24,16,22,13])[0];cat=rng.choices(list(CATALOG),[20,18,26,22,14])[0]
    product,price,cost=rng.choice(CATALOG[cat]); month=rng.choices(range(1,13),[6,6,7,7,7,8,8,8,9,11,12,11])[0]
    date=datetime.date(2025,month,rng.randint(1,28))
    qty=rng.choices([1,2,3],[55,35,10])[0]
    price=money(D(price)*D(str(rng.choice([.95,1,1,1.05]))))
    cost=money(D(cost)*D(str({'North':1.05,'South':.96,'East':1.06,'West':1.01,'Central':1.10}[region])))
    discount=D(str(rng.choices([0,.05,.1,.15,.2,.35],[25,27,24,12,9,3])[0]))
    # Messy text mirrors a typical export; Power Query normalizes it.
    raw_reg=region.lower() if rng.random()<.10 else region
    if rng.random()<.12:raw_reg=' '+raw_reg+' '
    raw_cat=cat.lower() if rng.random()<.08 else cat
    if rng.random()<.10:raw_cat=' '+raw_cat+' '
    raw_prod=' '+product+' ' if rng.random()<.10 else product
    if invalid:
        if i%4==0:qty=''
        elif i%4==1:qty=0
        elif i%4==2:raw_reg=''
        else:date=None
    return [f'ORD-{i:06}',date.isoformat() if date else '',raw_reg,raw_cat,raw_prod,qty,str(price),str(cost),str(discount)]
def write_csv(path,headers,rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(headers);w.writerows(rows)
def generate():
    valid=[raw_row(i) for i in range(1,10401)]
    invalid=[raw_row(i,True) for i in range(10401,10481)]
    dup=[list(x) for x in rng.sample(valid,240)]
    raw=valid+invalid+dup;rng.shuffle(raw)
    write_csv(DATA/'sales_raw.csv',COLS,raw)
def clean():
    seen=set(); cleaned=[];invalid_count=duplicates=0
    with (DATA/'sales_raw.csv').open(encoding='utf-8') as f:
        for rec in csv.DictReader(f):
            try:
                oid=rec['OrderID'].strip();date=datetime.date.fromisoformat(rec['OrderDate'].strip())
                region=rec['Region'].strip().title()
                cat=rec['Category'].strip().title()
                product=rec['Product'].strip()
                qty=int(rec['Quantity']);price=D(rec['UnitPrice']);cost=D(rec['UnitCost']);disc=D(rec['Discount'])
                assert oid and region in REGIONS and cat in CATALOG and product and qty>0 and price>0 and cost>=0 and D(0)<=disc<=D(1)
            except (ValueError,decimal.InvalidOperation,AssertionError):
                invalid_count+=1;continue
            if oid in seen:duplicates+=1;continue
            seen.add(oid)
            revenue=money(D(qty)*price*(D(1)-disc));totalcost=money(D(qty)*cost);profit=revenue-totalcost
            cleaned.append([oid,date.isoformat(),region,cat,product,qty,float(price),float(cost),float(disc),date.strftime('%Y-%m'),float(revenue),float(totalcost),float(profit)])
    cleaned.sort(key=lambda x:x[0])
    write_csv(DATA/'sales_clean.csv',CLEAN_COLS,cleaned)
    return cleaned, invalid_count,duplicates
def summarize(rows):
    def agg(items):
        revenue=sum(money(str(x[10])) for x in items);cost=sum(money(str(x[11])) for x in items);profit=revenue-cost
        return {'orders':len(items),'units':sum(x[5] for x in items),'revenue':float(revenue),'cost':float(cost),'profit':float(profit),'margin':float(profit/revenue) if revenue else None}
    groups={key:{label:agg([x for x in rows if x[index]==label]) for label in sorted(set(x[index] for x in rows))} for key,index in [('regions',2),('categories',3),('months',9),('products',4)]}
    total=agg(rows)
    return {'total':total,**groups}
if __name__=='__main__':
    generate();rows,invalid,duplicates=clean();summary=summarize(rows)
    summary['audit']={'raw_rows':len(rows)+invalid+duplicates,'invalid_rows':invalid,'duplicate_rows':duplicates,'clean_rows':len(rows),'seed':RANDOM_SEED}
    assert len(rows)==10400 and invalid==80 and duplicates==240
    assert summary['total']['revenue']>2500000
    assert len(summary['regions'])==5
    (DATA/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps({'audit':summary['audit'],'total':summary['total'],'regions':summary['regions']},indent=2))

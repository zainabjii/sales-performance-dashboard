"""Generate an offline, interactive dashboard from checked, clean data."""
from pathlib import Path
import csv, json, collections
from decimal import Decimal
ROOT=Path(__file__).resolve().parents[1]
groups=collections.defaultdict(lambda:[0,0,0,0])
with (ROOT/'data/sales_clean.csv').open() as f:
    for row in csv.DictReader(f):
        a=groups[(row['Month'],row['Region'],row['Category'])]
        a[0]+=1;a[1]+=int(row['Quantity']);a[2]+=int(Decimal(row['Revenue'])*100);a[3]+=int(Decimal(row['Cost'])*100)
data=[[*key,*values] for key,values in sorted(groups.items())]
html='''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sales Performance &amp; Profitability | Portfolio Demo</title>
<style>
:root{--ink:#17343f;--muted:#5c707a;--primary:#186c73;--secondary:#d3a14a;--line:#dce6e8;--bg:#f4f7f8}
*{box-sizing:border-box}body{margin:0;font-family:Inter,system-ui,-apple-system,Segoe UI,sans-serif;color:var(--ink);background:var(--bg);font-size:14px}
main{max-width:1400px;margin:auto;padding:30px 36px 32px}header{display:flex;align-items:flex-end;justify-content:space-between;gap:24px;border-bottom:1px solid var(--line);padding-bottom:18px}.eyebrow{font-size:11px;letter-spacing:.08em;color:var(--primary);font-weight:700;text-transform:uppercase;margin-bottom:7px}h1{font-size:30px;line-height:1.15;margin:0 0 6px;letter-spacing:-.025em}p{margin:0;color:var(--muted);line-height:1.45}.source{font-size:12px;text-align:right;color:var(--muted);white-space:nowrap}
.filters{display:grid;grid-template-columns:1fr 1.3fr 1fr auto;align-items:end;gap:12px;margin:16px 0}label{font-size:11px;font-weight:700;color:var(--muted);display:block;margin-bottom:5px}select,button{border:1px solid #c8d8dc;border-radius:7px;background:white;color:var(--ink);font:inherit;padding:10px 12px;width:100%;height:40px}button{cursor:pointer;font-weight:650;white-space:nowrap;width:auto}button:hover,select:hover{border-color:var(--primary)}select:focus-visible,button:focus-visible{outline:3px solid #82b3b5;outline-offset:2px}.download{background:var(--primary);color:white;border-color:var(--primary)}
.controls{display:flex;gap:8px}.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:12px}.card,.panel{background:white;border:1px solid var(--line);border-radius:12px}.card{padding:15px 17px;min-height:99px}.card .label{font-size:12px;font-weight:600;color:var(--muted)}.num{font-size:30px;line-height:1.2;font-weight:720;margin:8px 0 3px;letter-spacing:-.03em}.detail{font-size:11px;color:var(--muted)}
.grid{display:grid;grid-template-columns:1.15fr 1fr;gap:12px}.panel{padding:17px;min-width:0}.panel h2{font-size:15px;line-height:1.25;margin:0 0 3px}.sub{font-size:12px;color:var(--muted);margin-bottom:13px}.legend{display:flex;gap:16px;color:var(--muted);font-size:11px;margin-bottom:7px}.chip{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px}.bars{display:grid;gap:12px}.row{display:grid;grid-template-columns:minmax(90px,140px) minmax(0,1fr) 66px;align-items:center;gap:10px;min-height:22px;font-size:12px}.barcell{display:flex;flex-direction:column;gap:3px}.track{height:9px;border-radius:3px;background:#f0f4f5;overflow:hidden}.fill{height:100%;border-radius:3px;min-width:0}.barval{text-align:right;font-weight:650;font-variant-numeric:tabular-nums}.neg{color:#b94c3c}svg{display:block;width:100%;height:auto;overflow:visible}.note{margin-top:12px;display:grid;grid-template-columns:1fr 1fr;gap:12px}.insight{background:#eaf3f2;border:1px solid #cfe5e2;border-radius:10px;padding:12px 15px}.insight strong{font-size:12px;color:var(--primary);display:block;margin-bottom:4px}.insight p{font-size:12px;color:var(--ink)}footer{margin-top:15px;color:var(--muted);font-size:11px;line-height:1.5}
@media(max-width:850px){main{padding:20px}header{align-items:flex-start;flex-direction:column;gap:8px}.source{text-align:left}.filters{grid-template-columns:1fr 1fr}.kpis{grid-template-columns:repeat(2,1fr)}.grid,.note{grid-template-columns:1fr}}@media(max-width:480px){main{padding:12px}.filters{grid-template-columns:1fr}.num{font-size:24px}.row{grid-template-columns:112px 1fr 55px;gap:6px}.controls{flex-wrap:wrap}}
</style></head><body><main><header><div><div class="eyebrow">Retail analytics project</div><h1>Sales Performance &amp; Profitability</h1><p>Net sales, gross profit and margin across five regions and five product categories.</p></div><div class="source">Jan-Dec 2025<br>Simulated retail data · INR</div></header>
<section class="filters" aria-label="Dashboard filters"><div><label for="region">Region</label><select id="region"></select></div><div><label for="category">Product category</label><select id="category"></select></div><div><label for="month">Month</label><select id="month"></select></div><div class="controls"><button id="reset">Reset</button><button class="download" id="export">Export summary</button></div></section>
<section class="kpis" aria-label="Key performance indicators">
<div class="card"><div class="label">Net sales</div><div class="num" id="revenue"></div><div class="detail" id="revenueDetail"></div></div>
<div class="card"><div class="label">Gross profit</div><div class="num" id="profit"></div><div class="detail">Net sales less product cost</div></div>
<div class="card"><div class="label">Gross margin</div><div class="num" id="margin"></div><div class="detail">Gross profit / net sales</div></div>
<div class="card"><div class="label">Orders</div><div class="num" id="orders"></div><div class="detail" id="units"></div></div></section>
<section class="grid">
<div class="panel"><h2>Monthly net sales and profit</h2><div class="sub">INR lakh · month of order</div><div class="legend"><span><i class="chip" style="background:#186c73"></i>Net sales</span><span><i class="chip" style="background:#d3a14a"></i>Gross profit</span></div><div id="trend"></div></div>
<div class="panel"><h2>Regional performance</h2><div class="sub">Net sales and gross profit · INR lakh</div><div class="legend"><span><i class="chip" style="background:#186c73"></i>Net sales</span><span><i class="chip" style="background:#d3a14a"></i>Gross profit</span></div><div id="regions" class="bars"></div></div>
<div class="panel"><h2>Net sales by product category</h2><div class="sub">Ranked by net sales · INR lakh</div><div id="categories" class="bars"></div></div>
<div class="panel"><h2>Regional gross margin</h2><div class="sub">Gross profit as a percentage of net sales</div><div id="margins" class="bars"></div></div>
</section>
<section class="note"><div class="insight"><strong>Revenue leader</strong><p id="revenueInsight"></p></div><div class="insight"><strong>Margin opportunity</strong><p id="marginInsight"></p></div></section>
<footer>Source: simulated sales transactions (10,720 raw records; 10,400 valid unique orders after removing 240 duplicates and 80 invalid rows). All chart figures are computed from the clean dataset. Gross profit excludes operating expenses and tax.</footer>
</main><script>
const data=__DATA__;
const $=id=>document.getElementById(id), money=x=>new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(x/100), lakhs=x=>'₹'+(x/10000000).toFixed(2)+'L', count=x=>new Intl.NumberFormat('en-IN').format(x), percent=x=>x===null?'n.a.':(x*100).toFixed(1)+'%', monthLabel=m=>new Date(m+'-01T00:00:00').toLocaleDateString('en-IN',{month:'short',year:'2-digit'});
const allMonths=[...new Set(data.map(d=>d[0]))].sort(), allRegions=[...new Set(data.map(d=>d[1]))].sort(), allCategories=[...new Set(data.map(d=>d[2]))].sort();
function choices(id,items,label){$(id).append(new Option('All '+label,'All'));for(const val of items)$(id).append(new Option(id==='month'?monthLabel(val):val,val));$(id).addEventListener('change',render)}
choices('region',allRegions,'regions');choices('category',allCategories,'categories');choices('month',allMonths,'months');
function selected(){return data.filter(d=>['month','region','category'].every((key,i)=>$(key).value==='All'||$(key).value===d[i]))}
function agg(rows){const a=rows.reduce((a,d)=>{for(let i=0;i<4;i++)a[i]+=d[i+3];return a},[0,0,0,0]);return{orders:a[0],units:a[1],revenue:a[2],cost:a[3],profit:a[2]-a[3],margin:a[2]?(a[2]-a[3])/a[2]:null}}
function group(rows,index,labels){return labels.map(label=>({label,...agg(rows.filter(d=>d[index]===label))}))}
function text(id,value){$(id).textContent=value}
function make(tag,cls,content){const el=document.createElement(tag);if(cls)el.className=cls;if(content!==undefined)el.textContent=content;return el}
function barChart(id,items,metric,format,dual=false){const box=$(id);box.replaceChildren();const sorted=items.filter(a=>a.orders).sort((a,b)=>b[metric]-a[metric]);let max=metric==='margin'?1:Math.max(1,...sorted.map(a=>a[metric]));for(const a of sorted){const row=make('div','row');row.append(make('div','',a.label));const bc=make('div','barcell');for(const [measure,color] of [[metric,'#186c73'],...(dual?[['profit','#d3a14a']]:[])]){const track=make('div','track');const fill=make('div','fill');fill.style.background=a[measure]<0?'#b94c3c':color;fill.style.width=(Math.max(0,Math.min(1,a[measure]/max))*100)+'%';track.title=format(a[measure]);track.append(fill);bc.append(track)}row.append(bc,make('div','barval',format(a[metric])));box.append(row)}if(!sorted.length)box.append(make('p','','No orders match your selection.'))}
function trend(items){const W=640,H=185,left=46,right=10,top=8,bottom=28,pw=W-left-right,ph=H-top-bottom;let max=Math.max(...items.map(d=>d.revenue),1),step=Math.ceil(max/4/1000000)*1000000;max=step*4;const x=i=>left+(items.length===1?pw/2:pw*i/(items.length-1)), y=v=>top+ph-ph*v/max;
let s='<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Monthly net sales and gross profit trend">';
for(let i=0;i<=4;i++){const v=max*i/4,yy=y(v);s+='<line x1="'+left+'" y1="'+yy+'" x2="'+(W-right)+'" y2="'+yy+'" stroke="#e2ebed"/><text x="'+(left-7)+'" y="'+(yy+4)+'" text-anchor="end" font-size="10" fill="#5c707a">'+(v/10000000).toFixed(1)+'</text>'}
for(const [key,color] of [['revenue','#186c73'],['profit','#d3a14a']]){s+='<polyline fill="none" stroke="'+color+'" stroke-width="2.8" stroke-linejoin="round" points="'+items.map((a,i)=>x(i)+','+y(a[key])).join(' ')+'"/>';items.forEach((a,i)=>s+='<circle cx="'+x(i)+'" cy="'+y(a[key])+'" r="3.2" fill="'+color+'"><title>'+monthLabel(a.label)+': '+money(a[key])+'</title></circle>')}
items.forEach((a,i)=>{s+='<text x="'+x(i)+'" y="'+(H-8)+'" text-anchor="middle" font-size="10" fill="#5c707a">'+monthLabel(a.label).split(' ')[0]+'</text>'});s+='</svg>'; $('trend').innerHTML=s}
function render(){const rows=selected(),a=agg(rows),r=group(rows,1,allRegions),cats=group(rows,2,allCategories),months=group(rows,0,$('month').value==='All'?allMonths:[$('month').value]);
text('revenue',lakhs(a.revenue));text('profit',lakhs(a.profit));text('margin',percent(a.margin));text('orders',count(a.orders));text('revenueDetail',money(a.revenue)+' after discounts');text('units',count(a.units)+' units sold');trend(months);barChart('regions',r,'revenue',lakhs,true);barChart('categories',cats,'revenue',lakhs);barChart('margins',r,'margin',percent);
const valid=r.filter(x=>x.orders),leader=[...valid].sort((a,b)=>b.revenue-a.revenue)[0],weak=[...valid].sort((a,b)=>a.margin-b.margin)[0];
text('revenueInsight',leader?leader.label+' leads the selection with '+lakhs(leader.revenue)+' net sales ('+percent(leader.revenue/a.revenue)+' of selected sales).':'No matching orders.');
text('marginInsight',weak?weak.label+' has the lowest regional gross margin at '+percent(weak.margin)+'. Compare discounting and product mix before drawing conclusions.':'No matching orders.')}
$('reset').onclick=()=>{for(const key of ['region','category','month'])$(key).value='All';render()};
$('export').onclick=()=>{let lines=['Region,Orders,Units,Revenue_INR,Cost_INR,Profit_INR,GrossMargin'];for(const a of group(selected(),1,allRegions).filter(a=>a.orders))lines.push([a.label,a.orders,a.units,(a.revenue/100).toFixed(2),(a.cost/100).toFixed(2),(a.profit/100).toFixed(2),a.margin.toFixed(6)].join(','));let blob=new Blob([lines.join('\\n')],{type:'text/csv;charset=utf-8;'}),url=URL.createObjectURL(blob),el=document.createElement('a');el.href=url;el.download='filtered_region_summary.csv';el.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};
render();
</script></body></html>'''
(ROOT/'Dashboard_Preview.html').write_text(html.replace('__DATA__',json.dumps(data,separators=(',',':'))),encoding='utf-8')
print('Preview groups',len(data))

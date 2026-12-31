"""Generate the Power BI source project and reproducible Power Query / DAX scripts."""
from pathlib import Path
import json, zlib, base64, uuid, textwrap
ROOT=Path(__file__).resolve().parents[1]
PBI=ROOT/'powerbi'
base='https://developer.microsoft.com/json-schemas/fabric/'
def write(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def schema(kind,version):return base+'item/report/definition/'+kind+'/'+version+'/schema.json'
def tag(name):return str(uuid.uuid5(uuid.NAMESPACE_URL,'https://portfolio.local/sales-performance/'+name))
raw=(ROOT/'data/sales_raw.csv').read_bytes()
co=zlib.compressobj(level=9,wbits=-15);encoded=base64.b64encode(co.compress(raw)+co.flush()).decode()
chunks=[encoded[i:i+12000] for i in range(0,len(encoded),12000)]
embedded='Binary.Decompress(Binary.FromText(Text.Combine({\n'+',\n'.join('        "'+v+'"' for v in chunks)+'\n    }), BinaryEncoding.Base64), Compression.Deflate)'
def m_query(source):
    return '''let
    Source = Csv.Document('''+source+''', [Delimiter=",", Columns=9, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    CleanText = Table.TransformColumns(Headers, {
        {"OrderID", each if _ = null then null else Text.Trim(_), type text},
        {"Region", each if _ = null then null else Text.Proper(Text.Trim(_)), type text},
        {"Category", each if _ = null then null else Text.Proper(Text.Trim(_)), type text},
        {"Product", each if _ = null then null else Text.Trim(_), type text}
    }),
    Typed = Table.TransformColumnTypes(CleanText, {{"OrderDate", type date}, {"Quantity", Int64.Type}, {"UnitPrice", Currency.Type}, {"UnitCost", Currency.Type}, {"Discount", type number}}, "en-US"),
    NoErrors = Table.RemoveRowsWithErrors(Typed),
    ValidOrders = Table.SelectRows(NoErrors, each [OrderID] <> null and [OrderID] <> "" and [OrderDate] <> null and [Quantity] <> null and [Quantity] > 0 and [UnitPrice] <> null and [UnitPrice] > 0 and [UnitCost] <> null and [UnitCost] >= 0 and [Discount] <> null and [Discount] >= 0 and [Discount] <= 1 and List.Contains({"North","South","East","West","Central"}, [Region]) and List.Contains({"Electronics Accessories","Fashion Accessories","Home & Kitchen","Office Supplies","Personal Care"}, [Category]) and [Product] <> null and [Product] <> ""),
    UniqueOrders = Table.Distinct(ValidOrders, {"OrderID"}),
    Month = Table.AddColumn(UniqueOrders, "Month", each Date.ToText([OrderDate], "yyyy-MM", "en-US"), type text),
    Revenue = Table.AddColumn(Month, "Revenue", each Number.Round(Value.Multiply(Value.Multiply([Quantity], [UnitPrice], Precision.Decimal), Value.Subtract(1, [Discount], Precision.Decimal), Precision.Decimal), 2, RoundingMode.AwayFromZero), Currency.Type),
    Cost = Table.AddColumn(Revenue, "Cost", each Number.Round(Value.Multiply([Quantity], [UnitCost], Precision.Decimal), 2, RoundingMode.AwayFromZero), Currency.Type),
    Profit = Table.AddColumn(Cost, "Profit", each Value.Subtract([Revenue], [Cost], Precision.Decimal), Currency.Type),
    Sorted = Table.Sort(Profit, {{"OrderID", Order.Ascending}})
in
    Sorted'''
path_code=m_query('File.Contents("C:\\REPLACE_WITH_YOUR_FOLDER\\sales_raw.csv")')
(PBI/'Sales_PowerQuery.m').write_text(path_code+'\n',encoding='utf-8')
measure_specs=[
('Total Revenue','SUM(Sales[Revenue])','"₹"#,##0.00'),
('Total Cost','SUM(Sales[Cost])','"₹"#,##0.00'),
('Gross Profit','[Total Revenue] - [Total Cost]','"₹"#,##0.00'),
('Gross Margin %','DIVIDE([Gross Profit], [Total Revenue])','0.0%'),
('Total Orders','DISTINCTCOUNT(Sales[OrderID])','#,##0'),
('Units Sold','SUM(Sales[Quantity])','#,##0'),
('Average Order Value','DIVIDE([Total Revenue], [Total Orders])','"₹"#,##0.00'),
('Revenue Share %','DIVIDE([Total Revenue], CALCULATE([Total Revenue], ALLSELECTED(Sales[Region])))','0.0%')
]
(PBI/'DAX_Measures.txt').write_text('\n\n'.join(f'{n} = {exp}' for n,exp,fmt in measure_specs)+'\n',encoding='utf-8')
modelname='Sales Performance'
sm=PBI/(modelname+'.SemanticModel');rpt=PBI/(modelname+'.Report')
write(PBI/'Sales Performance.pbip',{'$schema':base+'pbip/pbipProperties/1.0.0/schema.json','version':'1.0','artifacts':[{'report':{'path':modelname+'.Report'}}],'settings':{'enableAutoRecovery':True}})
write(sm/'definition.pbism',{'$schema':base+'item/semanticModel/definitionProperties/1.0.0/schema.json','version':'4.2','settings':{'qnaEnabled':False}})
specs=[('OrderID','string',None),('OrderDate','dateTime','dd mmm yyyy'),('Region','string',None),('Category','string',None),('Product','string',None),('Quantity','int64','#,##0'),('UnitPrice','decimal','"₹"#,##0.00'),('UnitCost','decimal','"₹"#,##0.00'),('Discount','double','0.0%'),('Month','string',None),('Revenue','decimal','"₹"#,##0.00'),('Cost','decimal','"₹"#,##0.00'),('Profit','decimal','"₹"#,##0.00')]
cols=[]
for n,typ,fmt in specs:
    col={'name':n,'dataType':typ,'sourceColumn':n,'summarizeBy':'none' if typ in ('string','dateTime') or n in ('UnitPrice','UnitCost','Discount') else 'sum','lineageTag':tag('column/'+n)}
    if fmt: col['formatString']=fmt
    cols.append(col)
measures=[{'name':n,'expression':expr,'formatString':fmt,'lineageTag':tag('measure/'+n)} for n,expr,fmt in measure_specs]
model={'name':modelname,'compatibilityLevel':1600,'model':{'culture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3','sourceQueryCulture':'en-US','dataAccessOptions':{'legacyRedirects':True,'returnErrorValuesAsNull':True},'tables':[{'name':'Sales','lineageTag':tag('table/Sales'),'columns':cols,'measures':measures,'partitions':[{'name':'Sales','mode':'import','source':{'type':'m','expression':m_query(embedded).splitlines()}}]}],'annotations':[{'name':'PBI_QueryOrder','value':'["Sales"]'},{'name':'__PBI_TimeIntelligenceEnabled','value':'0'}]}}
write(sm/'model.bim',model)
write(rpt/'definition.pbir',{'$schema':base+'item/report/definitionProperties/2.0.0/schema.json','version':'4.0','datasetReference':{'byPath':{'path':'../'+modelname+'.SemanticModel'}}})
definition=rpt/'definition'
write(definition/'version.json',{'$schema':schema('versionMetadata','1.0.0'),'version':'2.0.0'})
write(definition/'report.json',{'$schema':schema('report','3.0.0'),'themeCollection':{}})
page='ReportSection'+tag('page/Overview').replace('-','')[:20]
write(definition/'pages/pages.json',{'$schema':schema('pagesMetadata','1.0.0'),'pageOrder':[page],'activePageName':page})
pd=definition/'pages'/page
write(pd/'page.json',{'$schema':schema('page','2.0.0'),'name':page,'displayName':'Sales Performance and Profitability','displayOption':'FitToPage','height':720,'width':1280})
def projection(kind,n):
    return {'field':{kind:{'Expression':{'SourceRef':{'Entity':'Sales'}},'Property':n}},'queryRef':'Sales.'+n,'nativeQueryRef':n,'active':True}
def lit(s): return {'expr':{'Literal':{'Value':s}}}
def v(title,typ,x,y,w,h,roles,index,sort=None):
    vid=tag('visual/'+title).replace('-','')[:20]
    q={'queryState':{role:{'projections':[projection('Measure' if n in {m[0] for m in measure_specs} else 'Column',n) for n in names]} for role,names in roles.items()}}
    if sort: q['sortDefinition']={'sort':[{'field':projection('Measure' if sort[0] in {m[0] for m in measure_specs} else 'Column',sort[0])['field'],'direction':sort[1]}],'isDefaultSort':False}
    payload={'$schema':schema('visualContainer','2.0.0'),'name':vid,'position':{'x':x,'y':y,'z':index*1000,'width':w,'height':h,'tabOrder':index},'visual':{'visualType':typ,'query':q,'visualContainerObjects':{'title':[{'properties':{'show':lit('true'),'text':lit("'"+title+"'")}}]},'drillFilterOtherVisuals':True}}
    write(pd/'visuals'/vid/'visual.json',payload)
v('Region filter','slicer',16,12,404,108,{'Values':['Region']},0)
v('Product category filter','slicer',438,12,404,108,{'Values':['Category']},1)
v('Month filter','slicer',860,12,404,108,{'Values':['Month']},2)
for i,(title,measure) in enumerate([('Net sales (INR)','Total Revenue'),('Gross profit (INR)','Gross Profit'),('Gross margin','Gross Margin %'),('Unique orders','Total Orders')]):
    v(title,'card',16+314*i,135,300,108,{'Values':[measure]},i+3)
v('Monthly net sales and gross profit','lineChart',16,255,615,218,{'Category':['Month'],'Y':['Total Revenue','Gross Profit']},7,('Month','Ascending'))
v('Net sales and profit by region','clusteredBarChart',647,255,617,218,{'Category':['Region'],'Y':['Total Revenue','Gross Profit']},8,('Total Revenue','Descending'))
v('Net sales by category','clusteredBarChart',16,485,615,220,{'Category':['Category'],'Y':['Total Revenue']},9,('Total Revenue','Descending'))
v('Gross margin by region','clusteredBarChart',647,485,617,220,{'Category':['Region'],'Y':['Gross Margin %']},10,('Gross Margin %','Descending'))
(PBI/'Sales_Theme.json').write_text(json.dumps({'name':'Sales Performance','dataColors':['#186C73','#D3A14A','#506B82','#927461','#A5BBC2'],'background':'#F2F5F6','foreground':'#17343F','tableAccent':'#186C73'},indent=2)+'\n',encoding='utf-8')
(PBI/'.gitignore').write_text('**/.pbi/localSettings.json\n**/.pbi/cache.abf\n**/.pbi/unappliedChanges.json\n',encoding='utf-8')
print('PBIP created:',len(list(PBI.rglob('visual.json'))),'visuals; embedded raw bytes',len(raw),'compressed b64 bytes',len(encoded))

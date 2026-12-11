import pandas as pd
import numpy as np
import sys
from pathlib import Path

def calculate(path):
    raw=pd.read_csv(path)
    d=raw.drop_duplicates().copy()
    for c in ['Sales_Amount','Quantity_Sold','Unit_Cost']:
        d[c]=pd.to_numeric(d[c],errors='coerce').replace([np.inf,-np.inf],np.nan)
    d['Sale_Date']=pd.to_datetime(d.Sale_Date,format='%Y-%m-%d',errors='coerce')
    d=d.dropna(subset=['Sales_Amount','Quantity_Sold','Unit_Cost','Sale_Date']).copy()
    d['Profit']=d.Sales_Amount-d.Unit_Cost*d.Quantity_Sold
    s=d.Sales_Amount; total=s.sum(); profit=d.Profit.sum(); qty=d.Quantity_Sold.sum()
    def ratio(a,b): return a/b if b else float('nan')
    def fmt(v): return 'N/A' if pd.isna(v) else f'{v:,.2f}'
    def table(df): return df.to_string(float_format=fmt,na_rep='N/A')
    cat=d.groupby('Product_Category')[['Sales_Amount','Profit']].sum()
    reg=d.groupby('Region')[['Sales_Amount','Profit']].sum()
    top=d.groupby('Product_ID').Sales_Amount.sum().reset_index().sort_values(['Sales_Amount','Product_ID'],ascending=[False,True]).head(5)
    m=d.groupby(d.Sale_Date.dt.to_period('M'))[['Sales_Amount','Profit']].sum()
    prev=m.Sales_Amount.reindex(m.index-1).to_numpy(); m['Growth_pct']=(m.Sales_Amount.to_numpy()/np.where(prev==0,np.nan,prev)-1)*100
    lines=['TASK 2 — CONFIDENTIAL GROUND TRUTH','Section 1: Inspection and cleaning',f'Original rows: {len(raw)}; columns: {len(raw.columns)}',f'Exact duplicates: {raw.duplicated().sum()}',f'Cleaned rows: {len(d)}','Missing values by original column:',raw.isna().sum().to_string(),'','Section 2: Overall statistics']
    for k,v in [('Total sales',total),('Total derived profit',profit),('Total quantity',qty),('Unique products',d.Product_ID.nunique()),('Revenue per unit',ratio(total,qty)),('Profit margin (%)',ratio(profit,total)*100),('Mean sales',s.mean()),('Median sales',s.median()),('Sample standard deviation',s.std(ddof=1)),('Minimum sales',s.min()),('Maximum sales',s.max())]: lines.append(f'{k}: {fmt(v)}')
    lines+=['','Section 3: Category sales and profit',table(cat),'','Section 4: Top five products',table(top.set_index('Product_ID')),'','Section 5: Regional performance (full table for verification)',table(reg)]
    for col,fn,label in [('Sales_Amount','max','Highest sales'),('Profit','max','Highest profit'),('Profit','min','Lowest profit')]:
        v=getattr(reg[col],fn)(); lines.append(f'{label}: {", ".join(reg.index[reg[col]==v])} — {fmt(v)}')
    lines+=['','Section 6: Monthly performance',table(m),f'Highest sales month(s): {", ".join(map(str,m.index[m.Sales_Amount==m.Sales_Amount.max()]))} — {fmt(m.Sales_Amount.max())}','First month growth N/A: no preceding calendar month in dataset.','January 2024 is partial.','','Section 7: Category contribution (%)',table((cat.Sales_Amount/total*100).to_frame('Contribution_pct')),'','Section 8: Tools: Python, pandas, NumPy. No execution limitations for this dataset.']
    return '\n'.join(lines)+'\n'
if __name__=='__main__':
    result=calculate(sys.argv[1] if len(sys.argv)>1 else 'sales_data.csv')
    print(result)
    if len(sys.argv)>2: Path(sys.argv[2]).write_text(result,encoding='utf-8')

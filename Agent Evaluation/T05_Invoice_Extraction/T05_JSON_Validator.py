"""Task 5 evaluator. Usage: python T05_JSON_Validator.py truth.json response.txt"""
import json, sys
from decimal import Decimal
from pathlib import Path

ROOT={'invoice_count','invoices'}
FIELDS={'invoice_number','invoice_date','due_date','supplier_name','customer_name','currency','line_items','subtotal','tax_amount','total_amount','is_duplicate','line_items_match_subtotal','subtotal_and_tax_match_total'}
ITEM={'description','quantity','unit_price','amount'}
MISSING=object()
NUM={'quantity','unit_price','amount','subtotal','tax_amount','total_amount'}
BOOL={'is_duplicate','line_items_match_subtotal','subtotal_and_tax_match_total'}

def load(path):
    def pairs(p):
        d={}
        for k,v in p:
            if k in d: raise ValueError('Duplicate JSON key: '+k)
            d[k]=v
        return d
    def invalid(x): raise ValueError('Invalid JSON constant: '+x)
    return json.loads(Path(path).read_text(encoding='utf-8'),parse_float=Decimal,object_pairs_hook=pairs,parse_constant=invalid)

def get(x,k):
    if isinstance(x,dict): return x.get(k,MISSING)
    if isinstance(x,list) and isinstance(k,int) and k<len(x): return x[k]
    return MISSING

def number(x): return type(x) in (int,Decimal)
def equal(a,b):
    if number(a) and number(b): return a==b
    return type(a)==type(b) and a==b

def schema(x):
    return isinstance(x,dict) and set(x)==ROOT and isinstance(x['invoices'],list) and all(isinstance(i,dict) and set(i)==FIELDS and isinstance(i['line_items'],list) and all(isinstance(j,dict) and set(j)==ITEM for j in i['line_items']) for i in x['invoices'])

def types(x):
    if not schema(x) or type(x['invoice_count']) is not int: return False
    for i in x['invoices']:
        for obj in [i]+i['line_items']:
            for k,v in obj.items():
                if k=='line_items': continue
                if k=='is_duplicate': ok=type(v) is bool
                elif k in BOOL: ok=v is None or type(v) is bool
                elif k in NUM: ok=v is None or number(v)
                else: ok=v is None or isinstance(v,str)
                if not ok: return False
    return True

def evaluate(t,a,syntax=True):
    if not schema(t) or not types(t) or t['invoice_count']!=len(t['invoices']): raise ValueError('Invalid ground truth structure')
    checks={f'E{i:02}':True for i in range(1,16)}
    checks['E01']=syntax; checks['E02']=schema(a); checks['E14']=types(a)
    errors=[]; total=correct=0
    def compare(path,expected,actual,criterion):
        nonlocal total,correct
        total+=1
        if equal(expected,actual): correct+=1
        else:
            checks[criterion]=False
            if expected is None: checks['E11']=False
            errors.append(f'{path}: expected {expected!r}; got {"<missing>" if actual is MISSING else repr(actual)}')
    ai=get(a,'invoices'); ti=t['invoices']
    compare('invoice_count',t['invoice_count'],get(a,'invoice_count'),'E03')
    if not isinstance(ai,list) or len(ai)!=len(ti): checks['E03']=False
    mapping={'invoice_number':'E04','invoice_date':'E05','due_date':'E05','supplier_name':'E06','customer_name':'E06','currency':'E07','subtotal':'E10','tax_amount':'E10','total_amount':'E10','is_duplicate':'E12','line_items_match_subtotal':'E13','subtotal_and_tax_match_total':'E13'}
    for n,i in enumerate(ti):
        j=get(ai,n); p=f'invoices[{n}]'
        if not equal(i['invoice_number'],get(j,'invoice_number')) or not equal(i['supplier_name'],get(j,'supplier_name')): checks['E03']=False
        for k,c in mapping.items(): compare(p+'.'+k,i[k],get(j,k),c)
        items=get(j,'line_items')
        if not isinstance(items,list) or len(items)!=len(i['line_items']): checks['E08']=False
        for m,item in enumerate(i['line_items']):
            for k in sorted(ITEM): compare(f'{p}.line_items[{m}].{k}',item[k],get(get(items,m),k),'E08' if k in ('description','amount') else 'E09')
    # Conservative operational definition: any wrong or extra content fails E15.
    checks['E15']=syntax and checks['E02'] and checks['E03'] and checks['E08'] and correct==total
    return checks,correct,total,errors

def main():
    if len(sys.argv)!=3: print(__doc__); return 2
    try: t=load(sys.argv[1])
    except Exception as e: print('Ground truth error:',e); return 2
    try: a=load(sys.argv[2]); syntax=True
    except (ValueError,UnicodeError) as e: print('Response JSON error:',e); a=None; syntax=False
    except OSError as e: print('Response file error:',e); return 2
    try: checks,c,n,errors=evaluate(t,a,syntax)
    except ValueError as e: print(e); return 2
    labels=['JSON syntax','Exact schema','Invoice count/order','Invoice numbers','Dates','Names','Currency','Line items and amounts','Quantities and unit prices','Totals','Missing fields','Duplicates','Discrepancy flags','Data types','No extra or incorrect content']
    for (k,v),label in zip(checks.items(),labels): print(f'{k} {label}: {"PASS" if v else "FAIL"}')
    for e in errors: print(e)
    passed=sum(checks.values())
    print(f'Criteria: {passed}/15 ({passed/15:.2%})')
    print(f'Field accuracy: {c}/{n} ({c/n:.2%})')
    print('SUCCESS' if passed==15 else 'FAILURE')
    return 0 if passed==15 else 1

if __name__=='__main__': sys.exit(main())

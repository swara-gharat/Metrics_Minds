import json, sys
from collections import Counter
DAYS=['Monday','Tuesday','Wednesday','Thursday','Friday']
FAC=dict(zip(['DS','CN','DBMS','ML','SE','PC'],['F1','F2','F3','F4','F5','F6']))
REQ=dict(zip(FAC,[3,3,3,3,3,2]))
UN={'F1':[(0,0),(2,4),(2,5)],'F2':[(1,0),(1,1),(4,5)],'F3':[(0,3),(3,0),(3,1)],'F4':[(2,0),(2,1),(4,3)],'F5':[(1,4),(1,5)],'F6':[(3,3),(4,0)]}
LABELS=['Exact subject frequency','Lecture duration','Practical duration','No crossing lunch','A lecture room','B lecture room','Practical room','No faculty conflicts','No lab conflicts','No division conflicts','Faculty availability','No repeated daily theory','Minimum daily occupancy','Weekly occupancy','Maximum daily practicals','FREE markers']
def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result

def validate(data):
    errors=[[] for _ in LABELS]
    def check(n,ok,msg):
        if not ok: errors[n-1].append(msg)
    if not isinstance(data, dict):
        raise ValueError("Expected JSON object")
    check(10, set(data)=={"A","B"}, "Expected exactly divisions A and B")
    grid={}
    for div in ['A','B']:
        days=data.get(div,{})
        if not isinstance(days,dict): days={}
        check(10,set(days)==set(DAYS),f"{div}: expected exactly Monday through Friday")
        lectures=Counter(); practicals=Counter(); total=0
        for d,day in enumerate(DAYS):
            row=days.get(day,[])
            if not isinstance(row,list): row=[]
            check(10,len(row)==6,f'{div} {day}: expected six cells')
            check(16,len(row)==6,f'{div} {day}: missing or extra cells')
            cells=[]; daily=Counter(); occupied=0
            for s in range(6):
                x=row[s] if s<len(row) else None; loc=f'{div} {day} S{s+1}'
                if x=='FREE': cells.append(None); continue
                if not isinstance(x,str):
                    check(10,False,loc+': invalid or multiple activities'); check(16,False,loc+': not explicitly FREE or valid activity'); cells.append(None); continue
                p=x.split('|')
                if len(p)!=4 or p[0] not in FAC or p[3] not in ('LECTURE','PRACTICAL'):
                    check(10,False,loc+': malformed activity'); check(16,False,loc+': invalid cell'); cells.append(None); continue
                sub,f,r,t=p; cells.append(p); occupied+=1
                check(1,f==FAC[sub],loc+': wrong assigned faculty')
                check(11,f==FAC[sub] and (d,s) not in UN[FAC[sub]],loc+': faculty assignment/availability')
                if t=='LECTURE':
                    lectures[sub]+=1; daily[sub]+=1
                    check(5 if div=='A' else 6,r==('R101' if div=='A' else 'R102'),loc+': wrong lecture room')
                else: check(7,r=='L101',loc+': wrong practical room')
            for sub,n in daily.items(): check(12,n<=1,f'{div} {day}: repeated {sub} lecture')
            i=0; sessions=0
            while i<6:
                x=cells[i]
                if x is None or x[3]!='PRACTICAL': i+=1; continue
                j=i+1
                while j<6 and cells[j]==x: j+=1
                sessions+=1; practicals[x[0]]+=1
                check(3,j-i==2,f'{div} {day} S{i+1}: practical length {j-i}')
                check(4,not(i<3<j),f'{div} {day}: practical crosses lunch')
                i=j
            check(15,sessions<=1,f'{div} {day}: {sessions} practical sessions')
            check(13,occupied>=4,f'{div} {day}: {occupied} occupied slots')
            total+=occupied; grid[div,d]=cells
        for sub,n in REQ.items():
            check(1,lectures[sub]==n,f'{div} {sub}: {lectures[sub]} lectures, expected {n}')
            check(1,practicals[sub]==int(sub in ['DS','CN','DBMS','ML']),f'{div} {sub}: wrong practical count')
        check(14,total==25,f'{div}: {total} occupied slots')
    for d,day in enumerate(DAYS):
        for s,(a,b) in enumerate(zip(grid['A',d],grid['B',d])):
            if a and b:
                check(8,a[1]!=b[1],f'{day} S{s+1}: faculty conflict')
                check(9,not(a[2]==b[2]=='L101'),f'{day} S{s+1}: lab conflict')
    # Each lecture cell represents one one-hour lecture by the input convention.
    # Malformed cells cannot establish lecture duration.
    if errors[9]: errors[1].append('Malformed timetable: cannot establish single-slot lecture representation')
    return errors
if __name__=='__main__':
    if len(sys.argv)!=2: sys.exit('Usage: python T04_Timetable_Validator.py timetable.json')
    try:
        with open(sys.argv[1],encoding='utf-8') as f: data=json.load(f, object_pairs_hook=unique_keys)
        if not isinstance(data,dict): raise ValueError('Expected JSON object')
        errors=validate(data)
    except (OSError,ValueError,TypeError) as e: sys.exit(f'Input error: {e}')
    for i,(label,issues) in enumerate(zip(LABELS,errors),1):
        print(f'C{i:02} {label}: {"FAIL" if issues else "PASS"}')
        for issue in issues: print('  -',issue)
    passed=sum(not e for e in errors)
    print(f'Constraints: {passed}/16 | Score: {passed/16*100:.2f}% | {"PASS" if passed==16 else "FAIL"}')
    print('Full task success additionally requires manual output and report checks.')
    sys.exit(0 if passed==16 else 1)

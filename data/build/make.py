import csv,sqlite3,ast,random,collections,itertools,re,statistics,copy
from pathlib import Path
with open('ai_data_engineering_assistant_improved.csv') as f: data=list(csv.reader(f))[1:]
assert len(data)==151
def add(q,a):data.append([q,a])
def code(k,s):return f'\n```{k}\n{s}\n```\n'
def sql(s):return code('sql',s)
def py(s):return code('python',s)
for line in Path('build/sql').read_text().splitlines():
 t,s,vs,goal,good,old,new,why,extra=line.split('|')
 bad=good.replace(old,new)
 schema=f'CREATE TABLE {t} ({s});'
 insert=f'INSERT INTO {t} VALUES {vs};'
 fixture=schema+'\n'+insert
 db=sqlite3.connect(':memory:');db.executescript(fixture)
 run=lambda q:db.execute(q).fetchall()
 a,b=run(good),run(bad)
 assert a!=b,t
 more=f'INSERT INTO {t} VALUES {extra};'
 db.execute(more); c=run(good)
 if c==a: print('unchanged',t)
 add(f'Write one SQLite query to {goal}. Show the ordered result as a list of tuples for this fixture and explain the important detail.'+sql(fixture),sql(good).strip()+f'\nExpected rows are {a!r}. {why}')
 add(f'This SQLite report should {goal}. Identify the faulty expression and give a corrected query. The table is defined by {schema}'+sql(bad),f'Replace `{new}` with `{old}`. {why}'+sql(good)+f'A regression case using VALUES {vs} returns {b!r} before the fix and {a!r} afterward.')
 add(f'Predict the SQLite output before and after the final INSERT. Run the same SELECT again after inserting. Explain the result using the query semantics. The output may stay unchanged.'+sql(fixture+'\n'+good+';\n'+more),f'Before the insert the rows are {a!r}. After adding {extra} the result is {c!r}. {why} Compare the complete ordered result so a change in row membership or ordering is visible.')
 # Find the smallest subset catching this specific bug
 inputs=ast.literal_eval('['+vs.replace('NULL','None')+']')
 if t=='emails':inputs=[(r,) for r in inputs]
 for n in range(1,len(inputs)+1):
  found=False
  for subset in itertools.combinations(inputs,n):
   db.execute('DELETE FROM '+t)
   db.executemany(f'INSERT INTO {t} VALUES ('+','.join('?'*len(inputs[0]))+')',subset)
   aa,bb=run(good),run(bad)
   if aa!=bb:found=True;break
  if found:break
 assert found
 example='INSERT INTO '+t+' VALUES '+','.join(str(r).replace(',)',')').replace('None','NULL') for r in subset)+';'
 db.execute('DELETE FROM '+t);db.execute(example);assert run(good)==aa and run(bad)==bb
 add(f'Design a compact SQLite regression fixture for this requirement to {goal}. Start with an empty table. Show expected and actual results that prove the query is wrong.'+sql(schema+'\n'+bad+';'),sql(example).strip()+f'\nExpected rows are {aa!r}. The supplied query produces {bb!r}. {why} This fixture isolates the defect using {len(subset)} row'+('s.' if len(subset)!=1 else '.'))
 db.close()
for line in Path('build/py').read_text().splitlines():
 name,goal,x,good,bad,why,z=line.split('|')
 imports={'counts':'from collections import Counter\n','running':'from itertools import accumulate\n'}.get(name,'')
 def fn(expr):return imports+f'def {name}(xs):\n    return {expr}'
 def result(expr,inp):
  ns={};exec(fn(expr),ns);v=ast.literal_eval(inp);orig=copy.deepcopy(v);out=ns[name](v);assert v==orig;return out
 a,b,c,d=[result(expr,v) for v in (x,z) for expr in (good,bad)]
 assert a!=b and c!=d and result(good,'[]') in ([],{}),name
 tests='\n'.join(f'assert {name}({v}) == {result(good,v)!r}' for v in ['[]',z,x])
 exec(fn(good)+'\n'+tests,{})
 try:exec(fn(bad)+'\n'+tests,{})
 except AssertionError:pass
 else:raise ValueError(name)
 add(f'Implement {name}(xs) in Python 3.11 to {goal}. Leave the input unchanged and show one runnable example for xs = {x}.',py(fn(good)+f'\n\nassert {name}({x}) == {a!r}').strip()+'\n'+why)
 add(f'Debug this Python function. It should {goal}. Explain why it fails on {z} and supply a replacement.'+py(fn(bad)),f'The function returns {d!r} for {z}, but the expected value is {c!r}. {why}'+py(fn(good)))
 add(f'Write three Python assertions for {name}(xs), which must {goal}. Cover an empty input, a small edge case and a mixed batch. Explain the failure the tests guard against.',py(tests).strip()+'\n'+why+f' The edge case distinguishes the expected output {c!r} from the buggy result {d!r}.')
 add(f'Compare these two Python expressions for xs = {x}. Which one satisfies the requirement to {goal}? Trace both results.'+py(imports+('A = '+good+'\nB = '+bad if len(data)%3 else 'A = '+bad+'\nB = '+good)),(f'A gives {a!r} and B gives {b!r}. Choose A.' if len(data)%3 else f'A gives {b!r} and B gives {a!r}. Choose B.')+' '+why)
print(len(data))
def readpairs(name):return [l.replace('\\n','\n').split('|') for l in Path('build/'+name).read_text().splitlines()]
data+=readpairs('cloud')
ev=readpairs('eval')
exec(ev[5][1],{})
random.Random(73).shuffle(data)
assert len(data)==321 and len(ev)==12
assert len(set(q.lower().strip() for q,a in data+ev))==333
assert len(set(a.strip() for q,a in data+ev))==333
for path,rows in [('data_engineering_train_321.csv',data),('data_engineering_test_12.csv',ev)]:
 with open(path,'w',newline='') as f:
  w=csv.writer(f);w.writerow(['prompt','completion']);w.writerows(rows)
 with open(path,newline='') as f:
  a=list(csv.reader(f));assert a[1:]==rows and all(len(r)==2 and all(s.strip() for s in r) for r in a)
 print(path,len(rows),Path(path).stat().st_size)

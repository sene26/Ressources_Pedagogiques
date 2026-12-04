import re,glob,sys
files=sorted(glob.glob(sys.argv[1]+"/0[0-5]_*.sql"))
sql="\n".join(open(f).read() for f in files)
tables={}; uniques={}; fks=[]
for m in re.finditer(r"CREATE TABLE (\w+) \((.*?)\n\) ENGINE", sql, re.S):
    t,body=m.group(1),m.group(2)
    cols=[]; uniq=[]
    for line in body.split("\n"):
        line=line.strip().rstrip(",")
        if not line or line.startswith("--"): continue
        w=line.split()[0]
        if w in ("UNIQUE","KEY","CONSTRAINT","PRIMARY"):
            if w=="PRIMARY":
                mm=re.search(r"PRIMARY KEY \(([^)]*)\)",line); uniq.append(tuple(c.strip() for c in mm.group(1).split(",")))
            if w=="UNIQUE":
                mm=re.search(r"\(([^)]*)\)",line); uniq.append(tuple(c.strip() for c in mm.group(1).split(",")))
            fm=re.search(r"FOREIGN KEY \(([^)]*)\) REFERENCES (\w+) \(([^)]*)\)",line)
            if fm: fks.append((t,[c.strip() for c in fm.group(1).split(",")],fm.group(2),[c.strip() for c in fm.group(3).split(",")]))
            cm=re.search(r"CHECK \((.*)\)$",line)
            continue
        cols.append(w)
        if "PRIMARY KEY" in line: uniq.append((w,))
    tables[t]=cols; uniques[t]=uniq
for m in re.finditer(r"ALTER TABLE (\w+)(.*?);", sql, re.S):
    for fm in re.finditer(r"FOREIGN KEY \(([^)]*)\) REFERENCES (\w+) \(([^)]*)\)",m.group(2)):
        fks.append((m.group(1),[c.strip() for c in fm.group(1).split(",")],fm.group(2),[c.strip() for c in fm.group(3).split(",")]))
err=0
for t,c,rt,rc in fks:
    if rt not in tables: print("table inconnue",t,"->",rt); err+=1; continue
    for x in c:
        if x not in tables[t]: print("colonne locale absente",t,x); err+=1
    for x in rc:
        if x not in tables[rt]: print("colonne référencée absente",rt,x); err+=1
    if tuple(rc) not in uniques[rt] : print("référence non unique",t,c,"->",rt,rc); err+=1
# FK ordre de création
order=[m.group(1) for m in re.finditer(r"CREATE TABLE (\w+)",sql)]
for t,c,rt,rc in fks:
    pass
# colonnes CHECK / KEY existantes
for m in re.finditer(r"CREATE TABLE (\w+) \((.*?)\n\) ENGINE", sql, re.S):
    t=m.group(1)
    for km in re.finditer(r"(?:UNIQUE KEY|KEY) \w+ \(([^)]*)\)", m.group(2)):
        for x in km.group(1).split(","):
            if x.strip() not in tables[t]: print("index sur colonne absente",t,x); err+=1
# triggers/vues : colonnes citées table.col via alias simple non vérifié
names=[n for n in re.findall(r"CONSTRAINT (\w+)",sql)]
dups=set(n for n in names if names.count(n)>1)
if dups: print("noms de contraintes dupliqués",dups); err+=1
print(len(tables),"tables,",len(fks),"clés étrangères,",err,"erreur(s)")

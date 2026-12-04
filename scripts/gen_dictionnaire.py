import re,glob,sys
src=sys.argv[1]; out=sys.argv[2]
files=sorted(glob.glob(src+"/0[1-5]_*.sql"))
titles={"01":"Structures institutionnelles, référentiels, utilisateurs","02":"Gestion documentaire et workflow","03":"Évaluations et correction","04":"Gestion financière","05":"Intelligence artificielle, audit, outbox"}
L=["# 08 — Dictionnaire des données","","> Généré automatiquement à partir du modèle physique (`documentation/database/mpd/*.sql`) par `scripts/gen_dictionnaire.py` : il ne peut pas diverger du script SQL. Les contraintes CHECK, clés étrangères et index figurent dans le SQL.","> Colonnes communes non répétées : `id` (BIGINT UNSIGNED, clé primaire technique), `cree_le` / `modifie_le` (DATETIME(6), UTC).",""]
ntab=0;ncol=0
for f in files:
    k=f.split("/")[-1][:2]
    L.append(f"## {k} — {titles[k]}\n")
    sql=open(f).read()
    for m in re.finditer(r"CREATE TABLE (\w+) \((.*?)\n\) ENGINE=InnoDB(?: COMMENT='((?:[^']|'')*)')?;", sql, re.S):
        t,body,tc=m.group(1),m.group(2),(m.group(3) or "").replace("''","'")
        ntab+=1
        L.append(f"### `{t}`\n")
        if tc: L.append(tc+"\n")
        L.append("| Colonne | Type | Null | Défaut | Description |")
        L.append("|---|---|---|---|---|")
        for line in body.split("\n"):
            s=line.strip().rstrip(",")
            if not s or s.startswith("--"): continue
            w=s.split()[0]
            if w in ("UNIQUE","KEY","CONSTRAINT","PRIMARY"): continue
            if w in ("id","cree_le","modifie_le") and t not in ("role_permission",): continue
            mm=re.match(r"(\w+)\s+([A-Z]+(?:\([^)]*\))?(?: UNSIGNED)?)(.*)$",s)
            if not mm: continue
            col,typ,rest=mm.groups()
            nul="Non" if "NOT NULL" in rest or "PRIMARY KEY" in rest else "Oui"
            d=re.search(r"DEFAULT ('(?:[^']*)'|\S+)",rest); dv=d.group(1) if d else ""
            c=re.search(r"COMMENT '((?:[^']|'')*)'",rest); cv=c.group(1).replace("''","'") if c else ""
            cv=cv.replace("|","\\|")
            L.append(f"| `{col}` | {typ} | {nul} | {dv} | {cv} |"); ncol+=1
        L.append("")
L.append("## Tables prévues en V2 (exigences de priorité C)\n")
L.append("| Table | Exigence | Description |\n|---|---|---|")
L.append("| `abonnement` | F-93 | Formule (mensuel/annuel), type (individuel, famille, établissement), période, statut, transaction |")
L.append("| `abonnement_entree` | F-93 | Entrées du catalogue couvertes par un abonnement |")
L.append("| `code_promotionnel` | F-94 | Code, remise (taux ou montant), public éligible (boursiers, enseignants, partenaires), validité, quota |")
L.append("| `repartition_revenu` | F-98 | Parts auteur / établissement / plateforme (DECIMAL, somme = 100), relevé mensuel par auteur |")
L.append("| `recommandation`, `analyse_competence` | F-42, PM §7.4 | Produits de la couche IA, toujours liés à un `traitement_ia` |")
L.insert(4,f"> **{ntab} tables, {ncol} colonnes décrites.**\n")
open(out,"w").write("\n".join(L))
print(ntab,ncol)

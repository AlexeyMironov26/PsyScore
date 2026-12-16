# Эталонные реализации (gold). Чтобы добавить методику: новая запись в GOLD_SRC с функцией score(answers) -> dict.

GOLD_SRC = {}

GOLD_SRC['bass_darki'] = r'''
YES={1:[1,25,33,48,55,62,68],2:[2,18,34,42,56,63],3:[3,19,27,43,50,57,64,72],4:[4,12,20,23,36],
     5:[5,13,21,29,37,51,58],6:[6,14,22,30,38,45,52,59],7:[7,15,23,31,46,53,60,71,73],8:[8,16,24,32,40,47,54,61,67]}
NO={1:[9,17,41],2:[10,26,49],3:[11,35,69],5:[44],6:[65,70],7:[39,74,75]}
NAMES={1:"physical",2:"indirect",3:"irritation",4:"negativism",5:"resentment",6:"suspicion",7:"verbal",8:"guilt"}
def score(a):
    r={}
    for s,n in NAMES.items():
        r[n]=sum(1 for i in YES.get(s,[]) if a[i-1]==1)+sum(1 for i in NO.get(s,[]) if a[i-1]==0)
    r["aggression_index"]=r["physical"]+r["indirect"]+r["irritation"]+r["verbal"]
    r["hostility_index"]=r["resentment"]+r["suspicion"]
    x=r["aggression_index"]; r["aggression_level"]=-1 if x<17 else (1 if x>25 else 0)
    return r
'''

GOLD_SRC['balashova'] = r'''
DIRECT=[1,3,4,7,8,9,10,13,15,19]
REV=[2,5,6,11,12,14,16,17,18,20]
def score(a):
    ud=sum(a[i-1] for i in DIRECT)+sum(5-a[i-1] for i in REV)
    if ud<=50: lv=0
    elif ud<59: lv=1
    elif 60<=ud<=69: lv=2
    elif ud>70: lv=3
    else: lv=-1
    return {"ud":ud,"level":lv}
'''

GOLD_SRC['cesd'] = r'''
def score(a):
    t=sum(a)
    lv=0 if t<=17 else (1 if t<=26 else (2 if t<=30 else 3))
    return {"total":t,"level":lv}
'''

GOLD_SRC['davydov'] = r'''
CUT=[23,23,23,21,23,23,23,23,23,21,23]
REV={(1,6),(3,5),(3,6),(7,6),(9,5),(9,6),(10,6)}
def score(a):
    r={}; ex=0
    for s in range(1,12):
        t=0
        for p in range(1,7):
            v=a[(s-1)*6+p-1]
            t+=(6-v) if (s,p) in REV else v
        r[f"s{s}"]=t
        if t>CUT[s-1]: ex+=1
    r["n_exceeded"]=ex; r["risk"]=1 if ex>=4 else 0
    return r
'''

# --- Эталоны 7 новых методик (score(answers) — ровно один аргумент). kapustina (T3) намеренно НЕ включена.

GOLD_SRC['eysenck'] = r'''
E_YES=[1,3,8,10,13,17,22,25,27,39,44,46,49,53,56]; E_NO=[5,15,20,29,32,34,37,41,51]
N_YES=[2,4,7,11,14,16,19,21,23,26,28,31,33,35,38,40,43,45,47,50,52,55,57]
L_YES=[6,24,36]; L_NO=[12,18,30,42,48]
def score(a):
    return {"extraversion": sum(1 for i in E_YES if a[i-1]==1)+sum(1 for i in E_NO if a[i-1]==0),
            "neuroticism": sum(1 for i in N_YES if a[i-1]==1),
            "lie": sum(1 for i in L_YES if a[i-1]==1)+sum(1 for i in L_NO if a[i-1]==0)}
'''

GOLD_SRC['anxiety_rt_lt'] = r'''
REV={1,2,5,8,10,11,15,16,19,20,21,26,27,30,36,39}   # строки ключа 4-3-2-1; пункты 4 и 33 — прямые (буквально по таблице)
def _lv(s):
    return 4 if s>=70 else (3 if s>=60 else (2 if s>=40 else (1 if s>=30 else 0)))
def score(a):
    v=[(5-a[i-1]) if i in REV else a[i-1] for i in range(1,41)]
    rt=sum(v[:20]); lt=sum(v[20:])
    return {"rt_sum":rt,"lt_sum":lt,"rt":rt/20,"lt":lt/20,"rt_level":_lv(rt),"lt_level":_lv(lt)}
'''

GOLD_SRC['beck'] = r'''
def score(a):
    t=sum(a)
    if t<=10: lv=0
    elif t<=19: lv=-1
    elif t<=24: lv=1
    else: lv=2
    return {"total":t,"level":lv}
'''

GOLD_SRC['chertova_duzhina'] = r'''
def score(a):
    r={}
    for t in range(1,14):
        s=sum(a[t-1+13*k] for k in range(8))
        r["t%02d"%t]=s
        r["l%02d"%t]=2 if s>10 else (0 if s<-10 else 1)
    return r
'''

GOLD_SRC['bass_darki_v2'] = r'''
YES={1:[1,25,33,48,55,62,68],2:[2,10,18,34,42,56,63],3:[3,19,27,43,50,57,64,72],4:[4,12,20,28],5:[5,13,21,29,37,51,58],
     6:[6,14,22,30,38,45,52,59],7:[7,15,23,31,46,53,60,71,73],8:[8,16,24,32,40,47,54,61,67]}
NO={1:[9,17,41],2:[26,49],3:[11,35,69],4:[36],5:[44],6:[65,70],7:[39,66,74,75]}
NAMES={1:"physical",2:"indirect",3:"irritation",4:"negativism",5:"resentment",6:"suspicion",7:"verbal",8:"guilt"}
def score(a):
    r={}
    for s,n in NAMES.items():
        r[n]=sum(1 for i in YES.get(s,[]) if a[i-1]==1)+sum(1 for i in NO.get(s,[]) if a[i-1]==0)
    r["aggression_index"]=r["physical"]+r["indirect"]+r["verbal"]
    r["motivation_index"]=r["physical"]+r["irritation"]+r["verbal"]
    r["hostility_index"]=r["resentment"]+r["suspicion"]
    for k,(lo,hi) in (("aggression",(19,23)),("motivation",(19,23)),("hostility",(6,10))):
        x=r[k+"_index"]; r[k+"_level"]=-1 if x<lo else (1 if x>hi else 0)
    return r
'''

GOLD_SRC['rogers'] = r'''
ADA=[4,5,9,12,15,19,22,23,26,27,29,33,35,37,41,44,47,51,53,55,61,63,67,72,74,75,78,80,88,91,94,96,97,98]
ADB=[2,6,7,13,16,18,25,28,32,36,38,40,42,43,49,50,54,56,59,60,62,64,69,71,73,76,77,83,84,86,90,95,99,100]
SCALES=[("adapt_a",ADA,(68,136)),("adapt_b",ADB,(68,136)),
 ("lie",[8,34,45,48,81,82,89,92,101],(18,36)),
 ("self_a",[33,35,55,67,72,74,75,80,88,94,96],(22,42)),("self_b",[7,59,62,65,90,95,99],(14,28)),
 ("others_a",[9,14,22,26,53,97],(12,24)),("others_b",[2,10,21,28,40,60,76],(14,28)),
 ("emotion_a",[23,29,30,41,44,47,78],(14,28)),("emotion_b",[6,42,43,49,50,83,85],(14,28)),
 ("internal_a",[4,5,11,12,19,27,37,51,63,68,79,91,98],(26,52)),("internal_b",[25,36,52,57,70,71,73,77],(18,36)),
 ("dominance_a",[58,61,66],(6,12)),("dominance_b",[16,32,38,69,84,87],(12,24)),
 ("escapism",[17,18,54,64,86],(10,20))]
def _pct(n,d): return 100.0*n/d if d else 0.0
def score(a):
    r={}
    for k,items,(lo,hi) in SCALES:
        s=sum(a[i-1] for i in items); r[k]=s; r["lvl_"+k]=-1 if s<lo else (1 if s>hi else 0)
    r["idx_A"]=_pct(r["adapt_a"],r["adapt_a"]+r["adapt_b"])
    r["idx_S"]=_pct(r["self_a"],r["self_a"]+r["self_b"])
    r["idx_L"]=_pct(1.2*r["others_a"],1.2*r["others_a"]+r["others_b"])
    r["idx_E"]=_pct(r["emotion_a"],r["emotion_a"]+r["emotion_b"])
    r["idx_I"]=_pct(r["internal_a"],r["internal_a"]+1.4*r["internal_b"])
    r["idx_D"]=_pct(2*r["dominance_a"],2*r["dominance_a"]+r["dominance_b"])
    return r
'''

GOLD_SRC['mendelevich'] = r'''
N_D=[1,3,4,16,19,24,26,48,50,52,54,59,76,79,80,89,91,96,97,100,107,110,116]
N_R=[2,12,29,30,41,45,53,61,65,67,69,72,77,78,81,86,112,114]
A_D=[3,5,14,15,16,17,19,20,24,26,30,43,48,76,79,84,91,95,97,100,107,112,113,116]
A_R=[21,29,38,41,44,64,65,67,75,77,81]
F_D=[4,14,33,41,47,48,58,60,62,70,71,85,86,93,94,95,100,103,112,116]; F_R=[64]
C_D=[1,21,22,23,37,47,48,56,60,75,78,80,81,93,94,99,101,105,109,110,116]; C_R=[14]
def _s(a,d,r): return sum(a[i-1] for i in d)+sum(6-a[i-1] for i in r)
def _lv(x,t): return sum(1 for y in t if x>=y)
def score(a):
    n=_s(a,N_D,N_R); al=_s(a,A_D,A_R); f=_s(a,F_D,F_R); c=_s(a,C_D,C_R)
    return {"narco":n,"alcohol":al,"fanatic":f,"computer":c,
            "narco_level":_lv(n,(98,107,116)),"alcohol_level":_lv(al,(99,105,111)),
            "fanatic_level":_lv(f,(50,63,76)),"computer_level":_lv(c,(48,60,77))}
'''

GOLD = {}
for _k, _s in GOLD_SRC.items():
    _ns = {}
    exec(_s, _ns)
    GOLD[_k] = _ns['score']
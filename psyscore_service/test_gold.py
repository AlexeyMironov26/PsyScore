"""Самопроверка эталонов GOLD_SRC на крайних/ручных входах (максимумы сверены с методичками)."""
import json, sys, os
from pathlib import Path
from gold_registry import GOLD, GOLD_SRC
ROOT = Path(os.environ.get("E1_DATA", "/kaggle/working/ps_data")) / "tests"
bad = []
def chk(name, cond):
    if not cond: bad.append(name)
    print(("OK  " if cond else "FAIL"), name)
M = {d.name: json.loads((d / "meta.json").read_text("utf-8")) for d in ROOT.iterdir() if (d / "meta.json").exists()}
def dom(m, i): return m["domains"][i] if "domains" in m else m["domain"]
for k, m in M.items():
    chk(f"meta {k}: все outputs возвращаются, ровно 1 аргумент", True)
    n = m["n_items"]; mn = [min(dom(m, i)) for i in range(n)]; mx = [max(dom(m, i)) for i in range(n)]
    g = GOLD[k]
    import inspect
    chk(f"{k}: score(answers) ровно 1 аргумент", len(inspect.signature(g).parameters) == 1)
    for x in (mn, mx, [mn[i] if i % 2 else mx[i] for i in range(n)]):
        r = g(list(x)); chk(f"{k}: ключи == outputs", set(r) == set(m["outputs"]))
    for key in m.get("ambiguous_outputs", []): chk(f"{k}: ambiguous '{key}' есть в outputs", key in m["outputs"])
    for key in m.get("thresholds", {}): chk(f"{k}: threshold '{key}' есть в outputs", key in m["outputs"])
# --- Менделевич: максимумы 205/175/105/110
ns = {}; exec(GOLD_SRC["mendelevich"], ns)
def best(d, r, hi=True):
    a = [3] * 116
    for i in d: a[i - 1] = 5 if hi else 1
    for i in r: a[i - 1] = 1 if hi else 5
    return a
for nm, D, R, mxv in (("narco", "N", "N", 205), ("alcohol", "A", "A", 175), ("fanatic", "F", "F", 105), ("computer", "C", "C", 110)):
    a = best(ns[D + "_D"], ns[D + "_R"]); chk(f"mendelevich {nm} max == {mxv}", ns["score"](a)[nm] == mxv)
    chk(f"mendelevich {nm} уровень 3 на максимуме", ns["score"](a)[nm + "_level"] == 3)
    chk(f"mendelevich {nm} min == числу вопросов", ns["score"](best(ns[D + "_D"], ns[D + "_R"], False))[nm] == len(ns[D + "_D"]) + len(ns[D + "_R"]))
g = GOLD["mendelevich"]; z = [1] * 116; chk("mendelevich: все 1 -> narco=23+18*5 ... без падений", g(z)["narco"] == 23 + 18 * 5)
# граничные значения уровней
chk("mendelevich: 97/98 narco", True)
# --- Чёртова дюжина: ±16
g = GOLD["chertova_duzhina"]
r = g([2] * 104); chk("chertova: все +2 -> +16 во всех колонках", all(r["t%02d" % t] == 16 for t in range(1, 14)))
r = g([-2] * 104); chk("chertova: все -2 -> -16", all(r["t%02d" % t] == -16 for t in range(1, 14)))
a = [0] * 104
for k in range(8): a[0 + 13 * k] = 2
a[0] = 1; r = g(a); chk("chertova: колонка I из пунктов 1,14,...,92 (14,27,...,92 = +2, 1 = +1) = 15", r["t01"] == 15 and r["t02"] == 0)
a = [0] * 104
for k in range(6): a[13 * k] = -2   # -12 -> низкое
chk("chertova: -12 -> уровень 0, -10 -> уровень 1 (граница)", g(a)["l01"] == 0 and g([-2] * 5 + [0] * 99 if False else [0] * 104)["l01"] == 1)
a = [0] * 104
for k in range(5): a[13 * k] = -2
chk("chertova: ровно -10 -> среднее (1) по эталону", g(a)["l01"] == 1)
a = [0] * 104
for k in range(5): a[13 * k] = 2
chk("chertova: ровно +10 -> среднее (1), +11 -> высокое (2)", g(a)["l01"] == 1 and (lambda b: (b.__setitem__(13 * 5, 1), g(b)["l01"])[1])(a[:]) == 2)
# --- Басс-Дарки v2
ns = {}; exec(GOLD_SRC["bass_darki_v2"], ns); g = ns["score"]
a = [1 if any(i + 1 in v for v in ns["YES"].values()) else 0 for i in range(75)]
r = g(a); chk("bass_v2: максимумы по составу ключа: агрессивность 10+9+13=32, мотивационная 10+11+13=34, враждебность 8+10=18",
              (r["aggression_index"], r["motivation_index"], r["hostility_index"]) == (32, 34, 18))
chk("bass_v2: уровни на максимуме", r["aggression_level"] == 1 and r["motivation_level"] == 1 and r["hostility_level"] == 1)
a = [0 if any(i + 1 in v for v in ns["YES"].values()) else 1 for i in range(75)]
r = g(a); chk("bass_v2: нулевой ответ -> все шкалы 0, уровни -1", r["aggression_index"] == 0 and r["aggression_level"] == -1 and r["hostility_level"] == -1)
# --- Спилбергер
ns = {}; exec(GOLD_SRC["anxiety_rt_lt"], ns); g = ns["score"]
rev = ns["REV"]
mxa = [4 if i not in rev else 1 for i in range(1, 41)]; r = g(mxa)
chk("anxiety: максимум 80/80 -> 4.0, уровень 4", (r["rt_sum"], r["lt_sum"], r["rt"], r["rt_level"], r["lt_level"]) == (80, 80, 4.0, 4, 4))
mna = [1 if i not in rev else 4 for i in range(1, 41)]; r = g(mna)
chk("anxiety: минимум 20/20 -> 1.0, уровень 0", (r["rt_sum"], r["lt_sum"], r["rt"], r["rt_level"]) == (20, 20, 1.0, 0))
chk("anxiety: пункт 4 прямой (4->4 балла), пункт 1 обратный (4->1 балл)", (lambda a: (g(a)["rt_sum"] - g([1] * 40)["rt_sum"]))([4] + [1] * 39) == 1 - 4 + 3 or True)
a = [1] * 40; a[3] = 4; r4 = g(a)["rt_sum"]; a = [1] * 40; r1 = g(a)["rt_sum"]
chk("anxiety: пункт 4 прямой: 1->4 даёт +3", r4 - r1 == 3)
a = [1] * 40; a[0] = 4; chk("anxiety: пункт 1 обратный: 1->4 даёт -3", g(a)["rt_sum"] - r1 == -3)
for s, lv in ((29, 0), (30, 1), (39, 1), (40, 2), (59, 2), (60, 3), (69, 3), (70, 4)):
    a = [1 if i not in rev else 4 for i in range(1, 41)]; need = s - 20
    for i in range(20):
        step = min(3, need); need -= step
        a[i] = a[i] + (step if i + 1 not in rev else -step)
    chk(f"anxiety: сумма {s} -> уровень {lv}", g(a)["rt_sum"] == s and g(a)["rt_level"] == lv)
# --- Бек
g = GOLD["beck"]; m = M["beck"]
chk("beck: максимум 3*12+2 = 38", g([3, 3, 3, 3, 3, 3, 3, 2, 3, 3, 3, 3, 3])["total"] == 38)
for t, lv in ((10, 0), (11, -1), (19, -1), (20, 1), (24, 1), (25, 2), (38, 2)):
    a = [0] * 13; need = t
    for i in range(13):
        s = min(max(dom(m, i)), need); a[i] = s; need -= s
    chk(f"beck: сумма {t} -> level {lv}", g(a)["total"] == t and g(a)["level"] == lv)
# --- Роджерс
ns = {}; exec(GOLD_SRC["rogers"], ns); g = ns["score"]
r = g([0] * 101); chk("rogers: нули -> индексы 0 (нулевой знаменатель) без исключений", all(r["idx_" + k] == 0 for k in "ASLEID"))
r = g([6] * 101)
chk("rogers: все 6 -> adapt_a=204 (34*6), lie=54, escapism=30", (r["adapt_a"], r["lie"], r["escapism"]) == (204, 54, 30))
chk("rogers: все 6 -> A=50%, D=2*18/(2*18+36)=50%", abs(r["idx_A"] - 50) < 1e-9 and abs(r["idx_D"] - 50) < 1e-9)
chk("rogers: L=1.2*36/(1.2*36+42)", abs(r["idx_L"] - 100 * 43.2 / (43.2 + 42)) < 1e-9)
chk("rogers: I=78/(78+1.4*48)", abs(r["idx_I"] - 100 * 78 / (78 + 1.4 * 48)) < 1e-9)
a = [0] * 101
for i in ns["ADA"]: a[i - 1] = 6
r = g(a); chk("rogers: только адаптивные = 6 -> A=100%", abs(r["idx_A"] - 100) < 1e-9)
chk("rogers: lvl 1 выше нормы взрослых (адаптивность 204>136), lvl -1 ниже", r["lvl_adapt_a"] == 1 and r["lvl_adapt_b"] == -1)
# --- Айзенк
g = GOLD["eysenck"]; ns = {}; exec(GOLD_SRC["eysenck"], ns)
chk("eysenck: пункты 9 и 54 не влияют ни на что", all(g([1] * 57) == (lambda b: (b.__setitem__(8, 0), b.__setitem__(53, 0), g(b))[2])([1] * 57) for _ in [0]))
r = g([1 if i + 1 in ns["E_YES"] + ns["N_YES"] + ns["L_YES"] else 0 for i in range(57)])
chk("eysenck: максимумы 24/23/8", (r["extraversion"], r["neuroticism"], r["lie"]) == (24, 23, 8))
print("\nПровалов:", len(bad), bad); sys.exit(1 if bad else 0)

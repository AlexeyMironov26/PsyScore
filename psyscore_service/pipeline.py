"""PsyScore: пайплайн-минимум. Текст методики + конструктор формы (meta.json) -> N версий кода (Qwen3-14B)
-> автопроверки (песочница, случайные/экстремальные/одиночные входы, поиск расхождений между версиями, кластеризация по поведению,
один цикл исправления) -> HTML-отчёт для психолога (таблица влияния пунктов, 10 контрольных случаев, кнопки решения).
Эталон gold (если есть) используется ТОЛЬКО для оценки самого пайплайна (ложные принятия), а не для решения."""
import argparse, csv, datetime, hashlib, html, json, os, random, re, time
from collections import defaultdict
from pathlib import Path
from run_e1 import SYSTEM, COMMON, TASKS, build_msgs, run_code, extract_code, extract_code_ex, TRUNC_ERR, eq, dom, make_llm, load_tests, build_inputs
from gold_registry import GOLD_SRC

def norm(v):
    if isinstance(v, bool): return int(v)
    if isinstance(v, (int, float)): return round(float(v), 9)
    return str(v)

def valid(res, keys):
    return res is not None and all(r["ok"] and isinstance(r["r"], dict) and all(k in r["r"] for k in keys) for r in res)

def signature(res, keys):
    return hashlib.md5(repr([tuple(norm(r["r"][k]) for k in keys) for r in res]).encode()).hexdigest()

def diff(p, q):
    if not p["ok"] or not q["ok"]: return 0 if (not p["ok"] and not q["ok"]) else 1
    d = 0.0
    for k in set(p["r"]) | set(q["r"]):
        a, b = p["r"].get(k), q["r"].get(k)
        try: d += abs(float(a) - float(b))
        except Exception: d += 0 if a == b else 1
    return d

def evaluate(versions, X, keys, perr=None):
    out = {}
    for vid, code in versions.items():
        if not code: out[vid] = dict(res=None, err=(perr or {}).get(vid) or "нет кода", ok=False); continue
        res, err = run_code(code, X)
        out[vid] = dict(res=res, err=err, ok=valid(res, keys))
        if out[vid]["ok"]: out[vid]["sig"] = signature(res, keys)
    return out

def clusters(ev, order):
    cl = defaultdict(list)
    for vid in order:
        if ev[vid]["ok"]: cl[ev[vid]["sig"]].append(vid)
    return sorted(cl.values(), key=lambda c: (-len(c), order.index(c[0])))

def adversarial(m, ca, cb, X0, rnd, rounds=6, pop=300, keep=60):
    n = m["n_items"]; cur = rnd.sample(X0, min(keep, len(X0))); found = []
    for _ in range(rounds):
        cand = []
        for x in cur:
            for _ in range(pop // len(cur) + 1):
                y = x[:]
                for _ in range(rnd.choice([1, 1, 2, 3])):
                    i = rnd.randrange(n); y[i] = rnd.choice(dom(m, i))
                cand.append(y)
        ra, _ = run_code(ca, cand); rb, _ = run_code(cb, cand)
        if ra is None or rb is None: break
        sc = [(diff(p, q), y) for y, p, q in zip(cand, ra, rb)]
        found += [y for d, y in sc if d > 0]
        sc.sort(key=lambda t: -t[0]); cur = [y for _, y in sc[:keep]]
    seen, out = set(), []
    for y in found:
        if tuple(y) not in seen: seen.add(tuple(y)); out.append(y)
    return out[:200]

def ladder(m, rnd, paths=6):
    n = m["n_items"]; out = []
    for up in (True, False):
        for _ in range(paths):
            x = [min(dom(m, i)) if up else max(dom(m, i)) for i in range(n)]
            for i in rnd.sample(range(n), n):
                d = sorted(dom(m, i)); seq = d[1:] if up else d[::-1][1:]
                for v in seq:
                    x = x[:]; x[i] = v; out.append(x)
    return out

def sensitivity(m, code, keys):
    n = m["n_items"]; mn = [min(dom(m, i)) for i in range(n)]; mx = [max(dom(m, i)) for i in range(n)]
    X = [mn] + [mn[:i] + [mx[i]] + mn[i + 1:] for i in range(n)]
    res, _ = run_code(code, X)
    if not valid(res, keys): return None
    base = res[0]["r"]; tab = []
    for i in range(n):
        row = {}
        for k in keys:
            a, b = base[k], res[i + 1]["r"][k]
            if eq(a, b): continue
            try: row[k] = float(b) - float(a)
            except Exception: row[k] = f"→{b}"
        tab.append(row)
    return tab

def control_cases(m, X, res, keys, rnd, n=10):
    outs = [r["r"] for r in res]; distinct = {k: {norm(o[k]) for o in outs} for k in keys}
    cat = [k for k in keys if len(distinct[k]) <= 12]
    covered, chosen = set(), []
    for _ in range(n):
        best, bi = 0, None
        for i, o in enumerate(outs):
            if i in chosen: continue
            g = sum(1 for k in cat if (k, norm(o[k])) not in covered)
            if g > best: best, bi = g, i
        if bi is None: break
        chosen.append(bi); covered |= {(k, norm(outs[bi][k])) for k in cat}
    for i in rnd.sample(range(len(X)), len(X)):
        if len(chosen) >= n: break
        if i not in chosen: chosen.append(i)
    return chosen[:n]

def vec(x): return "".join(map(str, x)) if all(0 <= v < 10 for v in x) else ",".join(map(str, x))

def fmt(v):
    if isinstance(v, float) and v.is_integer(): return str(int(v))
    return f"{v:+g}" if isinstance(v, float) else str(v)

REPAIR = """
# Расхождение версий
Две версии кода дали разные результаты на одинаковых входах. Определи по тексту методики, какая версия права (или обе неправы), и выдай исправленный код.
{cases}
Версия X:
```python
{cx}
```
Версия Y:
```python
{cy}
```
Верни единственный финальный блок ```python с функцией `score` по прежнему контракту."""

def bug(src):
    for a, b in (("<=", "<"), ("<", "<="), (">=", ">"), (">", ">=")):
        if a in src: return src.replace(a, b, 1)
    return src

def llm(a, gen, m, msgs, tags):
    if a.backend == "mock":
        return ["```python\n" + (bug(GOLD_SRC[m["id"]]) if t == "bug" else GOLD_SRC[m["id"]]) + "\n```" for t in tags]
    return gen(msgs)

def process_test(m, gen, a, out):
    t0 = time.time(); rnd = random.Random(a.seed); keys = list(m["outputs"]); pks = a.versions.split(",")
    d = out / m["id"]; (d / "raw").mkdir(parents=True, exist_ok=True)
    perr = {}
    X = [x for _, x in build_inputs({**m, "gold": None}, a.n_random, a.seed)]
    seen = {tuple(x) for x in X}; X += [x for x in ladder(m, rnd, a.ladders) if tuple(x) not in seen and not seen.add(tuple(x))]
    resp = llm(a, gen, m, [build_msgs(m, pk, a.max_chars) for pk in pks], ["ok" if i < 2 else "bug" for i in range(len(pks))])
    codes = {}
    for pk, r in zip(pks, resp):
        (d / "raw" / f"v{pk}.txt").write_text(r, "utf-8")
        codes[f"v{pk}"], e = extract_code_ex(r)
        if e: perr[f"v{pk}"] = e
    order = list(codes)
    ev = evaluate(codes, X, keys, perr); cl = clusters(ev, order); info = dict(adv=0, repaired=False)
    def search(ev, cl, X):
        vs = [v for v in order if ev[v]["ok"]]; adv = []
        for i in range(len(vs)):
            for j in range(i + 1, len(vs)):
                adv += adversarial(m, codes[vs[i]], codes[vs[j]], X, rnd, rounds=4)
        seen = {tuple(x) for x in X}; adv = [x for x in adv if tuple(x) not in seen and not seen.add(tuple(x))]
        info["adv"] += len(adv)
        if adv:
            X = X + adv; ev = evaluate(codes, X, keys, perr); cl = clusters(ev, order)
        return ev, cl, X
    ev, cl, X = search(ev, cl, X)
    orig_ok = sum(1 for v in order if ev[v]["ok"])   # ДО починки
    def verdict(ev, cl):
        if orig_ok < 2: return "RED"   # починка по единственной выжившей версии не повышает статус
        if not cl or len(cl[0]) < 2: return "RED"
        if len(cl) == 1 and len(cl[0]) == len(order): return "GREEN"
        if len(cl) == 1 or len(cl[0]) > len(cl[1]): return "YELLOW"
        return "RED"
    vd = verdict(ev, cl); vd_before = vd
    if vd != "GREEN" and a.repair > 0 and len(cl) >= 1:
        ox = cl[0][0]; oy = cl[1][0] if len(cl) > 1 else next((v for v in order if not ev[v]["ok"]), None)
        cases = []
        if oy and ev[oy]["ok"]:
            for j, (p, q) in enumerate(zip(ev[ox]["res"], ev[oy]["res"])):
                if diff(p, q) > 0 and len(cases) < 4:
                    ks = [k for k in keys if norm(p["r"][k]) != norm(q["r"][k])]
                    cases.append(f"- answers={X[j]}: X -> " + str({k: p["r"][k] for k in ks}) + ", Y -> " + str({k: q["r"][k] for k in ks}))
        elif oy: cases.append(f"- версия Y не работает: {ev[oy]['err'] or 'ошибка в результатах'}")
        if oy and codes.get(oy):
            msgs = build_msgs(m, "A", a.max_chars); msgs[-1]["content"] += REPAIR.format(cases="\n".join(cases) or "(примеры не найдены)", cx=codes[ox], cy=codes[oy])
            rr = llm(a, gen, m, [msgs], ["ok"])[0]; (d / "raw" / "vR.txt").write_text(rr, "utf-8")
            codes["vR"], e = extract_code_ex(rr); order.append("vR"); info["repaired"] = True
            if e: perr["vR"] = e
            ev = evaluate(codes, X, keys, perr); cl = clusters(ev, order); vd = verdict(ev, cl)
    sel = cl[0][0] if cl else None; checks = []
    if sel:
        r2, _ = run_code(codes[sel], X)
        checks = [("Код выполняется без ошибок на всех входах", True), ("Результат содержит все ожидаемые ключи", True),
                  ("Детерминизм: повторный запуск даёт то же", r2 is not None and signature(r2, keys) == ev[sel]["sig"])]
    checks.append(("Нет обрезки ответов по лимиту токенов", not any(TRUNC_ERR in (e or "") for e in perr.values())))
    checks.append((f"Согласие версий: {' | '.join('+'.join(c) for c in cl) or 'нет рабочих версий'}", len(cl) == 1 and len(cl[0]) == len(order)))
    res = dict(test=m["id"], title=m["title"], verdict=vd, verdict_before_repair=vd_before, versions=order,
               clusters=cl, selected=sel, n_inputs=len(X), n_adversarial=info["adv"], repaired=info["repaired"], model=a.model,
               date=datetime.date.today().isoformat(), seconds=round(time.time() - t0), checks=checks,
               errors={v: (ev[v]["err"] or "некорректные результаты (исключения на входах или нет ожидаемых ключей)") for v in order if not ev[v]["ok"]},
               truncated=[v for v, e in perr.items() if TRUNC_ERR in (e or "")], orig_ok=orig_ok)
    (d / "versions").mkdir(parents=True, exist_ok=True)
    for v, c in codes.items():
        if c: (d / "versions" / f"{v}.py").write_text(c, "utf-8")
    if m.get("gold"):   # оценка самого пайплайна по эталону (не влияет на решение)
        XT = X + [x for _, x in build_inputs(m, a.n_random, a.seed + 1)]
        gold = [m["gold"](x) for x in XT]; evt = evaluate(codes, XT, keys); amb = set(m.get("ambiguous_outputs", []))
        def ok(v, skip=()):
            return evt[v]["ok"] and all(eq(r["r"][k], g[k]) for r, g in zip(evt[v]["res"], gold) for k in keys if k not in skip)
        res["gold_eval"] = dict(versions_correct={v: ok(v) for v in order}, versions_correct_unamb={v: ok(v, amb) for v in order},
                                selected_correct=bool(sel and ok(sel)), selected_correct_unamb=bool(sel and ok(sel, amb)))
        res["false_accept"] = bool(vd in ("GREEN", "YELLOW") and sel and not ok(sel, amb))
    tab = alt = selres = None
    if sel:
        tab = sensitivity(m, codes[sel], keys); alt = sensitivity(m, codes[cl[1][0]], keys) if len(cl) > 1 else None
        res["cases"] = control_cases(m, X, ev[sel]["res"], keys, rnd); selres = ev[sel]["res"]
    write_report(m, res, d, tab, alt, X, selres, keys, ev, cl, codes)   # отчёт всегда, даже при полном провале
    (d / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), "utf-8")
    return res

CSS = "body{font-family:system-ui,Arial;max-width:980px;margin:20px auto;padding:0 12px;color:#222}h2{margin-top:28px;border-bottom:1px solid #ccc}table{border-collapse:collapse;font-size:13px}td,th{border:1px solid #bbb;padding:3px 6px;text-align:center}.GREEN{background:#2e7d32}.YELLOW{background:#f9a825}.RED{background:#c62828}.badge{color:#fff;padding:3px 12px;border-radius:12px;font-weight:bold}.ok{color:#2e7d32}.bad{color:#c62828}.dif{background:#ffcdd2}code{background:#f2f2f2;padding:1px 4px;word-break:break-all}input{width:70px}button{padding:8px 14px;margin:4px;font-size:14px}textarea{width:100%;height:90px}"
LBL = {"GREEN": "версии согласуются", "YELLOW": "есть расхождения между версиями", "RED": "согласия версий нет"}

def write_report(m, res, d, tab, alt, X, sel_res, keys, ev, cl, codes):
    h = html.escape; o = [f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>"]
    o.append(f"<h1>{h(m['title'])}</h1><p><span class='badge {res['verdict']}'>{res['verdict']}: {LBL[res['verdict']]}</span> &nbsp; модель {h(res['model'])}, {res['date']}, входов проверено: {res['n_inputs']} (найдено расхождений-ловушек: {res['n_adversarial']})</p>")
    o.append("<p><b>Статус после принятия: «бета»</b>. Автопроверки не доказывают корректность: они показывают только согласие версий и отсутствие сбоев. Решение за вами.</p><h2>1. Автопроверки</h2><table>")
    o += [f"<tr><td style='text-align:left'>{h(c)}</td><td class='{'ok' if s else 'bad'}'>{'да' if s else 'нет'}</td></tr>" for c, s in res["checks"]]
    o.append("</table>")
    if res["errors"]:
        o.append("<h2>Ошибки версий</h2><table><tr><th>версия</th><th>причина</th></tr>" + "".join(f"<tr><td>{h(v)}</td><td style='text-align:left'>{h(str(e))}</td></tr>" for v, e in res["errors"].items()) + "</table><p>Полные сырые ответы модели (с &lt;think&gt; и пометками обрезки): <code>raw/&lt;версия&gt;.txt</code></p>")
    if len(cl) > 1:
        o.append("<h2>2. Где версии расходятся</h2><table><tr><th>Ответы</th><th>Ключ</th>" + "".join(f"<th>{'+'.join(c)}</th>" for c in cl[:3]) + "</tr>")
        shown = 0
        for j in range(len(X)):
            vals = [ev[c[0]]["res"][j]["r"] for c in cl[:3]]
            ks = [k for k in keys if len({norm(v[k]) for v in vals}) > 1]
            if ks and shown < 8:
                shown += 1
                for k in ks[:3]: o.append(f"<tr><td><code>{vec(X[j])}</code></td><td>{h(k)}</td>" + "".join(f"<td>{h(str(v[k]))}</td>" for v in vals) + "</tr>")
        o.append("</table>")
    if tab:
        o.append("<h2>3. Как пункты влияют на результат (таблица для сверки с методикой)</h2><p>Показано изменение выхода при переводе пункта с минимального ответа на максимальный (остальные минимальны). Красная ячейка — версия из другого кластера считает иначе.</p>")
        ks = [k for k in keys if any(k in r for r in tab)]
        o.append("<table><tr><th>пункт</th>" + "".join(f"<th>{h(k)}</th>" for k in ks) + "</tr>")
        for i, r in enumerate(tab):
            o.append(f"<tr><td>{i + 1}</td>" + "".join(f"<td class='{'dif' if alt and alt[i].get(k) != r.get(k) else ''}'>{fmt(r[k]) if k in r else ''}</td>" for k in ks) + "</tr>")
        o.append("</table>")
    if res.get("cases"): o.append("<h2>4. Контрольные случаи (подобраны системой): посчитайте вручную по методике и введите</h2><table><tr><th>№</th><th>Ответы по пунктам</th>" + "".join(f"<th>{h(k)}<br>система / ваш</th>" for k in keys) + "</tr>")
    for n, j in enumerate(res.get("cases", []), 1):
        r = sel_res[j]["r"]; o.append(f"<tr><td>{n}</td><td><code>{vec(X[j])}</code></td>")
        for k in keys: o.append(f"<td>{h(str(r[k]))} / <input data-exp='{h(str(r[k]))}' oninput=\"this.style.background=(this.value.trim()==this.dataset.exp)?'#c8e6c9':'#ffcdd2'\"></td>")
        o.append("</tr>")
    o.append("</table>" if res.get("cases") else "")
    o.append("<h2>5. Решение</h2><button onclick=\"d('accept_beta')\">Принять в бета-режим (беру риск)</button><button onclick=\"d('regenerate')\">Перегенерировать</button><button onclick=\"d('reject')\">Отклонить</button>")
    o.append(f"<p>Скопируйте решение и передайте администратору (в ноутбуке: <code>decide('{m['id']}', ...)</code>).</p><textarea id='t' readonly></textarea><script>function d(x){{document.getElementById('t').value=JSON.stringify({{test:'{m['id']}',decision:x,version:{json.dumps(res['selected'])},date:new Date().toISOString()}})}}</script></body></html>")
    (d / "report.html").write_text("".join(o), "utf-8")

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="vllm", choices=["vllm", "hf", "openai", "mock"])
    ap.add_argument("--api-base", default="http://localhost:11434/v1"); ap.add_argument("--api-key", default="ollama")
    ap.add_argument("--model", default="Qwen/Qwen3-14B-AWQ"); ap.add_argument("--quant", default="awq")
    ap.add_argument("--tests", default=""); ap.add_argument("--versions", default="D,B,C")
    ap.add_argument("--repair", type=int, default=1); ap.add_argument("--think", action="store_true")
    ap.add_argument("--n-random", type=int, default=300); ap.add_argument("--ladders", type=int, default=6); ap.add_argument("--temp", type=float, default=0.6)
    ap.add_argument("--max-len", type=int, default=None, help="по умолчанию 24576, при --think 32768"); ap.add_argument("--max-new", type=int, default=None, help="по умолчанию 6000, при --think 11000")
    ap.add_argument("--max-chars", type=int, default=36000); ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default="ps_out")
    a = ap.parse_args(argv)
    if a.max_len is None: a.max_len = 32768 if a.think else 24576
    if a.max_new is None: a.max_new = 11000 if a.think else 6000
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    tests = load_tests([t for t in a.tests.split(",") if t]); gen = None if a.backend == "mock" else make_llm(a); rows = []
    for m in tests:
        r = process_test(m, gen, a, out); g = r.get("gold_eval", {})
        print(f"{m['id']:14} {r['verdict']:7} (до исправления: {r['verdict_before_repair']:7}) кластеры={r['clusters']} эталон: версии={g.get('versions_correct')} ложное принятие={r.get('false_accept')} {r['seconds']} с", flush=True)
        rows.append(dict(test=m["id"], verdict=r["verdict"], verdict_before=r["verdict_before_repair"], clusters=str(r["clusters"]), selected=r["selected"],
                         n_inputs=r["n_inputs"], n_adv=r["n_adversarial"], selected_correct=g.get("selected_correct", ""), selected_correct_unamb=g.get("selected_correct_unamb", ""),
                         false_accept=r.get("false_accept", ""), versions_correct=json.dumps(g.get("versions_correct", "")),
                         errors=json.dumps(r["errors"], ensure_ascii=False)))
    if rows:
        with open(out / "summary.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("Отчёты:", out, "(<тест>/report.html)")

if __name__ == "__main__":
    main()
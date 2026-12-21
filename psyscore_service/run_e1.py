"""E-1: базовая корректность формализации методик локальной LLM.
Для каждой методики: промпт (текст + инструкция) -> LLM -> код score(answers) -> прогон в песочнице на
случайных / экстремальных / одиночных / граничных входах -> сравнение с эталоном gold.py.
Возобновляемый: готовые генерации лежат в OUT/gens и повторно не считаются."""
import argparse, csv, importlib.util, json, os, random, re, subprocess, sys, tempfile, time
import urllib.request, urllib.error
from pathlib import Path
ROOT = Path(os.environ.get("E1_DATA", "/kaggle/working/ps_data"))
from gold_registry import GOLD, GOLD_SRC

SYSTEM = "Ты инженер, который переводит текстовые методики психологических тестов в точный исполняемый код на Python. Точность важнее краткости."
COMMON = """# Методика
{text}

# Задание
Формализуй методику в Python-функцию `score(answers)`.

Контракт:
- `answers` — список длины {n}; `answers[i-1]` — ответ на пункт №i.
- Кодирование ответов: {enc}
- Функция возвращает dict ровно с такими ключами (значения — числа):
{outs}
- Только стандартная библиотека; без ввода-вывода, сети и файлов; функция чистая и детерминированная.
- Если в тексте методики есть противоречие, пробел или неоднозначность, выбери самое буквальное прочтение текста и оставь рядом комментарий `# AMBIGUITY: ...`.
- Не задавай уточняющих вопросов.
"""
TASKS = {
 "A": "Сгенерируй код, который считает баллы. В ответе один блок ```python с функцией `score` и ничего лишнего.",
 "B": "Сначала словами опиши алгоритм подсчёта: для каждой шкалы перечисли номера пунктов, ключ или направление, формулу, затем пороги интерпретации. Потом напиши код. Финальный блок ```python единственный и содержит `score`.",
 "C": "Сначала напиши 5–8 контрольных примеров (вход -> ожидаемый результат), вычисленных вручную по тексту методики, в блоке ```text. Затем напиши код, который эти примеры проходит. Финальный блок ```python единственный и содержит `score`.",
 "D": """Работай по шагам.
1) Составь таблицу: для каждого выходного ключа — номера пунктов, прямой или обратный ключ, перекодировка (например, 6−x), вес.
2) Проверь: каждый пункт из текста учтён там, где указано; пункты, входящие в несколько шкал, учтены в каждой; обратные пункты перевёрнуты именно по диапазону значений из кодирования ответов.
3) Выпиши пороги интерпретации и проверь границы (включительно или нет) и зазоры между интервалами.
4) Напиши код. Финальный блок ```python единственный и содержит `score`; константы-ключи вынеси в словари вверху.""",
}

def load_tests(ids):
    out = []
    for d in sorted((ROOT / "tests").iterdir()):
        if not d.is_dir() or (ids and d.name not in ids): continue
        mp = d / "meta.json"
        if not mp.exists():
            print(f"[пропуск] {d.name}: нет meta.json"); continue
        m = json.loads(mp.read_text("utf-8")); m["id"] = d.name
        m["text"] = (d / "text.txt").read_text("utf-8")
        m["gold"] = GOLD.get(d.name)
        out.append(m)
    return out

def dom(m, i):
    return m["domains"][i] if "domains" in m else m["domain"]

# ---------- входы
def build_inputs(m, n_random, seed):
    rnd = random.Random(seed); n = m["n_items"]; g = m["gold"]
    mn = [min(dom(m, i)) for i in range(n)]; mx = [max(dom(m, i)) for i in range(n)]
    ins = []
    for _ in range(n_random): ins.append(("random", [rnd.choice(dom(m, i)) for i in range(n)]))
    ins += [("extreme", mn[:]), ("extreme", mx[:]),
            ("extreme", [mn[i] if i % 2 == 0 else mx[i] for i in range(n)]),
            ("extreme", [mx[i] if i % 2 == 0 else mn[i] for i in range(n)])]
    for i in range(n):
        x = mn[:]; x[i] = mx[i]; ins.append(("flip", x))
        y = mx[:]; y[i] = mn[i]; ins.append(("flip", y))
    if g and m.get("thresholds"):
        for key, ths in m["thresholds"].items():
            for t in ths:
                for d in (-1, 0, 1):
                    ins.append(("boundary", climb(m, g, key, t + d, rnd)))
    seen, out = set(), []
    for grp, x in ins:
        k = tuple(x)
        if k not in seen: seen.add(k); out.append((grp, x))
    return out

def climb(m, g, key, target, rnd, steps=4000):
    n = m["n_items"]; x = [rnd.choice(dom(m, i)) for i in range(n)]
    cur = abs(g(x)[key] - target)
    for _ in range(steps):
        if cur == 0: break
        i = rnd.randrange(n); y = x[:]; y[i] = rnd.choice(dom(m, i))
        d = abs(g(y)[key] - target)
        if d <= cur: x, cur = y, d
    return x

# ---------- песочница
RUNNER = """import sys, json, importlib.util
try:
    import resource; resource.setrlimit(resource.RLIMIT_AS, (2*1024**3, 2*1024**3))
except Exception: pass
sp = importlib.util.spec_from_file_location("cand", "cand.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
res = []
for x in json.load(open("inputs.json")):
    try: res.append({"ok": True, "r": m.score(list(x))})
    except Exception as e: res.append({"ok": False, "e": repr(e)[:200]})
print(json.dumps(res, default=str))
"""
def run_code(code, inputs, timeout=60):
    with tempfile.TemporaryDirectory() as d:
        Path(d, "cand.py").write_text(code, "utf-8"); Path(d, "runner.py").write_text(RUNNER)
        Path(d, "inputs.json").write_text(json.dumps(inputs))
        try:
            p = subprocess.run([sys.executable, "-I", "runner.py"], cwd=d, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return None, "timeout"
        if p.returncode != 0: return None, (p.stderr.strip().splitlines() or ["error"])[-1][:300]
        try: return json.loads(p.stdout.strip().splitlines()[-1]), None
        except Exception: return None, "bad_output"

TRUNC_MARK = "[ALARM: TRUNCATED"
TRUNC_ERR = "обрезано по лимиту токенов"

def strip_think(t):
    t = re.sub(r"<think>.*?</think>", "", t, flags=re.S)
    if "</think>" in t and "<think>" not in t: t = t.split("</think>", 1)[1]
    return t

def finalize(text, ntok, hit_limit):
    """Сырой ответ модели (с <think>) + явный маркер обрезки, если упёрлись в лимит или <think> не закрыт."""
    unclosed = text.count("<think>") > text.count("</think>")
    if hit_limit or unclosed:
        why = "finish_reason=length" if hit_limit else "незакрытый <think>"
        print(f"[ALARM: TRUNCATED] {why}, сгенерировано токенов: {ntok}", flush=True)
        text += f"\n{TRUNC_MARK} tokens={ntok} reason={why}]"
    return text

def extract_code_ex(resp):
    """-> (код|None, причина|None). Обрезанный ответ НЕ даёт кода: ранний промежуточный пример не подхватывается."""
    if resp.lstrip().startswith("[LLM ERROR"): return None, resp.strip()[:300]
    if TRUNC_MARK in resp: return None, TRUNC_ERR
    if resp.count("<think>") > resp.count("</think>"): return None, TRUNC_ERR + " (незакрытый <think>)"
    body = strip_think(resp)
    if body.count("```") % 2: return None, TRUNC_ERR + " (незакрытый блок кода)"
    blocks, lang, cur = [], None, []
    for line in body.splitlines():
        s = line.strip()
        if lang is None:
            if s.startswith("```"): lang = s[3:].strip().lower(); cur = []
        elif s == "```":
            blocks.append((lang, ("\n".join(cur) + "\n") if cur else "")); lang = None
        else:
            cur.append(line)
    if lang is not None: return None, TRUNC_ERR + " (незакрытый блок кода)"
    cand = [b for lg, b in blocks if lg in ("", "python", "py") and "def score" in b]
    if not cand: cand = [b for _, b in blocks if "def score" in b]
    return (cand[-1], None) if cand else (None, "в ответе нет блока кода с def score")

def extract_code(resp):
    return extract_code_ex(resp)[0]

def eq(a, b):
    try: return abs(float(a) - float(b)) < 1e-9
    except Exception: return a == b

# ---------- LLM
def _openai_call(a, msgs):
    body = {"model": a.model, "messages": msgs, "temperature": a.temp, "top_p": 0.95, "max_tokens": a.max_new}
    req = urllib.request.Request(a.api_base.rstrip("/") + "/chat/completions", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json", "Authorization": "Bearer " + (a.api_key or "none")})
    try:
        with urllib.request.urlopen(req, timeout=getattr(a, "timeout", 1800)) as r: d = json.loads(r.read())
    except Exception as e:
        print(f"[LLM ERROR] {e!r}", flush=True); return f"[LLM ERROR: {e!r}]"
    ch = d["choices"][0]; msg = ch.get("message") or {}; txt = msg.get("content") or ""
    rs = msg.get("reasoning") or msg.get("reasoning_content")
    if rs: txt = f"<think>{rs}</think>" + txt
    n = (d.get("usage") or {}).get("completion_tokens", 0)
    return finalize(txt, n, ch.get("finish_reason") == "length")

def make_llm(a):
    think = getattr(a, "think", False)
    if a.backend == "mock": return None
    if a.backend == "openai":
        def gen(msgs): return [_openai_call(a, m) for m in msgs]
        return gen
    if a.backend == "vllm":
        from vllm import LLM, SamplingParams
        import torch
        kw = dict(model=a.model, dtype="half", tensor_parallel_size=max(1, torch.cuda.device_count()),
                  max_model_len=a.max_len, gpu_memory_utilization=0.90, enforce_eager=True)
        if a.quant: kw["quantization"] = a.quant
        llm = LLM(**kw); tok = llm.get_tokenizer()
        sp = SamplingParams(temperature=a.temp, top_p=0.95, max_tokens=a.max_new)
        def gen(msgs):
            ps = [tok.apply_chat_template(m, tokenize=False, add_generation_prompt=True, enable_thinking=think) for m in msgs]
            res = []
            for o in llm.generate(ps, sp):
                c = o.outputs[0]
                res.append(finalize(c.text, len(c.token_ids), c.finish_reason == "length"))
            return res
        return gen
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(a.model)
    kw = dict(device_map="auto", torch_dtype=torch.float16)
    if a.quant == "bnb4":
        from transformers import BitsAndBytesConfig
        kw["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_compute_dtype=torch.float16, bnb_4bit_quant_type="nf4")
    model = AutoModelForCausalLM.from_pretrained(a.model, **kw)
    eos = model.generation_config.eos_token_id
    eos = set(eos if isinstance(eos, (list, tuple)) else [eos])
    def gen(msgs):
        res = []
        for m in msgs:
            prompt = tok.apply_chat_template(m, tokenize=False, add_generation_prompt=True, enable_thinking=think)
            enc = tok([prompt], return_tensors="pt").to(model.device)
            out = model.generate(**enc, max_new_tokens=a.max_new, do_sample=True, temperature=a.temp, top_p=0.95)
            new = out[0][enc["input_ids"].shape[-1]:]
            hit = len(new) >= a.max_new and int(new[-1]) not in eos
            res.append(finalize(tok.decode(new, skip_special_tokens=True), len(new), hit))
        return res
    return gen

def build_msgs(m, pk, max_chars):
    text = m["text"]
    if len(text) > max_chars: text = text[:max_chars] + "\n[... текст обрезан ...]"
    outs = "\n".join(f"  - `{k}`: {v}" for k, v in m["outputs"].items())
    body = COMMON.format(text=text, n=m["n_items"], enc=m["encoding"], outs=outs) + "\n" + TASKS[pk]
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": body}]

# ---------- основной ход
def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="vllm", choices=["vllm", "hf", "openai", "mock"])
    ap.add_argument("--api-base", default="http://localhost:11434/v1")
    ap.add_argument("--api-key", default="ollama")
    ap.add_argument("--model", default="Qwen/Qwen3-8B")
    ap.add_argument("--quant", default=None, help="vllm: awq/gptq; hf: bnb4")
    ap.add_argument("--tests", default="", help="через запятую; по умолчанию все настроенные")
    ap.add_argument("--prompts", default="A,B,C,D")
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--n-random", type=int, default=300)
    ap.add_argument("--temp", type=float, default=0.7)
    ap.add_argument("--max-len", type=int, default=24576)
    ap.add_argument("--max-new", type=int, default=3500)
    ap.add_argument("--max-chars", type=int, default=36000)
    ap.add_argument("--chunk", type=int, default=16)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default="e1_out")
    ap.add_argument("--eval-only", action="store_true")
    a = ap.parse_args(argv)
    out = Path(a.out); (out / "gens").mkdir(parents=True, exist_ok=True)
    tests = load_tests([t for t in a.tests.split(",") if t]); pks = a.prompts.split(",")
    todo = [(m, pk, k) for m in tests for pk in pks for k in range(a.k)
            if not (out / "gens" / f"{m['id']}__{pk}__{k}.json").exists()]
    if todo and not a.eval_only:
        gen = make_llm(a)
        for i in range(0, len(todo), a.chunk):
            part = todo[i:i + a.chunk]; t0 = time.time()
            if a.backend == "mock":
                resp = ["```python\n" + GOLD_SRC[m["id"]] + "\n```" for m, _, _ in part]
            else:
                resp = gen([build_msgs(m, pk, a.max_chars) for m, pk, _ in part])
            for (m, pk, k), r in zip(part, resp):
                (out / "gens" / f"{m['id']}__{pk}__{k}.json").write_text(json.dumps({"response": r, "model": a.model}, ensure_ascii=False))
            print(f"сгенерировано {min(i + a.chunk, len(todo))}/{len(todo)}  ({time.time() - t0:.0f} с)", flush=True)
    rows = []
    for m in tests:
        ins = build_inputs(m, a.n_random, a.seed); X = [x for _, x in ins]; groups = [g for g, _ in ins]
        gold_out = [m["gold"](x) for x in X] if m["gold"] else None
        amb = set(m.get("ambiguous_outputs", [])); keys = list(m["outputs"])
        for pk in pks:
            per_sample = []
            for k in range(a.k):
                f = out / "gens" / f"{m['id']}__{pk}__{k}.json"
                if not f.exists(): continue
                resp = json.loads(f.read_text("utf-8"))["response"]; code, cerr = extract_code_ex(resp)
                row = dict(test=m["id"], prompt=pk, sample=k, has_code=bool(code), crashed="", exact_all="", exact_unamb="",
                           frac_inputs="", missing_keys="", ambiguity_comments=len(re.findall(r"AMBIGUITY", strip_think(resp))), n_inputs=len(X))
                if code:
                    res, err = run_code(code, X)
                    if res is None: row["crashed"] = err
                    else:
                        per_sample.append(res)
                        row["crashed"] = sum(1 for r in res if not r["ok"])
                        if gold_out:
                            okin, okun, miss = 0, 0, set()
                            bygrp = {}
                            for gi, r, go in zip(groups, res, gold_out):
                                good = good_un = False
                                if r["ok"] and isinstance(r["r"], dict):
                                    miss |= {kk for kk in keys if kk not in r["r"]}
                                    good = all(kk in r["r"] and eq(r["r"][kk], go[kk]) for kk in keys)
                                    good_un = all(kk in r["r"] and eq(r["r"][kk], go[kk]) for kk in keys if kk not in amb)
                                okin += good; okun += good_un; bygrp.setdefault(gi, []).append(good)
                            row["exact_all"] = int(okin == len(X)); row["exact_unamb"] = int(okun == len(X))
                            row["frac_inputs"] = round(okin / len(X), 4); row["missing_keys"] = ",".join(sorted(miss))
                            for gi, v in bygrp.items(): row["acc_" + gi] = round(sum(v) / len(v), 4)
                if not code: row["crashed"] = cerr
                rows.append(row)
            if len(per_sample) > 1 and not m["gold"]:
                ag = sum(1 for j in range(len(X)) if len({json.dumps(s[j], sort_keys=True) for s in per_sample if s[j]["ok"]}) == 1) / len(X)
                rows.append(dict(test=m["id"], prompt=pk, sample="consensus", frac_inputs=round(ag, 4)))
    cols = sorted({c for r in rows for c in r}, key=lambda c: (c not in ("test", "prompt", "sample"), c))
    with open(out / "results.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(rows)
    # сводка
    print("\n=== Сводка (по методике и промпту) ===")
    print(f"{'test':18}{'prompt':7}{'n':3}{'exact_all':10}{'exact_unamb':12}{'frac_inputs':12}{'crash/no-code'}")
    summ = {}
    for r in rows:
        if r["sample"] == "consensus": continue
        summ.setdefault((r["test"], r["prompt"]), []).append(r)
    for (t, p), rs in summ.items():
        def avg(c):
            v = [x[c] for x in rs if x.get(c) not in ("", None)]; return f"{sum(v) / len(v):.2f}" if v else "-"
        bad = sum(1 for x in rs if not x["has_code"] or x["crashed"] not in ("", 0))
        print(f"{t:18}{p:7}{len(rs):<3}{avg('exact_all'):10}{avg('exact_unamb'):12}{avg('frac_inputs'):12}{bad}")
    print(f"\nОбщая таблица: {out / 'results.csv'}")

if __name__ == "__main__":
    main()
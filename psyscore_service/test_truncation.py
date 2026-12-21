"""Проверка алярма обрезки: extract_code_ex на искусственных ответах + сквозной прогон pipeline с обрезанными ответами -> RED + отчёт."""
import json, os, sys, tempfile, argparse
from pathlib import Path
from run_e1 import extract_code_ex, finalize, TRUNC_ERR, TRUNC_MARK
CODE = "def score(a):\n    return {'total': sum(a)}\n"
def ok(n, c):
    print(("OK   " if c else "FAIL ") + n)
    if not c: sys.exit(1)
good = f"рассуждение\n```python\n{CODE}```"
ok("нормальный ответ -> код", extract_code_ex(good) == (CODE, None))
ok("закрытый <think> + код -> код", extract_code_ex(f"<think>мысли ```python\ndef score(a): return 0\n```</think>\n{good}")[0] == CODE)
early = "Пример:\n```python\n" + CODE + "```\nА теперь окончательный вариант:\n```python\ndef score(a):\n    return {'total': "
c, e = extract_code_ex(early); ok("незакрытый итоговый блок: ранний пример НЕ подхватывается", c is None and TRUNC_ERR in e)
c, e = extract_code_ex(f"<think>долго думаю ```python\n{CODE}```"); ok("незакрытый <think>: ошибка обрезки, код из размышлений не берётся", c is None and TRUNC_ERR in e)
c, e = extract_code_ex(good + f"\n{TRUNC_MARK} tokens=6000 reason=finish_reason=length]"); ok("маркер обрезки от бэкенда -> ошибка, даже если блок кода закрыт", c is None and TRUNC_ERR in e)
t = finalize("<think>ещё думаю", 777, False); ok("finalize: незакрытый <think> ставит маркер", TRUNC_MARK in t and "tokens=777" in t)
t = finalize(good, 6000, True); ok("finalize: finish_reason=length ставит маркер", TRUNC_MARK in t)
t = finalize(good, 100, False); ok("finalize: нормальный ответ без маркера", TRUNC_MARK not in t)
ok("LLM ERROR не маскируется под код", extract_code_ex("[LLM ERROR: timeout]")[0] is None)
# --- сквозной: все версии обрезаны -> RED, отчёт и raw на месте
import pipeline
m = dict(id="trunc_demo", title="Демо", n_items=5, domain=[0, 1, 2], encoding="0-2", outputs={"total": "сумма"}, text="Сумма всех ответов. " * 20, gold=None)
a = argparse.Namespace(backend="fake", model="fake", versions="D,B,C", repair=1, n_random=20, ladders=2, seed=0, max_chars=36000, think=False)
def gen_all_cut(msgs): return [finalize("```python\n" + CODE + "```\nнет, лучше так:\n```python\ndef score(a):\n    return {'total': ", 6000, True) for _ in msgs]
out = Path(tempfile.mkdtemp()); r = pipeline.process_test(m, gen_all_cut, a, out)
ok("все версии обрезаны -> RED", r["verdict"] == "RED" and r["selected"] is None)
ok("errors содержит 'обрезано по лимиту токенов' для всех версий", all(TRUNC_ERR in v for v in r["errors"].values()) and len(r["errors"]) >= 3)
ok("report.html создан при полном провале и показывает причину", "обрезано по лимиту" in (out / "trunc_demo/report.html").read_text("utf-8"))
ok("raw/<версия>.txt содержит маркер обрезки", TRUNC_MARK in (out / "trunc_demo/raw/vD.txt").read_text("utf-8"))
# --- вердикт: 1 рабочая версия + починка не должна давать YELLOW
calls = {"n": 0}
def gen_one_ok(msgs):
    res = []
    for _ in msgs:
        calls["n"] += 1
        res.append(f"```python\n{CODE}```" if calls["n"] == 1 or len(msgs) == 1 else finalize("```python\ndef sc", 6000, True))
    return res
calls["n"] = 0; r = pipeline.process_test(m, gen_one_ok, a, Path(tempfile.mkdtemp()))
ok(f"1 рабочая версия из 3 + vR совпал -> RED, а не YELLOW (orig_ok={r['orig_ok']}, repaired={r['repaired']}, вердикт={r['verdict']})", r["verdict"] == "RED" and r["orig_ok"] == 1)
print("\nTRUNCATION TESTS: всё прошло")

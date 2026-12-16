"""Smoke-тест сервиса без LLM: PS_BACKEND=mock, TestClient. Запуск: python smoke_test.py"""
import os, sys, io, json, tempfile, time
tmp = tempfile.mkdtemp(); os.environ.update(PS_BACKEND="mock", PS_OUT=tmp + "/out", PS_REGISTRY=tmp + "/reg", PS_N_RANDOM="40")
from fastapi.testclient import TestClient
import service
c = TestClient(service.app)
def ok(name, cond, extra=""):
    print(("OK   " if cond else "FAIL ") + name, extra if not cond else ""); 
    if not cond: sys.exit(1)
ok("/health", c.get("/health").json()["status"] == "ok")
# --- /parse
import docx
d = docx.Document(); d.add_paragraph("Тест. Сумма баллов по пунктам 1-3. " * 10)
t = d.add_table(rows=2, cols=2); t.cell(0, 0).text = "Шкала"; t.cell(0, 1).text = "Пункты"; t.cell(1, 0).text = "A"; t.cell(1, 1).text = "6\n8-170"
b = io.BytesIO(); d.save(b)
r = c.post("/parse", files={"file": ("m.docx", b.getvalue())}).json()
ok("/parse docx: таблица в markdown, число не разорвано", r["ok"] and "| Шкала | Пункты |" in r["text"] and "68-170" in r["text"], r)
r = c.post("/parse", files={"file": ("old.doc", b"xx")}).json(); ok("/parse .doc: дружелюбная подсказка", not r["ok"] and ".docx" in r["warnings"][0])
r = c.post("/parse", files={"file": ("big.pdf", b"%PDF-broken")}).json(); ok("/parse битый pdf: не падает", not r["ok"])
# --- /generate на методике cesd (mock подставляет эталон)
meta = json.load(open(os.path.join(os.environ.get("E1_DATA", "ps_data"), "tests/cesd/meta.json"), encoding="utf-8")) if os.path.exists(os.path.join(os.environ.get("E1_DATA", "ps_data"), "tests/cesd/meta.json")) else dict(
    title="CES-D", n_items=20, domain=[0, 1, 2, 3], encoding="цифра 0-3", outputs={"total": "сумма", "level": "уровень 0-3"})
req = dict(test_id="cesd", title=meta["title"], n_items=meta["n_items"], domain=meta["domain"], encoding=meta["encoding"], outputs=meta["outputs"],
           text="CES-D. Сумма баллов по 20 пунктам; уровни: до 17 норма, 18-26 лёгкая, 27-30 средняя, 31+ тяжёлая. " * 3)
ok("/generate: 422 при плохом id", c.post("/generate", json=dict(req, test_id="X!")).status_code == 422)
ok("/generate: 422 при domain+domains", c.post("/generate", json=dict(req, domains=[[0, 1]] * 20)).status_code == 422)
r = c.post("/generate", json=req); ok("/generate 202", r.status_code == 202, r.text); jid = r.json()["job_id"]
for _ in range(120):
    j = c.get(f"/jobs/{jid}").json()
    if j["status"] in ("done", "failed"): break
    time.sleep(1)
ok("/jobs: done + вердикт", j["status"] == "done" and j["result"]["verdict"] in ("GREEN", "YELLOW"), j)
rep = c.get("/reports/cesd"); ok("/reports: html", rep.status_code == 200 and "<html" in rep.text)
ok("/score до утверждения: 404", c.post("/score/cesd", json={"answers": [0] * 20}).status_code == 404)
ok("/decide: 422 на мусор", c.post("/decide/cesd", json={"decision": "zzz"}).status_code == 422)
r = c.post("/decide/cesd", json={"decision": "accept_beta"}); ok("/decide accept_beta", r.status_code == 200 and r.json()["status"] == "beta", r.text)
# --- /score
r = c.post("/score/cesd", json={"answers": [3] * 20}); ok("/score max", r.status_code == 200 and r.json()["result"]["total"] == 60, r.text)
t0 = time.perf_counter(); [c.post("/score/cesd", json={"answers": [1] * 20}) for _ in range(200)]; dt = (time.perf_counter() - t0) / 200 * 1000
ok(f"/score: {dt:.1f} мс на запрос (TestClient, 200 запросов подряд)", dt < 50)
ok("/score: 422 на длину", c.post("/score/cesd", json={"answers": [1] * 5}).status_code == 422)
ok("/score: 422 вне домена", c.post("/score/cesd", json={"answers": [9] * 20}).status_code == 422)
# --- защита: опасный код в реестре не исполняется
open(service.REG / "evil.py", "w").write("import os\ndef score(a):\n    return {'x': 1}\n"); json.dump(dict(n_items=1, domain=[0, 1], outputs={"x": ""}), open(service.REG / "evil.meta.json", "w"))
r = c.post("/score/evil", json={"answers": [1]}); ok("/score evil: запрещённый импорт блокируется (500)", r.status_code == 500 and "безопасн" in r.text, r.text)
ok("/rollback", c.post("/rollback/cesd").status_code == 200 and c.post("/score/cesd", json={"answers": [0] * 20}).status_code == 404)
ok("/decide regenerate", c.post("/decide/cesd", json={"decision": "regenerate"}).status_code == 200)
print("\nSMOKE: всё прошло")

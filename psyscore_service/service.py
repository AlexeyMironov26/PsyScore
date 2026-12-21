"""PsyScore service: тонкая FastAPI-обвязка над pipeline.py (Kaggle-версия пайплайна не меняется).
Тома: /data/ps_out (результаты генерации), /data/ps_registry (утверждённые методики)."""
import ast, datetime, hashlib, json, os, re, shutil, threading, time, types, uuid
from pathlib import Path
from typing import Any, List, Optional
from fastapi import BackgroundTasks, FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel, Field
from parser import parse_document, MAX_CHARS

OUT = Path(os.environ.get("PS_OUT", "/data/ps_out")); REG = Path(os.environ.get("PS_REGISTRY", "/data/ps_registry"))
CFG = dict(backend=os.environ.get("PS_BACKEND", "openai"), model=os.environ.get("PS_MODEL", "qwen3:14b"),
           api_base=os.environ.get("PS_API_BASE", "http://ollama:11434/v1"), api_key=os.environ.get("PS_API_KEY", "ollama"),
           think=os.environ.get("PS_THINK", "0") == "1", n_random=int(os.environ.get("PS_N_RANDOM", "300")),
           versions=os.environ.get("PS_VERSIONS", "D,B,C"), timeout=int(os.environ.get("PS_LLM_TIMEOUT", "1800")))
OUT.mkdir(parents=True, exist_ok=True); REG.mkdir(parents=True, exist_ok=True); (OUT / "_jobs").mkdir(exist_ok=True)
app = FastAPI(title="PsyScore service", version="1.0")
LLM_LOCK = threading.Lock()          # одновременно идёт одна генерация: Ollama не перегружаем
JOBS: dict = {}
ID_RE = re.compile(r"^[a-z0-9][a-z0-9_\-]{2,63}$")

def _tid(t):
    if not ID_RE.match(t or ""): raise HTTPException(422, "test_id: 3–64 символа, a-z 0-9 _ -")
    return t

# ---------------------------------------------------------------- модели
class GenerateReq(BaseModel):
    test_id: Optional[str] = None
    title: str
    n_items: int = Field(ge=1, le=500)
    domain: Optional[List[int]] = None
    domains: Optional[List[List[int]]] = None
    encoding: str
    outputs: dict
    ambiguous_outputs: List[str] = []
    text: str
    versions: Optional[str] = None
class DecideReq(BaseModel):
    decision: str
    force: bool = False
class ScoreReq(BaseModel):
    answers: List[float]

def _meta_from(req: GenerateReq, tid):
    if bool(req.domain) == bool(req.domains): raise HTTPException(422, "нужно ровно одно из полей domain / domains")
    if req.domains and len(req.domains) != req.n_items: raise HTTPException(422, "len(domains) != n_items")
    if not req.outputs or not all(isinstance(k, str) and k.isidentifier() for k in req.outputs): raise HTTPException(422, "outputs: непустой словарь {ключ: описание}")
    if len(req.text) > MAX_CHARS: raise HTTPException(422, f"text длиннее {MAX_CHARS} символов")
    if len(req.text.strip()) < 50: raise HTTPException(422, "text слишком короткий")
    m = dict(id=tid, title=req.title, n_items=req.n_items, encoding=req.encoding, outputs=req.outputs,
             ambiguous_outputs=req.ambiguous_outputs, text=req.text, gold=None)
    if req.domain: m["domain"] = req.domain
    else: m["domains"] = req.domains
    return m

# ---------------------------------------------------------------- генерация
def _args(versions=None):
    import argparse
    a = argparse.Namespace(backend=CFG["backend"], model=CFG["model"], quant=None, api_base=CFG["api_base"], api_key=CFG["api_key"],
                           think=CFG["think"], versions=versions or CFG["versions"], repair=1, n_random=CFG["n_random"], ladders=6,
                           temp=0.6, max_len=32768 if CFG["think"] else 24576, max_new=11000 if CFG["think"] else 6000,
                           max_chars=36000, seed=0, timeout=CFG["timeout"])
    return a

def _save_job(j):
    JOBS[j["job_id"]] = j; (OUT / "_jobs" / f"{j['job_id']}.json").write_text(json.dumps(j, ensure_ascii=False, indent=1), "utf-8")

def _run_job(job_id, m, versions):
    j = JOBS[job_id]
    try:
        with LLM_LOCK:
            j["status"] = "running"; j["started"] = time.time(); _save_job(j)
            import pipeline, run_e1
            a = _args(versions); gen = run_e1.make_llm(a)
            if gen and not a.think:       # Qwen3: мягкий выключатель размышлений, чтобы не тратить лимит токенов
                g0 = gen
                def gen(msgs): return g0([ms[:-1] + [{**ms[-1], "content": ms[-1]["content"] + "\n/no_think"}] for ms in msgs])
            r = pipeline.process_test(m, gen, a, OUT)
        j["result"] = dict(verdict=r["verdict"], verdict_before_repair=r["verdict_before_repair"], selected=r["selected"], versions=r["versions"],
                           clusters=r["clusters"], checks=[[c, bool(s)] for c, s in r["checks"]], errors=r["errors"], truncated=r.get("truncated", []),
                           n_inputs=r["n_inputs"], n_adversarial=r["n_adversarial"], seconds=r["seconds"], model=r["model"],
                           report_url=f"/reports/{m['id']}")
        j["status"] = "done"
    except Exception as e:
        j["status"] = "failed"; j["error"] = f"{type(e).__name__}: {e}"[:500]
    j["finished"] = time.time(); _save_job(j)

def _start(m, versions, bg: BackgroundTasks):
    tid = m["id"]; d = OUT / tid; d.mkdir(parents=True, exist_ok=True)
    (d / "request.json").write_text(json.dumps(dict(m, versions=versions), ensure_ascii=False, indent=1), "utf-8")
    job_id = uuid.uuid4().hex[:12]
    _save_job(dict(job_id=job_id, test_id=tid, status="queued", created=time.time()))
    bg.add_task(_run_job, job_id, m, versions)
    return job_id

@app.get("/health")
def health():
    return dict(status="ok", backend=CFG["backend"], model=CFG["model"], registry_tests=len(list(REG.glob("*.py"))), jobs_active=sum(1 for j in JOBS.values() if j["status"] in ("queued", "running")))

@app.post("/parse")
async def parse(file: UploadFile = File(...)):
    data = await file.read()
    if len(data) > 15 * 1024 * 1024: raise HTTPException(413, "файл больше 15 МБ")
    return parse_document(file.filename, data)

@app.post("/generate", status_code=202)
def generate(req: GenerateReq, bg: BackgroundTasks):
    tid = _tid(req.test_id or "t_" + uuid.uuid4().hex[:8]); m = _meta_from(req, tid)
    return dict(job_id=_start(m, req.versions, bg), test_id=tid, status="queued")

@app.get("/jobs/{job_id}")
def job(job_id: str):
    j = JOBS.get(job_id)
    if j is None:
        f = OUT / "_jobs" / f"{re.sub(r'[^a-f0-9]', '', job_id)}.json"
        if not f.exists(): raise HTTPException(404, "job не найден")
        j = json.loads(f.read_text("utf-8"))
        if j["status"] in ("queued", "running"): j["status"] = "failed"; j["error"] = "сервис перезапускался во время генерации"
    return j

@app.get("/reports/{test_id}", response_class=HTMLResponse)
def report(test_id: str):
    f = OUT / _tid(test_id) / "report.html"
    if not f.exists(): raise HTTPException(404, "отчёта нет")
    return FileResponse(f, media_type="text/html; charset=utf-8")

@app.post("/decide/{test_id}")
def decide(test_id: str, req: DecideReq, bg: BackgroundTasks):
    tid = _tid(test_id); d = OUT / tid
    if req.decision not in ("accept_beta", "reject", "regenerate"): raise HTTPException(422, "decision: accept_beta | reject | regenerate")
    if not (d / "request.json").exists(): raise HTTPException(404, "тест не найден")
    if req.decision == "regenerate":
        m = json.loads((d / "request.json").read_text("utf-8")); v = m.pop("versions", None); m["gold"] = None
        return dict(job_id=_start(m, v, bg), test_id=tid, status="queued")
    if not (d / "result.json").exists(): raise HTTPException(409, "генерация ещё не завершена")
    r = json.loads((d / "result.json").read_text("utf-8")); meta = json.loads((d / "request.json").read_text("utf-8"))
    rec = dict(test=tid, decision=req.decision, status="beta" if req.decision == "accept_beta" else req.decision, version=r["selected"],
               verdict=r["verdict"], model=r["model"], date=datetime.datetime.now().isoformat(timespec="seconds"),
               text_sha256=hashlib.sha256(meta["text"].encode()).hexdigest())
    if req.decision == "accept_beta":
        if not r["selected"]: raise HTTPException(409, "нет рабочей версии кода — принимать нечего")
        if r["verdict"] == "RED" and not req.force: raise HTTPException(409, "вердикт RED: принять можно только с force=true (на риск психолога)")
        rec["forced"] = bool(req.force and r["verdict"] == "RED")
        shutil.copy(d / "versions" / f"{r['selected']}.py", REG / f"{tid}.py")
        (REG / f"{tid}.meta.json").write_text(json.dumps({k: meta[k] for k in ("title", "n_items", "encoding", "outputs") if k in meta} | ({"domain": meta["domain"]} if "domain" in meta else {"domains": meta["domains"]}), ensure_ascii=False, indent=1), "utf-8")
        _CACHE.pop(tid, None)
    (REG / f"{tid}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), "utf-8") if req.decision == "accept_beta" else (d / "decision.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), "utf-8")
    return rec

@app.post("/rollback/{test_id}")
def rollback(test_id: str):
    tid = _tid(test_id); found = False
    for ext in ("py", "json", "meta.json"):
        f = REG / f"{tid}.{ext}"
        if f.exists(): f.unlink(); found = True
    _CACHE.pop(tid, None)
    if not found: raise HTTPException(404, "в реестре такой методики нет")
    return dict(test_id=tid, status="rolled_back")

# ---------------------------------------------------------------- быстрый подсчёт
ALLOWED_IMPORTS = {"math", "statistics", "itertools", "functools", "collections", "typing", "operator", "fractions", "decimal"}
BAD_NAMES = {"open", "exec", "eval", "compile", "__import__", "input", "globals", "locals", "vars", "getattr", "setattr", "delattr", "breakpoint", "exit", "quit", "memoryview"}
SAFE_BUILTINS = {k: __builtins__[k] if isinstance(__builtins__, dict) else getattr(__builtins__, k) for k in
                 "abs all any bool dict divmod enumerate filter float frozenset int isinstance len list map max min pow range reversed round set sorted str sum tuple zip ValueError TypeError KeyError IndexError ZeroDivisionError Exception".split()}

def _check_ast(src):
    tree = ast.parse(src)
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.name.split(".")[0] not in ALLOWED_IMPORTS: raise ValueError(f"импорт {a.name} запрещён")
        elif isinstance(n, ast.ImportFrom):
            if (n.module or "").split(".")[0] not in ALLOWED_IMPORTS: raise ValueError(f"импорт {n.module} запрещён")
        elif isinstance(n, ast.Name) and n.id in BAD_NAMES: raise ValueError(f"имя {n.id} запрещено")
        elif isinstance(n, ast.Attribute) and n.attr.startswith("__"): raise ValueError("доступ к dunder-атрибутам запрещён")

_CACHE: dict = {}
def _load(tid):
    f = REG / f"{tid}.py"; mf = REG / f"{tid}.meta.json"
    if not f.exists() or not mf.exists(): raise HTTPException(404, "утверждённой методики нет в реестре")
    key = (f.stat().st_mtime_ns, mf.stat().st_mtime_ns); c = _CACHE.get(tid)
    if c and c[0] == key: return c[1], c[2]
    src = f.read_text("utf-8"); meta = json.loads(mf.read_text("utf-8"))
    try: _check_ast(src)
    except (ValueError, SyntaxError) as e: raise HTTPException(500, f"код методики не прошёл проверку безопасности: {e}")
    ns = {"__builtins__": dict(SAFE_BUILTINS, __import__=__import__)}   # __import__ нужен только для разрешённых import (проверены AST)
    exec(compile(src, f"{tid}.py", "exec"), ns); fn = ns["score"]; _CACHE[tid] = (key, fn, meta)
    return fn, meta

@app.post("/score/{test_id}")
def score(test_id: str, req: ScoreReq):
    tid = _tid(test_id); fn, meta = _load(tid); n = meta["n_items"]
    if len(req.answers) != n: raise HTTPException(422, f"ожидается {n} ответов, получено {len(req.answers)}")
    ans = []
    for i, v in enumerate(req.answers):
        dm = meta["domains"][i] if "domains" in meta else meta["domain"]
        if v not in dm: raise HTTPException(422, f"ответ №{i + 1}={v} вне допустимых значений {dm}")
        ans.append(int(v))
    try: res = fn(ans)
    except Exception as e: raise HTTPException(500, f"ошибка подсчёта: {type(e).__name__}")
    if not isinstance(res, dict) or not all(k in res for k in meta["outputs"]): raise HTTPException(500, "утверждённый код вернул неполный результат")
    return dict(test_id=tid, result={k: res[k] for k in meta["outputs"]})

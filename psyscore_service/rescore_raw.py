import argparse, csv, json, os
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--raw-dir", required=True, help="путь к распакованной папке ps_out")
ap.add_argument("--data", required=True, help="путь к папке ps_data")
ap.add_argument("--out", default="ps_out_rescore", help="куда сохранить обновлённую таблицу")
a = ap.parse_args()

os.environ["E1_DATA"] = a.data
import pipeline, run_e1

raw_root = Path(a.raw_dir)
out = Path(a.out)
out.mkdir(parents=True, exist_ok=True)
rows = []

for m in run_e1.load_tests([]):
    rdir = raw_root / m["id"] / "raw"
    if not rdir.exists():
        print(f"[пропуск] {m['id']}: нет папки {rdir}")
        continue
    pa = argparse.Namespace(
        backend="replay", model="Qwen/Qwen3-14B-AWQ", versions="D,B,C",
        repair=1, think=True, n_random=300, ladders=6, temp=0.6,
        max_len=32768, max_new=11000, max_chars=36000, seed=0,
    )
    call = {"n": 0}
    def gen(msgs, _rdir=rdir, _call=call):
        _call["n"] += 1
        if _call["n"] == 1:
            return [(_rdir / f"v{pk}.txt").read_text("utf-8") for pk in ("D", "B", "C")]
        vr = _rdir / "vR.txt"
        return [vr.read_text("utf-8") if vr.exists() else "[LLM ERROR: vR ранее не запускалась]"]

    r = pipeline.process_test(m, gen, pa, out)
    g = r.get("gold_eval", {})
    print(f"{m['id']:16} {r['verdict']:7} (до: {r['verdict_before_repair']:7}) кластеры={r['clusters']} эталон={g.get('versions_correct')} false_accept={r.get('false_accept')}")
    rows.append(dict(
        test=m["id"], verdict=r["verdict"], verdict_before=r["verdict_before_repair"],
        clusters=str(r["clusters"]), selected=r["selected"],
        n_inputs=r["n_inputs"], n_adv=r["n_adversarial"],
        selected_correct=g.get("selected_correct", ""),
        selected_correct_unamb=g.get("selected_correct_unamb", ""),
        false_accept=r.get("false_accept", ""),
        versions_correct=json.dumps(g.get("versions_correct", "")),
        errors=json.dumps(r["errors"], ensure_ascii=False),
    ))

if rows:
    with open(out / "summary.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
print("\nГотово! Новая таблица:", out / "summary.csv")
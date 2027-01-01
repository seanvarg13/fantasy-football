#!/usr/bin/env python3
"""Sean's football site: trade values for redraft and dynasty -> data/values.js.

    python3 tools/build_values.py [--data data]

What the market pays (Sean, 1 Jan 2027: "like KTC rankings for both dynasty and redraft"). KeepTradeCut's own numbers can't be used: its terms
forbid collecting them and showing them anywhere else. FantasyCalc works its values out from trades in real leagues and serves them on an open
API, so those are the values: 12 teams, PPR, one quarterback or superflex, dynasty (with draft picks) and redraft. Beside them, the experts'
average rank (FantasyPros' consensus, collected every week by DynastyProcess on GitHub). Players are matched to the site by Sleeper id, then ESPN id.
A list that doesn't arrive, or arrives short, leaves the file as it was.
"""
import argparse, csv, datetime, io, json, os, re, sys, time, unicodedata, urllib.request

FC = "https://api.fantasycalc.com/values/current?isDynasty={}&numQbs={}&numTeams=12&ppr=1"
DP = "https://raw.githubusercontent.com/dynastyprocess/data/master/files/"
POS = {"QB", "RB", "WR", "TE"}


def get(url):
    for i in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; fantasy-site-build/1.0)"}), timeout=60).read().decode("utf-8")
        except Exception as e:
            err = e; time.sleep(2 ** i)
    raise SystemExit(f"{url.split('?')[0]}: {err}")


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", s))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--data", default="data"); a = ap.parse_args()
    ids = list(csv.DictReader(io.StringIO(get(DP + "db_playerids.csv"))))
    ok = lambda v: v and v != "NA"
    by_sl = {r["sleeper_id"]: r["gsis_id"] for r in ids if ok(r["sleeper_id"]) and ok(r["gsis_id"])}
    by_es = {r["espn_id"]: r["gsis_id"] for r in ids if ok(r["espn_id"]) and ok(r["gsis_id"])}
    dv = list(csv.DictReader(io.StringIO(get(DP + "values-players.csv"))))
    ec = {q: {(norm(r["player"]), r["pos"]): float(r["ecr_" + q]) for r in dv if ok(r["ecr_" + q])} for q in ("1qb", "2qb")}
    # redraft: the consensus' own overall list, one quarterback only (there is no superflex one, so that list has no experts column)
    fp = list(csv.DictReader(io.StringIO(get(DP + "db_fpecr_latest.csv"))))
    red = {"1qb": {(norm(r["player"]), r["pos"]): float(r["ecr"]) for r in fp if r["page_type"] == "redraft-overall" and ok(r["ecr"])}, "2qb": {}}
    dates = {"dyn": dv[0]["scrape_date"] if dv else None, "red": max((r["scrape_date"] for r in fp if r["page_type"] == "redraft-overall"), default=None)}
    out, miss = {}, []
    for key, dyn, nq, floor in (("dyn1", True, 1, 300), ("dyn2", True, 2, 300), ("red1", False, 1, 120), ("red2", False, 2, 120)):
        raw = json.loads(get(FC.format(str(dyn).lower(), nq))); rows = []
        E = (ec if dyn else red)["1qb" if nq == 1 else "2qb"]
        # the experts' rank among the players on this list (theirs also rank kickers and defenses)
        held = sorted((E[k], k) for k in {(norm(x["player"]["name"]), x["player"]["position"]) for x in raw} if k in E)
        erk = {k: i + 1 for i, (_, k) in enumerate(held)}
        for x in sorted(raw, key=lambda x: -x["value"]):
            p = x["player"]; pk = p["position"] == "PICK"
            if not pk and p["position"] not in POS:
                continue
            g = None if pk else by_sl.get(str(p.get("sleeperId"))) or by_es.get(str(p.get("espnId")))
            if not pk and not g and key == "dyn1":
                miss.append(p["name"])
            r = {"n": p["name"], "p": "PICK" if pk else p["position"], "v": x["value"], "d": x.get("trend30Day") or 0}
            if g: r["id"] = g
            if p.get("maybeTeam"): r["t"] = {"JAC": "JAX", "LAR": "LA", "WSH": "WAS", "LVR": "LV"}.get(p["maybeTeam"], p["maybeTeam"])
            if p.get("maybeAge"): r["a"] = round(p["maybeAge"], 1)
            if p.get("maybeYoe") is not None: r["y"] = p["maybeYoe"]
            if x.get("maybeTier"): r["k"] = x["maybeTier"]
            e = erk.get((norm(p["name"]), p["position"]))
            if e: r["e"] = e
            rows.append(r)
        if len(rows) < floor or rows[0]["v"] < 2000:
            raise SystemExit(f"{key}: only {len(rows)} values, the file stays as it was")
        out[key] = rows
    out["meta"] = {"at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"), "experts": dates}
    s = "window.FB_VALUES=" + json.dumps(out, separators=(",", ":"), ensure_ascii=False) + ";\n"
    p = os.path.join(a.data, "values.js"); open(p, "w").write(s)
    print(p, len(s) // 1024, "KB", {k: len(v) for k, v in out.items() if k != "meta"}, "no NFL id:", miss[:12], len(miss))


if __name__ == "__main__":
    sys.exit(main())

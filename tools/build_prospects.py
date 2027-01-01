#!/usr/bin/env python3
"""Sean's football site: college prospects -> data/prospects.js.

    python3 tools/build_prospects.py [--cache .cache/fb] [--data data] [--study]

(1 Jan 2027; Sean: "college to nfl prospect stuff".) Every quarterback, back, receiver and tight end drafted since 2013 with his college seasons
beside what he did in the NFL, and the next draft's class the same way: ESPN's board says who is in it, its college box scores what they did
(college.py reads them), and the players of the past say what that has turned into.

Two numbers each. `gr`, the college grade: his college production alone, 0-100 among everyone drafted at his position. `pj`, the projection: the PPR points a game
of his best season in his first three, from his production, his size and where he was picked. Nobody in the next class has been picked yet, so
his place on ESPN's board stands in for it. Both are ridge fits by position on the classes that have had three seasons. A past class is scored
by fits that left that class out. --study prints how the held-out numbers did against the draft order alone.
"""
import argparse, concurrent.futures as cf, datetime, json, os, re, sys, unicodedata, urllib.request
from collections import defaultdict
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_fb import fetch, R, jsdump, clean   # noqa: E402
from build_ros import readjs   # noqa: E402
from college import SDV, _seasons   # noqa: E402

FIRST = 2013
GROUP = {"QB": "QB", "RB": "RB", "FB": "RB", "WR": "WR", "TE": "TE"}
# what each position is graded on: key, short name, long name, decimals, percent?, higher is better?
F = {
    "WR": [("ypta", "Yds / TmAtt", "Receiving yards for each pass his team threw, his best season", 2, 0, 1), ("dom", "Dominator", "His share of his team's receiving yards and touchdowns, last season", 1, 1, 1),
           ("bdom", "Best dominator", "The same, his best season", 1, 1, 1), ("rydg", "Rec yds / G", "Receiving yards a game, last season", 1, 0, 1), ("recg", "Rec / G", "Catches a game, last season", 1, 0, 1),
           ("ypr", "Yds / Rec", "Yards a catch, last season", 1, 0, 1), ("rusg", "Rush yds / G", "Rushing yards a game, last season", 1, 0, 1), ("boy", "Breakout year", "Which year of college he first had a 20% dominator (6: never)", 0, 0, 0),
           ("yrs", "College years", "How many years he was in college, through his last season", 0, 0, 0), ("wt", "Weight", "Pounds", 0, 0, 1)],
    "RB": [("scrg", "Scrim yds / G", "Rushing and receiving yards a game, last season", 1, 0, 1), ("bscr", "Best yards share", "His share of his team's rushing and receiving yards, his best season", 1, 1, 1),
           ("carg", "Carries / G", "Carries a game, last season", 1, 0, 1), ("ypc", "Yds / Carry", "Yards a carry, last season", 2, 0, 1), ("tdg", "TD / G", "Touchdowns a game, last season", 2, 0, 1),
           ("recg", "Rec / G", "Catches a game, last season", 1, 0, 1), ("rysh", "Rec yds share", "His share of his team's receiving yards, last season", 1, 1, 1),
           ("yrs", "College years", "How many years he was in college, through his last season", 0, 0, 0), ("wt", "Weight", "Pounds", 0, 0, 1)],
    "QB": [("ypa", "Yds / Att", "Yards a pass, last season", 1, 0, 1), ("cmpp", "Cmp%", "Completion rate, last season", 1, 1, 1), ("ptdp", "TD%", "Touchdowns a pass, last season", 1, 1, 1),
           ("pintp", "INT%", "Interceptions a pass, last season", 1, 1, 0), ("pydg", "Pass yds / G", "Passing yards a game, last season", 1, 0, 1), ("rudg", "Rush yds / G", "Rushing yards a game, last season (sacks count against it in college)", 1, 0, 1),
           ("rtdg", "Rush TD / G", "Rushing touchdowns a game, last season", 2, 0, 1), ("catt", "College passes", "Passes thrown in college", 0, 0, 1), ("yrs", "College years", "How many years he was in college, through his last season", 0, 0, 0), ("wt", "Weight", "Pounds", 0, 0, 1)],
}
F["TE"] = F["WR"]
LINE = ["season", "team", "gp", "rec", "ryd", "rtd", "car", "ruyd", "rutd", "cmp", "att", "pyd", "ptd", "int", "dom"]


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", s))


def api(u):
    for _ in range(3):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u.replace("http://", "https://"), headers={"User-Agent": "Mozilla/5.0 (compatible; fantasy-site-build/1.0)"}), timeout=30))
        except Exception as e:
            err = e
    raise SystemExit(f"{u.split('?')[0]}: {err}")


def college(cache, last):
    """every player's college seasons, by ESPN id; his name and his schools' names come with the same files"""
    P, T = _seasons(cache, fetch, last=last)
    nm, sch = {}, {}
    for y in range(2010, last + 1):
        b = pd.read_parquet(f"{cache}/cfb/player_box_{y}.parquet", columns=["athlete_id", "athlete_name"]).drop_duplicates("athlete_id")
        nm.update(zip(b.athlete_id.astype(str), b.athlete_name))
    # the box scores have only a team's abbreviation and nickname; ESPN's team list has the school
    d = api("https://site.api.espn.com/apis/site/v2/sports/football/college-football/teams?limit=1000")
    sch = {str(x["team"]["id"]): x["team"]["location"] for x in d["sports"][0]["leagues"][0]["teams"]}
    for d in (P, T):
        d["team_id"] = d.team_id.astype(str)
    P["athlete_id"] = P.athlete_id.astype(str)
    num = ["cmp", "patt", "passingYards", "passingTouchdowns", "interceptions", "rushingAttempts", "rushingYards", "rushingTouchdowns", "receptions", "receivingYards", "receivingTouchdowns"]
    g = P.groupby(["season", "athlete_id", "team_id", "game_id"])[num].sum(min_count=1).reset_index()
    s = g.groupby(["season", "athlete_id", "team_id"]).agg(gp=("game_id", "nunique"), **{c: (c, "sum") for c in num}).reset_index()
    tm = g.groupby(["season", "team_id"])[["receivingYards", "receivingTouchdowns", "rushingYards"]].sum().add_prefix("t_").reset_index()
    ta = T.groupby(["season", "team_id"]).agg(t_att=("tatt", "sum"), t_gp=("game_id", "nunique")).reset_index()
    s = s.merge(tm, on=["season", "team_id"], how="left").merge(ta, on=["season", "team_id"], how="left")
    s = s.sort_values("gp").drop_duplicates(["season", "athlete_id"], keep="last").sort_values("season")
    return {k: list(v.itertuples(index=False)) for k, v in s.groupby("athlete_id")}, nm, sch


def sd(a, b):
    return a / b if b and b == b else np.nan


def feats(rows, pos, wt):
    """his last season and his best, from the seasons with a real line"""
    def line(r):
        g = max(r.gp, 1)
        return dict(r=r, g=g, dom=100 * np.nanmean([sd(r.receivingYards, r.t_receivingYards), sd(r.receivingTouchdowns, r.t_receivingTouchdowns)]) if r.t_receivingYards else np.nan,
                    scr=100 * sd(r.receivingYards + r.rushingYards, r.t_receivingYards + r.t_rushingYards), ypta=sd(r.receivingYards, r.t_att))
    L = [line(r) for r in rows]
    busy = [x for x in L if x["r"].gp >= 6] or L
    # the last season is the last he really played: an opt-out or a few games before an injury don't stand for him
    full = [x for x in L if x["r"].gp >= 6 and (x["r"].patt >= 100 if pos == "QB" else (x["r"].receptions + x["r"].rushingAttempts) >= 15)]
    z = (full or L)[-1]; r, g = z["r"], z["g"]; y0 = rows[0].season
    f = dict(yrs=rows[-1].season - y0 + 1, wt=wt or np.nan, recg=r.receptions / g)
    if pos in ("WR", "TE"):
        bo = [x["r"].season - y0 + 1 for x in busy if x["dom"] >= 20]
        f.update(ypta=max((x["ypta"] for x in busy if x["ypta"] == x["ypta"]), default=np.nan), dom=z["dom"], bdom=max((x["dom"] for x in busy if x["dom"] == x["dom"]), default=np.nan),
                 rydg=r.receivingYards / g, ypr=sd(r.receivingYards, r.receptions), rusg=r.rushingYards / g, boy=min(bo[0], 6) if bo else 6)
    elif pos == "RB":
        f.update(scrg=(r.receivingYards + r.rushingYards) / g, bscr=max((x["scr"] for x in busy if x["scr"] == x["scr"]), default=np.nan), carg=r.rushingAttempts / g, ypc=sd(r.rushingYards, r.rushingAttempts),
                 tdg=(r.rushingTouchdowns + r.receivingTouchdowns) / g, rysh=100 * sd(r.receivingYards, r.t_receivingYards))
    else:
        f.update(ypa=sd(r.passingYards, r.patt), cmpp=100 * sd(r.cmp, r.patt), ptdp=100 * sd(r.passingTouchdowns, r.patt), pintp=100 * sd(r.interceptions, r.patt), pydg=r.passingYards / g,
                 rudg=r.rushingYards / g, rtdg=r.rushingTouchdowns / g, catt=sum(x.patt for x in rows))
    return f, [x["dom"] if pos in ("WR", "TE") else x["scr"] if pos == "RB" else None for x in L]


def ridge(X, y, lam):
    mu, sg = np.nanmean(X, 0), np.nanstd(X, 0); sg[sg == 0] = 1
    Z = np.nan_to_num((X - mu) / sg); b = np.linalg.solve(Z.T @ Z + lam * np.eye(Z.shape[1]), Z.T @ (y - y.mean()))
    return lambda Q: y.mean() + np.nan_to_num((Q - mu) / sg) @ b


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--cache", default=".cache/fb"); ap.add_argument("--data", default="data"); ap.add_argument("--study", action="store_true"); a = ap.parse_args()
    t = datetime.datetime.now(datetime.timezone.utc).date()
    last = t.year if t.month >= 8 else t.year - 1                       # the last college season with games
    os.makedirs(f"{a.cache}/cfb", exist_ok=True)
    for k in ("player", "team"):                                          # this season's box scores grow every week
        fetch(f"{SDV}/espn_cfb_{k}_box/{k}_box_{last}.parquet", f"{a.cache}/cfb/{k}_box_{last}.parquet", True)
    col, nm, sch = college(a.cache, last)
    pl = pd.read_parquet(fetch(f"{R}/players/players.parquet", f"{a.cache}/players.parquet", True)).drop_duplicates("gsis_id").set_index("gsis_id")
    dr = pd.read_csv(fetch(f"{R}/draft_picks/draft_picks.csv", f"{a.cache}/draft_picks.csv", True))
    dr = dr[(dr.season >= FIRST) & dr.position.isin(GROUP)]
    # what he did in the NFL: each season's games and PPR points
    nfl = defaultdict(dict)
    for y in range(FIRST, 2016):
        p = f"{a.data}/train/fb-{y}.js"
        if os.path.exists(p):
            for q in readjs(p)["players"]:
                nfl[q["id"]][y] = (q.get("g") or 0, q.get("fp") or 0)
    for g, S in readjs(f"{a.data}/career.js").items():
        for y, q in S.items():
            nfl[g][int(y)] = (q.get("g") or 0, q.get("fp") or 0)
    done = max((y for S in nfl.values() for y in S), default=last)
    # the older box scores number their players differently, so a class before 2019 is matched by name and last season, the school deciding between two
    by_nm = defaultdict(list)
    for k, v in col.items():
        by_nm[(norm(nm.get(k, "")), v[-1].season)].append(k)
    skey = lambda s: re.sub(r"[^a-z]", "", str(s).lower().replace("st.", "state"))

    def find(r, e):
        if e in col:
            return e
        c = [k for y in (r.season - 1, r.season - 2) for k in by_nm.get((norm(r.pfr_player_name), y), [])]
        c = [k for k in c if k.isdigit()] or c
        same = [k for k in c if skey(sch.get(col[k][-1].team_id))[:5] == skey(r.college)[:5]]
        return (same or (c if len(c) == 1 else [None]))[0]

    out, lost = [], 0
    for r in dr.itertuples(index=False):
        b = pl.loc[r.gsis_id] if isinstance(r.gsis_id, str) and r.gsis_id in pl.index else None
        e = str(int(float(b.espn_id))) if b is not None and b.espn_id == b.espn_id and b.espn_id not in (None, "") else None
        k = find(r, e)
        rows = [x for x in col.get(k, []) if x.season < r.season] if k else []
        if not rows:
            lost += 1; continue
        pos = GROUP[r.position]
        out.append(dict(id=r.gsis_id if b is not None else None, n=b.display_name if b is not None else r.pfr_player_name, p=pos, c=int(r.season), pk=int(r.pick), rd=int(r.round), tm=r.team,
                        ht=float(b.height) if b is not None and b.height == b.height else None, wt=float(b.weight) if b is not None and b.weight == b.weight else None, rows=rows))
    # the next class: ESPN's board, quarterbacks, backs, receivers and tight ends
    nxt = last + 1; u = f"https://sports.core.api.espn.com/v2/sports/football/leagues/nfl/seasons/{nxt}/draft/athletes?limit=1000"
    if not (dr.season == nxt).any():
        refs = api(u)["items"]
        with cf.ThreadPoolExecutor(8) as ex:
            A = list(ex.map(lambda x: api(x["$ref"]), refs))
        n0 = len(out)
        for x in A:
            pos = GROUP.get((x.get("position") or {}).get("abbreviation")); at = {q["name"]: q.get("value") for q in x.get("attributes", [])}
            m = re.search(r"/athletes/(\d+)", (x.get("athlete") or {}).get("$ref", "")); k = m and m[1]
            if not pos or not k or not at.get("overall") or not col.get(k):
                continue
            out.append(dict(id="c" + k, n=x["displayName"], p=pos, c=nxt, rk=int(at["overall"]), ht=x.get("height"), wt=x.get("weight"), rows=col[k], logo=(x.get("logo") or {}).get("href")))
        if len(out) - n0 < 15:
            raise SystemExit(f"only {len(out) - n0} players on the {nxt} board, the file stays as it was")
    for p in out:
        f, dom = feats(p["rows"], p["p"], p["wt"]); p["f"] = f
        p["s"] = [[int(r.season), str(sch.get(r.team_id, "")), int(r.gp)] + [int(v) for v in (r.receptions, r.receivingYards, r.receivingTouchdowns, r.rushingAttempts, r.rushingYards, r.rushingTouchdowns, r.cmp, r.patt, r.passingYards, r.passingTouchdowns, r.interceptions)]
                  + [None if d is None or d != d else round(float(d), 1)] for r, d in zip(p.pop("rows"), dom)]
        if p["c"] < nxt and p["id"]:
            S = [nfl.get(p["id"], {}).get(y) for y in range(p["c"], p["c"] + 3)]
            p["y"] = [None if p["c"] + i > done else round(v[1] / v[0], 1) if v and v[0] else 0 for i, v in enumerate(S)]
            p["best"] = max([v[1] / v[0] * min(1, v[0] / 8) for v in S if v and v[0]], default=0.0)     # a season of under eight games counts for its part
    study, rng = {}, {}
    for pos in F:
        ks = [k[0] for k in F[pos]]; Q = [p for p in out if p["p"] == pos]; C = np.array([p["c"] for p in Q])
        X = np.array([[p["f"].get(k, np.nan) for k in ks] for p in Q], float); pk = np.log(np.array([p.get("pk") or p.get("rk") for p in Q], float))[:, None]
        y = np.array([p.get("best", np.nan) for p in Q]); old = C + 2 <= done; XP = np.hstack([X, pk, pk ** 2])
        grade, proj, base = np.full(len(Q), np.nan), np.full(len(Q), np.nan), np.full(len(Q), np.nan)
        for c in sorted(set(C)):
            tr, te = old & (C != c) & ~np.isnan(y), C == c
            grade[te] = ridge(X[tr], y[tr], 30)(X[te]); proj[te] = ridge(XP[tr], y[tr], 30)(XP[te]); base[te] = ridge(np.hstack([pk, pk ** 2])[tr], y[tr], 1)(np.hstack([pk, pk ** 2])[te])
        ok = old & ~np.isnan(y); cor = lambda v: round(float(np.corrcoef(v[ok], y[ok])[0, 1]), 3); mae = lambda v: round(float(np.abs(v[ok] - y[ok]).mean()), 2)
        study[pos] = dict(n=int(ok.sum()), grade=cor(grade), proj=cor(proj), pick=cor(base), mproj=mae(proj), mpick=mae(base))
        past = C < nxt; sg = np.nanstd(X[past], 0); sg[sg == 0] = 1; Z = np.nan_to_num((X - np.nanmean(X[past], 0)) / sg)
        # the closest of the past: his college numbers, and where he was picked as much as three of them
        Z2 = np.hstack([Z, 1.7 * (pk - pk.mean()) / pk.std()])
        for i, p in enumerate(Q):
            p["gr"] = int(round(100 * np.mean(grade[past] < grade[i]))); p["pj"] = round(max(float(proj[i]), 0), 1)
            d = np.sqrt(((Z2 - Z2[i]) ** 2).mean(1)); d[i] = 99; d[~(past & old)] = 99
            p["cm"] = [[Q[j]["id"] or Q[j]["n"], int(round(max(0, 100 - 30 * d[j])))] for j in np.argsort(d)[:5]]
            v = []
            for j, (k, *_, hib) in enumerate(F[pos]):
                x = X[i, j]; col_ = X[past, j]; col_ = col_[~np.isnan(col_)]
                q = None if x != x else int(round(100 * ((col_ < x).mean() + (col_ == x).mean() / 2)))
                v.append([None if x != x else round(float(x), 2), None if q is None else (q if hib else 100 - q)])
            p["f"] = v
        rng[pos] = [round(float(np.median(y[ok])), 1)]
    for p in out:
        p.pop("best", None)
    res = {"meta": {"next": nxt, "done": done, "at": str(t), "first": FIRST, "f": F, "line": LINE, "study": study, "mid": rng}, "p": out}
    s = "window.FB_PROSPECTS=" + jsdump(clean(res)) + ";\n"
    open(f"{a.data}/prospects.js", "w").write(s)
    print(f"{a.data}/prospects.js", len(s) // 1024, "KB;", len(out), "players,", lost, "drafted with no college line found;", sum(p["c"] == nxt for p in out), "in", nxt)
    print(json.dumps(study))
    if a.study:
        for p in sorted((p for p in out if p["c"] == nxt), key=lambda p: -p["pj"]):
            N = {q["id"] or q["n"]: q["n"] for q in out}
            print(f"{p['n']:24}{p['p']} board {p['rk']:3} grade {p['gr']:3} proj {p['pj']:5}  {', '.join(N[c[0]] + ' ' + str(c[1]) for c in p['cm'])}")


if __name__ == "__main__":
    main()

# Sean's Football — how it is built, where the numbers come from, and how to change it

Live: **https://seanvarg13.github.io/fantasy-football/** · repo: `seanvarg13/fantasy-football`

Sean reads it on his phone from the hosted copy, so **anything that is not published does not exist for him**. Publishing is merging
to `main`; after a hand edit to `fb.js` / `fb.css` / `themes.js` / `index.html` run `python3 tools/publish.py` (stamps the `?v=` hashes so a phone
picks the change up at once) before merging. Code style: dense, comments say why, no framework, no build step.

Sean, 13 Oct 2026: "I'd be curious what a fantasy football website in the exact same nature of this site would look like", then
"Could we also do coaching staff history stuff ... cases like Chuba Hubbard this year, Bucky Irving where ppl thought they'd be in
committees but they in fact were not plus cases like Jaylen Warren at rb with points per touch reviving usage and also how coaches
utilize RBs in the pass game and historically feed their bell cow or rb1 or if it's truly a 1a / Let's make this happen". A site of its own, in its own repo (Sean, 13 Oct 2026: "make it so the baseball and football apps/sites are two different ones not
one intertwined one" — it began as `football/` inside seanvarg13.github.io and moved here the same day). Same dress as his baseball
site (since 1 Jan 2027 the UNC uniform: see the last section, which replaces what the sections before it say about looks, menus and tabs),
PPR scoring throughout, and its own home-screen app (`manifest.json`, the football icon in `icons/`). No links between the two sites.

**Files**: `index.html` (stamped by `tools/publish.py`: `?v=` = sha1 of every loaded file and `data/*.js`),
`themes.js` (the colour schemes, loaded first in `<head>` — see "The baseball dress" at the end), `fb.js` (one IIFE, no build step, no
framework), `fb.css`, and generated `data/`:
`fb-<season>.js` (`window.FB[y] = {meta, players}`, a player's weekly rows named by `meta.wfields` — append only),
`index.js` (`FB_INDEX`: name, position, seasons, bio, headshot, draft, `rk` = his first NFL season — the draft year, else nflverse's
`rookie_season` for the undrafted; the Dynasty page's career year), `teams.js` (`FB_TEAMS`: every team-season's coaches and RB
usage), `career.js` (`FB_CAREER`: season lines + position ranks, loaded with a player page), `staff.json` (coordinators).

**Data** (`tools/build_fb.py --cache .cache/fb --out data --seasons 2016-2026 --current 2026`, ~7 min, everything anonymous
from nflverse's GitHub releases): play-by-play 2016 on, participation (who was on the field — a route = a dropback he was out for;
the season in progress has no participation yet, so its routes are snap share × team dropbacks, `meta.estRoutes`), snap counts
(PFR ids mapped through `players.parquet`), Next Gen rushing (RYOE), `players.parquet` for bios / headshots, nfldata's `games.csv`
for the head coach game by game (OAK / SD / STL read as LV / LAC / LA). PPR points per player-week: catches, yards / 10, TDs, passing
(yards / 25, 4 a TD, −2 an INT — for anyone who threw), −2 a lost fumble on an offensive snap, +2 a two-point conversion, kneel-down
yards, and 6 for any touchdown he scored on a kickoff or punt — 2025 against nflverse's `fantasy_points_ppr`: 87% to the tenth,
mean gap 0.12 points a season, none over 3.5 (what's left: a few laterals and odd plays). A week with points but no offensive snap
(a kick-return touchdown) gets its own row.

**xFP** (expected PPR points): two `HistGradientBoostingRegressor`s price every target (air yards, yard line, down, distance, pass
location, shotgun, position, a flag when air yards are missing) and every carry (yard line, down, distance, run location / gap,
shotgun, position, scramble) by what a play like it scores, and two more give the touchdown chance alone (xTD), fitted
leave-one-season-out on every finished season and anchored so each season's xFP sums to its real points. A player's xFP / game,
FPOE / game (points over expected), TDOE.

**Pages** (hash routes): **Leaders** (`#leaders`, WR / TE / RB / QB, any season, B-Ref table with Basic / Usage / Efficiency / Fantasy
groups — Route%, TPRR, target and air-yard share, aDOT, WOPR, red-zone targets, YPRR, CROE, YACOE, carry share, snap share, opportunities
/ game, goal-line carries, RYOE, FP / opportunity, EPA / dropback, CPOE … — the sorted column heat-filled, a Qualified avg row;
qualifying: WR / TE 200 routes or 40 targets, RB 90 carries + targets, QB 200 dropbacks, scaled by weeks played in a season in
progress); **a player's page** (`#player/<gsis id>`: the band with bio and FP / G · xFP / G · FPOE / G chips, Savant bars by section
against his position's qualifiers, an **xFP build-up** tab — the league's per-game xFP with his routes, targets per route, xFP per
target and rushing xFP swapped in one at a time, marked yellow at his xFP / G, then TD luck and the rest to his FP / G, plus a "where
the gap comes from" table — a **Game log** tab, a **Backfield** tab for RBs, and a season-by-season table with **each season's head
coach and offensive coordinator**, linked); **Backfields** (`#backfields`: every team's lead-back carry / opportunity / snap / goal-line
share **in the games the lead back played**, so an injury doesn't read as a committee, RB2, effective backs used = 1 / Σ share², RB share
of targets, FP per opportunity for RB1 and RB2 — RB2 in red when he out-produced the lead back per touch, the Jaylen Warren case);
**a team's backfield** (`#team/<TM>/<season>`: week-by-week carry-split bars and each back's snap% / carries / targets / FP);
**Coaches** (`#coaches`, head coaches or coordinators, min seasons: lead-back shares averaged over the seasons he held the job, bell-cow
and committee seasons, RB target share, a Style tag — **Bell cow** when his lead backs averaged 68%+ of RB carries in their games,
**Committee** under 60%, a lead back with a change of pace between; cut at the league's thirds of coaches 2016-25, single seasons 72% /
58%; a typical lead back takes 64%); **a coach's page** (`#coach/<name>`: every season with RB1 / RB2 and whether the RB2 got more work
the next year).

**Coaching staffs** (`tools/build_staff.py`; Sean, 13 Oct 2026: "For the play caller stuff do it based on who is on the offense / So if
Mike LaFleur is on that team for his history include every team he coached on"): each team-season's Wikipedia page read raw
(`index.php?action=raw`, one request a second — the API and REST endpoints answer 429 from shared IPs), cached in `.cache/fb/wiki/`
(`--reparse` re-reads them all with no requests). From its **final staff** (`{{NFL final staff}}`'s Head Coaches + Offensive Coaches
blocks — some pages spell the keys `head_coach =` / `offensive =` — or, for the season in progress, the club's `{{<Team> staff}}`
template, `;Head coach(es)` or bold `Head coaches` up to the defensive coaches) every offensive coach as `[role, name]` (`off` in
`staff.json`, `st` in `teams.js`; defensive / special-teams / strength assistants out, "Vacant" out), plus the coordinator (the Staff
lines, else the infobox's `off_coach`; "de facto" / none = the head coach called plays, `pc`). Spellings folded to one per coach
(`canon`: "T. J." = "T.J.", case), Jr. / Sr. kept apart (Tony Sparano and Tony Sparano Jr.). 822 coaches, all 352 team-seasons,
a median 11 offensive coaches each; 23 past team-seasons name no coordinator. The head coach is the games list's (the one who coached
the most games, so interims count), except in the season in progress, where nfldata still had last year's man (2026: Gannon, Morris,
McDermott) — Wikipedia's wins when the games list's coach isn't on the staff (`team_seasons(…, current=)`); `HC_FIX` mends
"Klint Kubliak". Every run of the workflow re-reads this season's staffs.

**A coach's history** (`coachSeasons` in `fb.js`) is every team-season he was on the offensive staff, in any job: each job is sorted into
HC / OC / PC (play-caller: the coordinator, or a head coach with none) / PGC / RGC / QB / RB / WR / TE / OL / Asst (`ROLE_CATS`). Coaches
page: **Head coaches**, **Coordinators** (OC or play-caller) or **All staff** — the averages are over the seasons in the job
picked, the Teams and Every job columns over his whole history, a Find a coach box. A coach's page: his stints (club, seasons, jobs —
"ATL 2016 offensive assistant · SF 2017–20 pass game specialist / coordinator · NYJ 2021–22 OC · LA 2023–25 OC · ARI 2026 head coach" for
Mike LaFleur), the averages over every season, and a season table with his job and that year's head coach. Staffs are the season's
final staff, so a coach let go mid-season isn't listed that year (a head coach always is, from the games).

**Updates**: `.github/workflows/update.yml` — Monday, Tuesday and Friday at 11:20 UTC September to mid-February (after Sunday, Monday
night and Thursday night games; nflverse refreshes overnight), and by hand (Actions → Update; `staff` input refreshes those
seasons' staffs on top of this season's, `dry` builds without publishing). It publishes the way the baseball site's cloud run does: the built `data/` kept aside, reset to main, put back, stamped, one plain
commit on top of main, never a force-push.

**What staff history can and can't tell you (Sean, 13 Oct 2026: "my goal is to help identify cases like chuba and bucky where ppl going
in thought they would be in committees but the reality is they are not ... with the staff history")**: tested before building on it (every
team-season 2016-25; the RB1's carry share in his own games as the target; scratch `staff/roles.py`, `room.py`, `persist*.py`, `pccheck.py`):
* *By job*: a staff member's history is his team-seasons before this one, shrunk n / (n + 3). Held out by season, the play-caller's history
  predicts this season's lead-back share at r .00, play-caller + head coach .04, every role together .11 — position coaches add nothing.
  The team's own split the year before: .21.
* *The room*: the backs' prior-season opportunities a game (a rookie by draft round), the best one's share of the top two and his gap
  over the second: r .33. Staff history on top of it: no gain (.32).
* *Does a style repeat?* Same play-caller, same team, next year: r .36 (mostly the same backs). Same team, new play-caller: .16. A
  play-caller who moves teams: −.38 (23 moves). After the room, a play-caller explains ~4% of the split, p .30 by permutation — chance.
  Raw (room ignored) it reads 17%, which is the backs he kept, not him.
* *What does travel*: the **RB share of targets** (a play-caller's next team r .40 on 23 moves, .2-.3 on other cuts; 24% of its variance by
  coach) — the one scheme habit that follows him. Run rate, goal-line share and backs used don't.
* *Who called plays*: **`data/playcallers.json`** — head coaches who called their own offense by team and seasons, hand-built from public
  reporting (edit freely); `play_caller()` in `build_fb.py` uses it when that man is the head coach that season (the season in progress
  follows the last listed season under the same head coach), else Wikipedia's "de facto", else the coordinator. It moved a third of
  team-seasons' play-caller and sharpened nothing above (target share moves .17 next year / .28 first year at a new team vs his career).
* *Mid-season changes*: the head coach is the games list's, game by game; a coordinator fired mid-season is missing from the final staff
  and two coordinators listed in one season are both credited — left as is, since nothing here depends on it.
On the site: the Coaches list and every coach's page carry a **What follows a coach** box (`findings()` in `fb.js`, `.findings`) saying
the above; the third Coaches button is **All staff**. The bell-cow question is Role Watch's (below), which reads it from the weekly usage, since the staff
added nothing.

**Football to-dos** (Sean, 13 Oct 2026, parked until he says go):
* ~~Staff history's niche logistics~~ — done 13 Oct 2026, above.
* ~~A projection model~~ — Role Watch, 13 Oct 2026, below. Not built: a points projection page, Role Watch on the player page.

## Role Watch (Sean, 13 Oct 2026: "help identify cases like chuba and bucky where ppl going in thought they would be in committees but
the reality is they are not in committees and are featured")

The **Role Watch** page (`#roles`, `roleWatch()` in `fb.js`) lists every back, receiver and tight end with his share of his team's work
— a back's carries + targets over his team's running-back carries + targets, a receiver's or tight end's targets over his team's targets,
always in the games he played — against what the drafts expected, after any week of any season 2017 on. **More work** (`.rwflag`) marks a
projected rest-of-season share 10+ points over the drafts' for a back, 4+ for a receiver / tight end (`RW_FLAG`).

* **Build**: `tools/build_proj.py` (after `build_fb.py`; the workflow's Role Watch step, non-fatal) reads `data/fb-<y>.js`, `data/index.js`
  and `data/adp/ppr-<y>.json` and writes `data/proj-<y>.js` (`window.FBP[y]`: `meta.wfields` names each week row's fields). `--check`
  prints the backtest. Columns: **Drafts** (`mk`) = a fit of share on ADP alone (his ADP, his rank among his team's same-group players,
  the two best teammates' ADP); **Model** (`pre`) = that plus last season's share and games, rookie / draft round, age, and for a back the
  best-drafted teammate's share and round; **Proj** = a + b·share to date + c·last three + d·preseason, weights per group and per week
  (week 12's past it), each season scored with weights fitted on the others; **Pts/G** the same for PPR points.
* **ADP**: `data/adp/ppr-2016…2025.json` are Fantasy Football Calculator's last pre-kickoff week, saved by hand on 13 Oct 2026. The service
  serves only its last seven days, so 2026 has none and its comparison is the model's own preseason line. `tools/fetch_adp.py` (the
  workflow's Preseason ADP step, from 15 August; scheduled runs then only save it and publish) keeps the newest week that ended before
  kickoff (the Thursday after Labor Day) and never touches the file after — so 2027 on has a market column.
* **What it found** (2017-25, after week 3, every season held out): the market is good preseason (ADP's share vs the full season r .73;
  last season + the draft without ADP .65; both .74) — the edge is the first weeks, which beat any preseason line. Rest-of-season share r
  .87 against .79 for the drafts' (receivers .87 / .76). Backs flagged More work were 15+ point misses by the market 43% of the time (15%
  for everyone) and beat it by 15 points on average; receivers flagged beat it by 5+ 57% of the time (20%). Staff history added nothing
  to it (above). Most backfield turns are an injury or benching ahead of him, so the board is a weekly read, not a preseason one.
* **Sean's cases**: Hubbard 2024 flagged after week 3 (drafts 36%, 61% to date, projected 53%, got 82%); Irving 2024 not flagged until
  later (29% → 41% to date, +7 after week 3; got 51%); Parker Washington 2025 flagged from week 3 (+6, got 21% of targets); Christian
  Watson 2022 flagged after week 11 (his breakout was week 10). **Gibbs 2024 is not a share story** — his share held at 47-55% all
  season; his year was efficiency and touchdowns, which a usage board can't see.

## Skills (Sean, 16 Oct 2026: "wide receiver separation metrics, ones that correlate with fantasy points, and ... the degree that they do
... and also same thing for like rb broken tackles and skill stuff", then "could you still add those metrics to the site")

**What's on the site**: a **Skills** group on Leaders (WR / TE: Sep · Cushion · YAC+ (NGS) · BrkT/Rec · Drop% — since 21 Oct 2026 Sep and Cushion sit in the **Separation** group, below; RB: BrkT/Att · YBC/att · YAC/att ·
Efficiency · Time to LOS · 8+ box% · BrkT/Rec) and a **Skills** section of percentile bars on the player page (`BARS`), with a note under the
bars (`SKILL_NOTE`) and tooltips (`METRIC[k].t`) saying what each is worth. **Data**: Next Gen Stats' season rows (`nextgen_stats/ngs_receiving.parquet`
/ `ngs_rushing.parquet`, every season in one file — the per-season `ngs_2024_receiving.csv.gz` on nflverse is a 9-row stub, so the combined files
are what the build reads): `sep` (yards of separation at the throw), `cush` (cushion at the snap), `nyoe` (YAC over expected per catch), `ngstgt`;
a back's `eff` (yards run per yard gained, lower = straighter), `tlos` (seconds to the line), `box8` (8+ defenders %). PFR's charted season stats
(`pfr_advstats/advstats_season_rec.csv` / `_rush.csv`, pfr id → gsis through `players.parquet`; a traded player's "2TM" row): `btkr` / `drops` /
`pfrrec` / `pfrtgt` (broken tackles on catches, drops, PFR's receptions and targets) and `btka` / `ybc` / `ryac` / `pfratt` (broken tackles on
carries, yards before and after contact, PFR's carries). `skills()` in `tools/build_fb.py` puts them on every player-season (`build_season`
merges them); `--patch-skills` writes them onto the built `data/fb-<y>.js` without a rebuild (how 2016-2026 got them on 16 Oct 2026). The
app's rates are in `M()` (`brkr` / `dropp` per PFR reception / target, `brka` / `ybca` / `yaca` per PFR carry). A player under NGS's target /
carry minimum has no NGS row (null, no bar); PFR's 2026 lags a week or two behind nflverse's play-by-play.

**What they're worth** (scratch `nfl/sep.py` / `sep2.py` in the baseball session's scratchpad: every qualified WR / TE / RB season 2018-25 against the
site's own FP / G, FP per target or opportunity and FPOE, same season, next season and first half → second half from the weekly NGS rows):
* **Separation is a stable trait (year to year r .58) that barely touches points**: +.14 with points per target (+.26 with depth of target held, the
  same in every aDOT third), +.22 with FPOE this season, and nothing forward — next season's FP / G −.01, next season's targets per route .00 with this
  season's held, second-half points per target .00. Cushion the same (repeats .46, −.14 with FP / G).
* **The catch-and-run side carries**: catch rate over expected (+.70 with points per target, +.71 with FPOE; next season's FP / G +.31), catch% (+.49 /
  +.62), YAC over expected (+.46 / +.45; second-half FP per target +.18, next season's FP / G +.13). Broken tackles per catch +.12 (repeats .31);
  drops −.15 and repeat at .12 (noise). A five-stat fit explains this season's WR FPOE at r .71 — but adds nothing to next season's FPOE beyond this
  season's FPOE (r .29 either way); targets per route (.56) and air-yard share (.46) are what forecast next season's points.
* **Backs**: RYOE / att explains two thirds of this season's rushing FPOE (r .67) and repeats at only .20; yards before contact +.41 with points per
  opportunity (repeats .25), yards after contact +.26 (.34), broken tackles per carry +.19 / +.27 with rushing FPOE (.21), NGS efficiency −.28 (.25).
  Forward: RYOE adds +.16 to next season's opportunities per game with this season's held (the efficient back gets fed) but +.05 to next season's
  FP / G; half to half RYOE → second-half FP per opportunity +.16 against its own .17. A four-stat fit explains RB FPOE at r .65 and next season's
  FPOE no better than this season's FPOE alone (.25 → .26).
* **So they stay out of xFP** (which prices the opportunity) and are shown as skills with their reliability, not folded into the expected points.

## Separation (Sean, 21 Oct 2026: "Would we be able to add reception perception separation data to the site?", then "Is there any other publicly
available separation data? I'm not sure if next gen stats or average separation score are good too", then "I'd like to include those on the site")

Leaders' WR / TE table has a **Separation** group (Sep · SepOE · Cushion · Cont% · ContOE) ahead of **Skills** (now YAC+ (NGS) · BrkT/Rec · Drop%),
and a receiver's player page a **Separation** section of bars (separation, separation over expected, cushion, contested target %, contested over
expected) above Skills, with the bars' note and the tooltips saying what each is worth.
* `sepoe` — **separation over expected**: his NGS separation less what a receiver of his position gets at his NGS intended air yards and cushion —
  `sep_oe()` in `tools/build_fb.py`, a least-squares fit over each season's WR / TE NGS rows weighted by √targets, with a tight-end term (separation
  falls ~0.1 yard per yard of depth and rises ~0.2 per yard of cushion; tight ends get ~0.15 more at the same depth). The depth adjustment ESPN's
  Open Score makes, but on his targets only.
* `cont` / `contoe` — **FTN Data's charting** (`ftn_charting/ftn_charting_<y>.parquet` on nflverse, 2022 on, **CC BY-SA 4.0**: credited "FTN Data via
  nflverse" in the tooltips, the bars' note and the Leaders note — keep the credit wherever they show; the ShareAlike terms cover the derived counts
  in `data/`). `contested()` joins each of the build's regular-season targets to FTN's `is_contested_ball` (a defender on him at the catch point)
  and writes `ftgt` (charted targets), `cnt` (contested) and `xcnt` (what his targets would draw at his position's season rate in each air-yard band
  — behind the line, 0-4, 5-9, 10-14, 15-19, 20-29, 30+, screens and a missing depth their own — a thin band shrunk to every position's with 30
  targets). In `M()`: `cont` = 100 cnt / ftgt and `contoe` = 100 (cnt − xcnt) / ftgt, both null under 20 charted targets; lower = more open (`hib: 0`).
* **Data**: `load()` fetches FTN with each season's play-by-play (`load_ftn`), `build_season` merges `contested()`, and `--patch-skills` puts `sepoe`
  and the FTN counts on the built files too (reading that season's play-by-play for FTN's receivers, cut at the file's last week). The files of
  21 Oct 2026 were patched that way — every charted receiver's FTN targets (2,343 player-seasons 2022-26) matched the build's target count
  exactly — and a full build of 2024-26 wrote the same numbers.
* **What they're worth** (every 40+ target season — 985 WR / 353 TE seasons 2016-25 for SepOE, 389 / 147 in 2022-25 for FTN — against that season's
  points per target, points over expected per target and FP / G, and next season's FP / G with 6+ games; scratch `sepstudy/final.py` in the
  baseball session's scratchpad): SepOE repeats at r .45 (TE .27), +.24 with points per target and +.26 with points over expected, nothing with next
  season's points (−.01; TE −.10). Cont% repeats at .29 (TE .28), −.10 / −.20 this season and nothing next season (+.05; +.11 beyond this season's
  FP / G — a covered receiver his quarterback throws to anyway reads as trust, not a flaw). ContOE repeats at .24 (TE .30), −.15 / −.18. For
  comparison TPRR repeats at .68 and tracks next season's FP / G at .63, YPRR .60 / .65.
* **Not on the site**: ESPN's **Open Score** (every route, against what's normal for the route, coverage and depth; 4for4 found it repeats at .59 and
  tracks next season's FP / G at .44 — ESPN publishes leaders in articles, no full table), **Fantasy Points'** Average Separation Score and Route Win
  Rate, **Reception Perception**'s success rates vs man / zone / press and **PFF** — all paid. Publishing a paid table on this public site would give
  it away; if Sean subscribes, the plan is a private paste-in kept on his own devices.

## Stable YPRR (Sean, 23 Oct 2026: "adjust [YPRR] for the offense the player is in ... an elite QB vs a poor QB", then "add stable YPRR to Leaders and
the player page beside raw YPRR, the single-season version")

**Stable YPRR** (`syprr` in `M()`, `stableYprr` / `lgYpt` / `SY_K` in `fb.js`; column **sYPRR** right after YPRR in Leaders' Efficiency group
for WR / TE and RB and in Dynasty's WR / TE and RB lists, a bar "Stable YPRR" after Yards / route on the player page, a sentence in the
WR note under the bars) = his targets per route × (the league's yards per target + (his yards per target − the league's) × targets /
(targets + 180)). The league is that season's players of his position group (WR, TE and RB each their own; FB with RB) with 40+ targets —
pro-rated by weeks played in a season in progress, as `qualifies()` does — pooled yards over pooled targets, memoised per season and
position. Null under a route or a target. `M(p)` is handed the player alone, so `ensure()` stamps every player with his season in a WeakMap
(`SEASON_OF`) when a season file lands; a player object from anywhere else reads "–". Drake London 2026: YPRR 3.24, stable 2.42 (46 targets,
12.0 yards a target against the league's 8.2); a 10-target player sits near the league's yards per target × his targets per route; the
qualified average barely moves (1.73 → 1.72).

**Why shrinkage and nothing else** (the study of 23 Oct 2026, scratch `yprr/` in the baseball session's scratchpad: every WR and TE season
with 40+ targets 2016-25, 985 / 353, scored on what repeats across a change of club, what forecasts a mover's next-season raw YPRR and next
season's FP / G, and what describes this season's points; every candidate fitted on seasons ≤ y only). Raw YPRR repeats across a move at
r .42 (stayers .57), forecasts a mover's next YPRR at .43, next season's FP / G at .61 and this season's at .82. Six offense adjustments
were built and none transferred: **a QB-swap counterfactual** (every target priced with the passer who threw it and again with a league-
average passer, passer quality from his throws to other receivers; movers .39-.42), **QB-neutral components** (each target worth
nflverse's completion probability × expected yards, his own catch-rate and YAC edges shrunk back on; .46), **a free-form rebuild** (the same
with his depth of target credited only in part and his edges pooled over his seasons; .54 on movers but worse at next season's FP / G for
tight ends and no better than shrinkage alone for receivers), **a regression residual** on his offense's context fitted within players
(.43), **teammate-relative** (his YPRR against what his teammates did with the same passer; .42) and **two-way fixed effects** (player +
team-season or passer-season, ridge; .49). What the regression found is why: within a player, a better QB raises his yards per target and
lowers his targets per route by about the same (a weak offense makes him the target hog), so the two cancel and a WR's YPRR is already
offense-neutral — the cross-sectional tie between a receiver's YPRR and his QB's quality (r ~.10) is good receivers sitting with good QBs,
and regressing it out subtracts skill. A tight end's YPRR does follow his QB (change r +.2 / +.3), but no adjustment beat shrinkage there
either. The gains every candidate showed came from the shrinkage inside it, so the shrinkage ships alone: raw yards per target pulled to
the league by targets / (targets + 180) repeats across a move at **.51** (k 400 the same, k 60 .50), forecasts a mover's next raw YPRR at
**.47**, next season's FP / G at **.62** and this season's at **.82** — ahead of raw YPRR on every cut for receivers; for tight ends it
repeats across a move at .48 against .33 and is a touch under raw at next season's points (.55 / .59). It is mostly targets per route
(r .97 on the log scale against raw YPRR's .80), which is the point: the yards-per-target noise is what doesn't travel.

## Teams (Sean, 13 Oct 2026: "an xfp/g and points/g by team by position")

The **Teams** page (`#teams`, `teamsPage()` in `fb.js`, second in the nav) lists every offense with xFP/G, FP/G and +/− (FP − xFP) for its
QBs, RBs, WRs (and FBs with the RBs) and TEs, and all four together, per team game, for a season or its last 4 / 8 games. It sums the
week rows (`w`), so a traded player counts for the team he played for that week, and a team's games are the weeks any of its players
has a row. Every cell is coloured by its rank among the 32 (red high), every column sorts, a team opens its backfield page, and a
League avg row closes the table. **A QB's xFP is his rushing xFP plus his actual passing points**, as on Leaders (passing isn't priced):
the week rows carry no passing line, so each week's passing points are his points less his rushing / receiving ones, scaled so his
weeks add up to his season's `passFP` — a single-team QB's season matches Leaders exactly. Fumbles lost and two-point plays are in FP
but not xFP, so the QB +/− is rushing over expected less fumbles. The phone nav fits five pages on one line (the 640px / 380px rules
in `fb.css`).

## Elusiveness for backs (Sean, 18 Oct 2026: "for RBs like the broken tackle elusive metrics etc")

Leaders' RB table has an **Elusiveness** group (Elusive · BrkT/Att · BrkT/Rec · YAC/att · Expl% · Breakaway%) ahead of **Skills** (YBC/att ·
Efficiency · Time to LOS · 8+ box% · Stuff%), and the RB player page an **Elusiveness** section of bars (elusive rating, broken tackles / carry,
yards after contact, explosive run %, breakaway %) beside Skills (yards before contact, NGS efficiency, time to the line, stuffed %). In `M()`:
* `elus` — **PFF's elusive-rating formula on PFR's charting**: (broken tackles on carries + on catches) / (PFR carries + catches) × PFR yards after
  contact per carry × 100. PFR charts fewer broken tackles than PFF does missed tackles, so the scale runs lower than PFF's (a typical back ~15,
  the best ~30). PFR's charting starts in 2018.
* `expl` — carries of 10+ yards per carry; `bkwy` — share of his rushing yards gained on runs of 15+ yards; `stuff` — carries for zero or less
  (lower is better). All need 20+ carries.
* **Data**: `build_season` writes `x10` (10+ yard carries), `y15` (yards on 15+ yard carries) and `stf` (carries of ≤ 0) per player-season, the
  build's own carries (regular season, weeks 1-18, no two-point tries or kneels). The data files of 18 Oct 2026 were patched from nflverse's
  play-by-play with the same definitions (every one of the 6,544 player-seasons' carries and yards matched the build's exactly, 2026 cut at the
  build's last game) and `index.js` got `rk`; the next build writes all of it itself.
* **What they're worth** (every back's 100+ carry season 2016-25, 271 back-to-back pairs; scratch `fbdyn/rbstudy.py` in the baseball session's
  scratchpad): the elusive rating +.32 with points per opportunity and +.37 with rushing points over expected this season, repeats at r .29;
  explosive runs +.47 / +.62, repeats .27 (with yards per carry the best of these at next season's rushing points over expected, +.24);
  breakaway % +.37 / +.58, repeats .30; stuffed % −.23 / −.27, repeats .27; broken tackles per carry +.23 / +.30, repeats .20. Beyond this
  season's FP / G none of them adds to next season's (partial r ≤ .07). The tooltips and the note under the bars say so.

## Weighted opportunity (Sean, 20 Oct 2026: "add in fantasy football opportunity measures too for both WRs and RBs and TEs That like weight their opportunity")

Leaders has a **Weighted opportunity** group right after Usage — RB: WO/G · WO% · HVT/G · HVT% · RZ Opp% · GL%; WR / TE: WO% · RZ Opp% · EZ Tgt% —
and the player page a **Weighted opportunity** section of bars (a back's under Opportunity, his Efficiency moving to the right column; a
receiver's at the top of the right column). The season table has **WO%** before xFP/G (not for QBs) and Dynasty carries WO% (WR / TE) and WO/G ·
WO% (RB). In `M()`:
* `wog` — weighted opportunities per game: carries + `WO_K` × targets, `WO_K` = 2.5. An RB's target is worth 2.49 of his carries by xFP
  (1.52 PPR against 0.61, 2016-25), and 2.5 is also the weight that best predicts a back's next-season FP / G of every one tried from 1 to 5.
* `wos` — weighted opportunity share: his carries + 2.5 × targets over his team's in his games (`tmc` / `tmt`), so it needs no new data.
  Sharing out the team's xFP instead was tried — identical at next season's points — and this is the simpler one.
* `hvtg` / `hvtp` — high-value touches (catches + carries inside the 10, Ben Gretch's) per game and as a share of his touches.
* `rzs` — his share of his team's targets + carries inside the 20; `gls` — of its carries inside the 5; `ezs` — of its end-zone targets (air
  yards reaching the goal line).
* **Data**: `build_season` writes `c10` (his carries inside the 10) and, from team-week totals over the weeks he played (as `tmt` / `tmc`),
  `tmrzt` / `tmrzc` (the team's red-zone targets / carries), `tmglc` (carries inside the 5) and `tmezt` (end-zone targets). The 2016-25 files
  of 20 Oct 2026 were patched from a local run of the build itself on those seasons (every player matched and agreed on every field the two
  share); 2026 gets them from the next update run. A file without them shows "–" for HVT, RZ Opp%, GL% and EZ Tgt%.
* **What they're worth** (every qualified 2016-25 season — 1,141 receiver, 501 tight-end and 608 back seasons — against that season's FP / G,
  the same stat the next season and next season's FP / G with 6+ games; scratch `fbopp/py/study.py` in the baseball session's scratchpad):
  WO/G is the best volume measure of a back's next season, r .63 against .62 for xFP/G and .59 for carries + targets (repeats .65). WO%
  reads .68 / .71 / .62 (WR / TE / RB) at next season's FP / G, level with xFP/G, and repeats at .72 / .73 / .65. For wide receivers weighting
  targets by depth doesn't help: targets per game .68 at next season against .65 with air yards weighted in (tight ends gain .005 at best). HVT/G .84 with this season's
  points, .55 with next, repeats .62; HVT% repeats .73 (the steadiest of these) but says nothing about points on its own (.10). RZ Opp% .52 /
  .59 / .53 at next season, repeats .52 / .53 / .59; GL% .37, repeats .47; EZ Tgt% .41 / .53, repeats .50 / .44. Next season's FP / G follows
  this season's FP / G best of all (r .72 / .74 / .67), and xFP/G adds nothing to it. The tooltips and the note under the bars say so.

## Dynasty (Sean, 18 Oct 2026: "for WRs I want like target share tprr yprr and I also want a dynasty view of that so I can look at rookies across years second year guys across years etc")

Target share, TPRR and YPRR were already Leaders columns and player-page bars; the **Dynasty** page (`#dynasty`, `dynasty()` in `fb.js`, last in
the nav) lays every season out by the player's year in the league. **Career year** = the season − `rk` + 1 (`rookieYr`). Controls: WR / TE / RB / QB,
**Rookies · Year 2 · Year 3 · Year 4 · Year 5+ · All** (All adds a Yr column), draft round (all, 1, 2, 3, 4-7, undrafted), a season (all, or one
class), and a minimum (100 routes for WR / TE, 50 carries + targets for RB, 150 dropbacks for QB; pro-rated for the season in progress). Columns:
Season, Tm, Age (1 September), Draft (round · overall pick, UDFA), then WR / TE: G, Rts, Route%, Tgt%, TPRR, AY%, aDOT, WOPR | YPRR, Y/R | xFP/G,
FP/G; RB: G, Snap%, Car%, Tgt%, Opp/G | YPC, RYOE/att | Elusive, BrkT/Att, YAC/att, Expl%, Breakaway% | TPRR, YPRR | xFP/G, FP/G; QB: G, Att,
Cmp%, EPA/db, CPOE, Sack% | Car/G, Rush xFP/G | xFP/G, FP/G — and **Next season** (G, TPRR / Opp/G / EPA/db, FP/G: what he did the year after;
a row of the last finished season shows the season in progress so far). Every column sorts (per position, `S.dySort` / `S.dyDir`); the sorted
column is coloured against **the same career year in every class** at the minimum (the season and round filters only narrow what's listed),
so a 2026 rookie is placed among every rookie since 2016. An Average row; a name opens his page on that season (`S.pseason`). It loads every
season's file (`ensure` for each, ~6.6 MB before compression). Defaults: WR / TE by TPRR, RB by the elusive rating, QB by EPA / dropback.
**What carries into next season** (the box under the table, `DY_FIND`; scratch `fbdyn/dyn.py` / `dyn2.py`: every WR / TE season with 100+ routes
and RB season with 50+ carries + targets 2016-25 whose next season had 4+ games): his own FP / G is the best guide at every stage — r .69 from a
rookie WR's year to year 2 (179 rookies), .63 for tight ends, .65 for backs, ~.75 from year 2 on. Next for rookie receivers: target share .62,
WOPR .60, YPRR .58, TPRR .52. On top of his FP / G, draft capital adds the most for a rookie (partial r −.25 WR, −.34 TE, −.26 RB: earlier picks
beat their rookie line the next year), then youth and YPRR for receivers and RYOE for backs; TPRR, target share and the backs' elusive rating /
broken tackles add little or nothing.

**The phone header** (superseded 23 Oct 2026 by the ☰ Menu — "The baseball dress" at the end) carried six pages: the search box sat in the pages' row (`header()` puts it in the nav, pushed right on a desktop),
so on a phone the pages and the search wrap into two lines — Leaders · Teams · Role Watch · Backfields · Coaches over Dynasty + the search —
the same height as before. `.split > div` has `min-width: 0`, so the build-up tables scroll in their own boxes on a 320px phone instead of
pushing the page sideways (an old bug).

**No white in a table's bounce** (Sean, 18 Oct 2026: "For the football site and basketball site can you get rid of the like white stuff that
comes when you scroll and it gets bouncy on a table"): an iPhone rubber-bands a scrolled table box past its edge and showed the box's white
there. Every `.tbox` is `overscroll-behavior-x: none` (no sideways bounce; the page never scrolls sideways, so nothing is lost). A tall box
(`.tbox.tall`, 72vh) keeps handing a vertical swipe to the page at its ends — on a phone its bottom rows sit below the first screen, so
`overscroll-behavior-y: none` would strand them — and its own ground is painted to match the gap a bounce opens: the band's blue on the top
half, the blue of a totals row on the bottom half when the table ends in one (`:has(tbody > tr.tot:last-child)`), else the rows' white;
clipped to the padding box over the old surface, so every table draws exactly as before at rest (checked pixel for pixel, light and dark).
The basketball site has the same rules.

**No table bounce on a phone at all** (Sean, 20 Oct 2026: "On the football site can you get rid of the table bouncy effect on mobile";
**superseded 23 Oct 2026** — the list pages stand and their box is the one scroller, with `overscroll-behavior: none`, as the baseball's
are; the floating header copy and the tall box are gone — "The other list pages", at the end):
the colouring above still let a tall box rubber-band. On a touch screen or a window 640px or narrower (`@media (pointer: coarse),
(max-width: 640px)` in `fb.css`) a tall table is now its full height (`max-height: none`), so its rows scroll with the page and the box only
slides sideways, which doesn't bounce. The column names stay in view through a copy: `table()` wraps a tall box in `.twrap` with
`floatHead()` before it — a `.fhead` holding a clone of the `<thead>` in a sideways scroller (`.fhclip`), sticky to the page at
`--toph` (the site header's height, kept by a ResizeObserver on `.top`). It's the header's height tall and the box is pulled up under it
(`margin-top`), so at rest the copy covers the real names exactly and at the table's foot it leaves with the table — a negative margin on
the sticky copy itself let it hang past the foot. A ResizeObserver on the table and box sizes the copy (a `colgroup` of the real names'
widths, `--fzw` for the frozen Player column) and the two scrollers keep each other's `scrollLeft`. A tap on the copy clicks the real
name; when the copy was pinned (the page down in the rows), the re-sorted table's top is brought back under the header (`floatSorted`).
A desktop draws no copy and keeps the 72vh box scrolling inside, pixel for pixel as before (checked at rest and scrolled). The page itself
still has an iPhone's usual bounce at its very top and bottom.

**Old team codes** (found 18 Oct 2026 building the Dynasty page): the snap counts keep OAK (through 2019) and SD (2016) where the play-by-play
uses LV and LAC for every season, and the build took a player's team from the snap counts — so the 2016-19 Raiders and 2016 Chargers matched
no team-week totals (no target, carry or air-yard share, no route %), their pages linked to no team page or coaches, and Role Watch, which maps
the ADP files' OAK / SD the same way, found none of them in the drafts. `OLD_CODES` maps the snap counts' team and opponent (and the games
list's, as `team_seasons` already did); the next build files them as LV / LAC with their shares. Checked on a 2018-20 build: only those teams'
team fields and the opponent codes in other teams' week rows change.

## The baseball dress — the colour options, the header and Settings (Sean, 23 Oct 2026: "make the site look and function exactly like the
baseball one in terms of like formatting and table formatting and whatnot and color options")

The chrome is the baseball site's, written against its tokens so every colour scheme and dark mode come along. What lives where:
* **`themes.js`** — the baseball site's `themes.js` ported: the same twelve schemes with the same tokens and names (Titans the default, the
  four Jets schemes `flat`), light-or-dark, the mobile / desktop layout switch (`data-view` on `<html>`, the viewport meta swapped for
  "Desktop on a phone"), `--ink-day` (the light palette's ink, in dark mode too — the type of every white box on the band) and
  `--band2-ink` (the type set straight on the band, picked by contrast), the Google Fonts link (Barlow Condensed, Source Sans 3, Roboto
  Condensed 700 for the bars' digits), `window.FB_THEMES` / `FB_TABLES` (`html.tsans` for the Classic tables) / `FB_DEFAULTS`. It loads
  **first in `<head>`, before `fb.css`**, a plain script, so the scheme's tokens are inline on `<html>` before the first paint; `index.html`
  has no fonts link of its own any more (`apply()` makes it, and rewrites `<meta theme-color>` to the band). **The localStorage keys are
  `fb.scheme` / `fb.theme` / `fb.view` / `fb.font` / `fb.tables`** — both sites live on `seanvarg13.github.io`, one storage origin, so the
  baseball site's `draft2027.*` keys would otherwise be shared; there are no one-time migrations (nothing to migrate) and no `defaults.js`
  (the defaults are inline; the baseball "Make my choices the site default" button isn't here). `tools/publish.py` stamps it (`LOADED`).
* **`fb.css`** is one sheet: a `:root` block carrying every token the baseball stylesheet reads at Titans' resolved values (the fallback for a
  device where the script fails), the dark set twice (`@media (prefers-color-scheme: dark) :root:not([data-theme="light"])` and
  `:root[data-theme="dark"]`), a few derived tokens the baseball sheet mixes inline (`--edge` the table frame at ink 45%, `--grid`, `--band-dk`,
  `--lit`, `--lift` / `--boxsh` / `--popsh` — the only shadows), then the chrome at the baseball site's computed values: body 500 13px
  Source Sans 3 on `--ground`; the sticky header on `--band2` with the 3px `--stripe-line` rule, every page a 32px white boxy button in 600
  17px Barlow Condensed writing in `--ink-day`, the current one filled `--ink-day` with white type (its edge `--ink`, so it shows in dark
  mode), the 200px "Find a player…" box with its hits list; `.btn` / `.tbtn` / `.pill` / `select.sel` as 36px white rail-edged lifted boxes,
  `.seg` buttons in the condensed face with the lift on the segment as one piece, pressed = `--btn` with `--btn-ink`; inputs 1px `--hair`;
  `h1.ttl` 700 26px condensed over a 2px `--stripe-line` rule, `.note` 500 12px muted. **Every phone rule keys on `:root[data-view="mobile"]`,
  not a media query** (the Layout switch depends on it); the one media query left is the tables' floating-header block, which is the tables
  pass's. **Never read `--band` for the blue** — Titans makes that old baseball token white; the band is `--band2`. `[data-flat]` (the Jets
  schemes) takes every outline off, writes white buttons in `--flat-ink`, makes the current page a bare white word and fills a stand-alone
  button / select with the band colour idle (pale while pressed). The table rules (`table.br`, `.tbox`, the player band, the bars, the card
  tabs) are the same as before with the tokens renamed — the tables and player passes dress them.
* **The header** is Leaders · Teams · Role Watch · Backfields · Coaches · Dynasty · **Settings** with the search at the right (`PAGES` in
  `header()`); `aria-current="page"` marks the page. **On a phone** the line is the search (32px, 16px type so iOS doesn't zoom) and a
  "☰ Menu" button (`.navtog`); open, the pages are a two-column grid of 42px buttons under it (`body.navopen`; Settings takes the last row
  alone), closing on a pick, a hash change or a tap elsewhere. "/" focuses the search. `route()` sets `body[data-page]` (the Settings card
  keys on it) and the tab title.
* **Settings** (`#settings`, `#settings/<tab>`; `settingsPage` in `fb.js`, `#pboard`): one white card with three tabs across the top in the
  Filters-button dress (a tab is a link, so Back works) — **Stat glossary** (every `METRIC` with a tooltip, in the lists' column order, WR / TE
  then RB then QB; the counting stats get a line from `GLOSS_X`; the data and credit line once at the foot), **Appearance** (the baseball
  rows: Colour scheme swatches with the banner word "Sean's Football", Light or dark, Layout, Tables — Baseball-Reference / Classic, Font,
  Site default with "Follow the site default"; no wOBA scale or Sync — those are baseball's) and **How this page works** (the colour key with
  the five-swatch scale, then a paragraph per page). "Through week N · 2026" at the foot from `FB[CUR].meta.through`. A pick re-renders the
  page through `route()`.
* **Checked**: `fbcheck.cjs` (the dress scratch folder's page check: every page, phone and desktop, light and dark) ALL OK; the header, the
  phone menu and the Settings page shot under Titans and Jets in both modes and matched against the baseball crops by computed style —
  the page buttons, tabs, segments and headings read the same values. Found on the way: a segment that doesn't fit a phone now wraps
  (`:root[data-view="mobile"] .seg`) and a long count line wraps, where the Dynasty page's had pushed the page sideways.
* **The old `--stripe` token is the page ground now** (Titans makes the baseball's oldest band token white), so a red written as
  `var(--stripe)` vanishes — the RB2's red on Backfields and a coach's page, and the game log's Diff, read `var(--red)` since the
  list-pages pass. Never write a red as `--stripe`; the rule under a band is `--stripe-line`, a fixed red is `--red`.

## The Leaders page in the Leaderboard's dress (Sean, 23 Oct 2026: "make the site look and function exactly like the baseball one in
terms of like formatting and table formatting")

The Leaders page is the baseball Leaderboard, page for page (`leaders()` in `fb.js`, the "Leaders page" and "Filters dropdown" blocks
of `fb.css`): a **standing page** — `body[data-page="leaders"] main` is a flex column the height of the screen under the header, so the
page never scrolls and only the rows' box does — with, from the top: the control row (`#pagertop.ctlrow`: one **Filters** button in
the `.tbtn` dress, labelled by who's listed, "Receiver filters", "Running back filters" … with " (n)" when the season, the Everyone
switch or a hidden column group is set beyond the defaults, and the count beside it — "1–50 of 104 WRs · 2026 · through week 6 · PPR ·
71+ routes or 14+ targets", a phone's "1–25 of 104"), the title (`#lbtitle`: "Receiver Leaderboard" + the sorted column's name, "by
xFP/G", over the 2px red rule), the table in the framed box (`#bscroll.tbox.lbbox`: the column names pinned at its top, the page bar
as its last row, pinned at its foot) and the note under it (`.lbnote`, a desktop only). `#board` is `fit-content` and centred, so the
button, the title and the box share a left edge (a QB table sits in the middle of the page).
* **The dropdown** is the baseball's `#pop`: one element `popEl()` appends to body, hung 6px under the Filters button by `placePop()`
  (560px wide on a desktop, 8px in from each side on a phone; one height whatever tab is open, never under 300px), the tabs across its
  top (`LB_TABS`: Position · Season · Stats · Table format), the middle scrolling, a Clear link in the foot where one applies.
  **Position** is a segment of WR · TE · RB · QB; **Season** a year pill (`pillSelect` → the fixed `.ddmenu` list, `ddOpenOn` /
  `ddPlace` / `ddClose`, the baseball's) and a Qualified only / Everyone segment; **Stats** a tick per column group (`S.lbHide[pos]`,
  the group's stats named under it — a tick hides or shows the group's columns, and a sort left on a hidden group falls back to the
  default); **Table format** the Baseball-Reference / Classic switch, the same `FB_TABLES` as Settings ▸ Appearance. Every control
  redraws the list at once and the dropdown stays up (`POP.open`; `S.lbTab` remembers the tab, so the button reopens on it); ×, a tap
  outside or a page change close it; **Escape cancels** — `filterSnap()` is taken at `openPanel` and put back by `closePanel(true)`
  (position, season, who's listed, the hidden groups, the tables' dress). The old WR/TE/RB/QB segment, season select and Qualified
  only button are gone from the page.
* **Pages**: 50 a page on a desktop, 25 on a phone (`lbSize()`; `S.lbSize` once picked, 0 = All), `S.lbPage` (back to 1 on any change
  of position, season, sort or filter). The page bar (`#pagerbot.pagebar`, `pageNav()`) is ‹, five fixed slots, › of 30px buttons (26
  on a phone) — the arrows never move — and a native Per page select of 25 / 50 / 100 / All. The last page closes with a 23px strip
  in the over-header's blue (`tr.lbgap`) and the **Qualified avg** row on the band ("Qual. avg" on a phone). A redraw of the same
  page (a tick in the Stats tab) keeps the box's scroll: `route()` notes it in `LB.keep` before clearing `main`.
* **The table** is `table.br` in the one dress every table on the site now wears (the "one table dress" block of `fb.css`, written from
  the baseball's computed styles — tables.md): 12px `--body` at 500 in 23px rows with 3px of side padding, column names 700 white
  centred on `--band2` with the over-header a shade deeper (`--band-dk`), gridlines top and right at ink 16% (`--grid`), the 2px
  `--stripe-line` rule at a group's end and down the frozen Player column, Rk / Player sticky (`.fz` / `.fz2`, `--fzw` measured), the
  sorted column's cells filled by `paint()` and bold, the lit column name (`--lit`, no arrow, no rule), totals on the band in bold
  white, the box with the ink-45% edge (`--edge`), the surface and the soft shadow (`--boxsh`); `html.tsans` (Classic) is 13px in
  28-30px rows; `[data-flat]` drops the box's edge. A value equal to the best among the qualifiers reads **bold italic** (B-Ref's
  league leader; not G, and not when more than three share it). On a phone the box is 12px in from each side, the over-header is
  hidden, the column names are a 44px row level with the page bar, and a name ellipsises at 116px. The other list pages wear the same dress on the
  same scaffold since the pass after this one ("The other list pages", at the end).
* **The heat scale is the baseball's, verbatim** (`heat()` / `paint()` in `fb.js`, from the tables scout's heat.js): Savant's blue →
  pale teal → red blended in CIE Lab, clamped at the 5th / 95th and flat from the 45th to the 55th, white digits when the fill's
  luminance is under 0.35 (the reds from ~the 74th, the blues from ~the 29th), near-black `rgb(21,24,26)` otherwise. The old straight
  sRGB blend matched it at 0 / 50 / 100 only and flipped its ink elsewhere. `pctOf` is the baseball's `insertPct` (ties at half,
  1-based over n + 1), so a cell reads the same on both sites — a point at most from the old formula, on the bars too.
* **Not changed on purpose**: the column order is Sean's `COLS` (Fantasy last), so the default sort, xFP/G, sits at the right of the
  table and off a phone's first screen; the baseball's headline column is right after the name. Moving the Fantasy group first (or
  pinning the sorted column) is a one-line change in `leaders()` if he wants it. The Leaders note is hidden on a phone, as the
  baseball's is; the FTN credit stays in the tooltips and the glossary's foot.

## The other list pages in the Leaderboard's dress (Sean, 23 Oct 2026: "make the site look and function exactly like the baseball
one in terms of like formatting and table formatting and whatnot")

Teams, Role Watch, Backfields, Coaches and Dynasty are the baseball Leaderboard's shape now, on one scaffold with Leaders (`listFrame`,
`filtersBtn`, `count`, `boxOf`, `keepBox`, `freeze`, `ranker` and the generic `popBody` in `fb.js`, before the Leaders section; the
"list pages" block of `fb.css`): **a standing page** — `body.lst` (set by `route()` for the six, `LIST_PAGES`) makes `main` the screen's
height under the header, so the page never scrolls and only the framed box does, pinned column names and all, with
`overscroll-behavior: none` on both axes (the baseball's answer to an iPhone's rubber-band; the 20 Oct floating header copy, the tall
box and its bounce-colouring are gone — `table()` takes no `tall` any more) — holding, from the top, `section#board` (fit-content and
centred on a desktop, so the control row, the title and the box share a left edge):
* **The control row** (`#pagertop.ctlrow`): one **Filters** button in the `.tbtn` dress labelled by who's listed — "Team filters",
  "Running back filters", "Head coach filters", "Receiver filters" — with " (n)" for the filters set beyond the defaults, and the count
  beside it ("32 teams · 2026 · through week 6 · PPR · last 4 games", "97 RBs with 2+ games · 2026 · after week 6", "74 coaches · 2+
  seasons as head coach", "224 WRs · rookies · every class · 100+ routes"; a phone's is short: "32 teams", "97 RBs"). Backfields has one
  choice, so a **season pill** (`seasonPill` → the fixed `.ddmenu` list) stands in the button's place.
* **The title** (`#lbtitle`): "Teams", "Role Watch", "Backfields", "Coaches", "Dynasty" over the red rule, the sort beside it in grey
  ("by All four xFP/G", "Running backs · by vs drafts", "head coaches · by Car%", "Rookies · by TPRR"), and at the right **More about
  these numbers** ("About" on a phone, `.fxmore`): the page's explanation folds under the title (`#board > .fxnote`, `ABOUT[page]` per
  visit, 9em at most and scrolling; the box gives up the room while it's open — the baseball Movers' pattern), and on Coaches and
  Dynasty the **findings** ("What follows a coach", "What carries into next season", `.findings`) fold with it. Nothing sits under a table.
* **The dropdown** is the one `#pop` with a spec per page (`POP.spec = { page, tabs, keys, draw }`, set at the top of each page function;
  `popTab` remembers the tab per page in `S.popTab`; `filterSnap` / `closePanel(true)` put the spec's `keys` back on Escape; the **Table
  format** tab (`TABLE_TAB`) is the same on every page): **Teams** — Season · Games (Season / Last 4 / Last 8); **Role Watch** — Position
  (RB · WR · TE) · Season (the year pill and an "After week N" pill); **Coaches** — Coaches (Head coaches · Coordinators · All staff, and
  **Find a coach**: typing narrows the list in place without a redraw, so the box keeps focus, `S.coachQ`) · Minimum (min seasons);
  **Dynasty** — Position · Year and draft (Rookies … All, All picks … Undrafted) · Season (All seasons or one, and the minimum). A Clear
  link in the foot wherever something is set. Every control redraws the page at once and the dropdown stays up (`LB.keep` puts the box's
  scroll back under the page's own key).
* **The tables** are the one dress: frozen Rk / Tm or Rk / Player (`freeze` measures `--fzw`), the over-header groups the pages already
  had, totals on the band (League avg, League 2016–26, Average (n)), the sorted column filled by its rank among the rows and bold (`ranker`,
  the baseball's insertPct), the columns a page always coloured still coloured but not bold — Teams every cell by its rank among the 32,
  Backfields Car% and Backs used, Coaches Car%, Role Watch vs drafts and Proj. On a phone the box is 12px in from each side, the column
  names a 44px row, the over-header kept (Teams' five groups name repeated columns; only Leaders drops its, `.lbbox.noover`), and a name
  ellipsises at 116px — 164px on Role Watch (`.widenm`), where the **More work** badge rides beside it in the IL badge's dress (`.rwflag`
  inside `.nmwrap`: the name gives way, the badge never does; a fixed `--red` in every scheme).
* **The detail pages** scroll as pages: a team's backfield (`#team/<TM>/<season>`: the title over the red rule with the staff beside it in
  the grey `small`, a season pill, the legend, the week-by-week carry bars in the framed box sliding sideways) and a coach's page (the
  verdict tag, his stints, the five tiles, the season table, the findings and the note under it, as before). The player page is the
  player pass's.
* **Checked**: `fbcheck.cjs` ALL OK on all 52 states (shots in the dress scratch folder's `pages/shots`), and a probe (`pages/probe.cjs`,
  `pages/shots2`) on both layouts: every tab of every dropdown, Last 4 / an earlier week / a draft round / a minimum applied and counted
  on the button, Escape reverting each page's keys, × keeping them, Clear, the About fold, a column sort, the Backfields pill, the coach
  search narrowing 103 → 3 with its focus kept, Leaders' Stats tab still ticking, and the Jets, Classic and dark looks. Not done: the
  baseball Pitching+ board's phone "Filters (n)" panel of labelled pills — these pages use the one dropdown everywhere, as Leaders does.

## The player page in the baseball's dress (Sean, 23 Oct 2026: "make the site look and function exactly like the baseball one in
terms of like formatting and table formatting and whatnot")

`#player/<gsis id>` is the baseball player page piece for piece (`player()` and the section after it in `fb.js`; the "player page" block
of `fb.css`, written from the baseball page's computed values — player.md), from the top:
* **The sticky bar** (`.pgbar.pgbar3`, `playerBar`): stuck under the site header on both layouts (`top: var(--header-h)`), the round
  headshot (`e.img`; an empty circle when the photo fails), his name in 700 28px condensed (20px on a phone, two lines at most), and the
  bio line in words with a dot before each item — "Wide Receiver · Atlanta Falcons · Age 25 · 6-4, 215 · USC · 2022 R1 #8" (`bioStrip`;
  `TEAM_FULL` / `POS_FULL`; a phone reads the codes, "WR · ATL …"; the team is a link to that season's backfield page) — and at the right
  the **season as a boxy white "2026 ▾" button** (the baseball's Raw ▾ dress; it opens the site's `.ddmenu` list of his seasons). The
  football page has no filters, so there is no Filters ▾. `bleedBar()` runs the bar out to the screen's edges with negative margins as
  wide as the page's gutter (a desktop's `min(6vw, 96px)`; a phone's 13px of padding), `stickSync()` adds the red rule (`.stuck`) once
  the band has scrolled under it, and `footSync()` paints a phone's html canvas the band's blue at the top of the page and the surface
  past its middle (`html.pgfoot`), so neither bounce shows white.
* **The band** (`.pagehead > .mplate.pbio.pbone`): the Summary alone (`summaryBlock`) — the season shown and his **Career** (every
  season of `FB_CAREER` summed) — FP/G and xFP/G as pills (`.pbchip`) painted by their percentile among the season's qualified players at
  his position (the career row placed in the same pool), then G · Tgt · Rec · Yds · TD | Car · Rush Yds · Rush TD | FPOE/G (a QB: G · Att
  · Cmp% · Pass Yds · TD · INT | Rush Yds · Rush TD | FPOE/G); the columns a phone can't fit carry `.pbx` and hide there (Tgt, Car, Rush
  TD; a back's Tgt, Rec, Rush TD; a QB's Att, Cmp%, Rush TD). The 3px stripe and its 2px shadow close the band. The old facts tiles row is
  gone.
* **The Bio box** (`.pbinfo`, `bioBox`): the band-blue "Bio" head over a red rule, 680px at most, 72px under the band (36 on a phone):
  full name, position, height / weight with the metric, college, draft ("1st round, #8 overall, 2022 NFL Draft"; "Undrafted free
  agent"), born with today's age (from `e.bd`), the team that season.
* **The season table** moved up under the Bio box (`seasonBlock`, `.sblock`): a **view switch** over it — Standard · Usage · Efficiency ·
  Fantasy (`SB_VIEWS`; `S.sbview` per device; a desktop's `.sbviews` row of buttons, a phone's one "Standard ▾" button opening the
  `.ddmenu`) — the "Season by season" title, and the table in the B-Ref dress with **Season and Tm frozen** (Season `.fz` at 0, Tm `.fz2`
  at Season's measured width, so Age slides under them and fades as it goes, `--sbage` from the box's scroll — B-Ref's) and the N Yrs
  totals on the band. **Standard** is the whole table as it was (the coaches, the counts, the fantasy line); **Usage** is Snap% · Rts ·
  Route% | Tgt · Tgt/G · Tgt% · aDOT | Car · Car/G · Car% | Opp/G · WO/G · WO% (a QB: Att · Att/G · Dropbacks · Db/G | Car · Car/G);
  **Efficiency** TPRR · YPRR · Y/R · Catch% · CROE | YPC | FP/Opp · xFP/Opp · FPOE/Opp (a QB: Cmp% · Y/A · TD% · INT% · EPA/db · CPOE |
  YPC); **Fantasy** FP · FP/G · xFP · xFP/G · FPOE/G | TD · xTD · TDOE | Rank · xRank — all from what `career.js` carries, the totals'
  rates over the sums. FP/G and xFP/G are coloured by his rank at the position that season wherever they show. A view pick redraws the
  block in place, so the page keeps its scroll.
* **The percentiles**: the centred title "2026 ▾ WR Percentiles" (`h3.pcthd`; the year a word over four light-blue dots that opens the
  season list — the same pick as the bar's button; a plain word with one season), then **Savant's charts drawn by the baseball's own
  `pctSvg`** (`pctChart` / `pctSvg` / `pctLabelW` / `statPop` in `fb.js`, the baseball code with its inputs adapted: each `BARS[pos]`
  column is a chart of sections, a row = label · value · percentile; a row with no value is skipped; a value with no percentile draws
  faded) — one SVG per column at the column's real width (a ResizeObserver redraws it; 406px on a desktop, 366 on a phone), 23px rows,
  the 20px fill with rounded ends on the flat track, the 20px bubble a fifth darker with the 2.5px ring and Roboto Condensed digits, the
  ticks / dashed rules / Poor · Average · Great drawn but hidden (the warm pass's look). A tap on a row opens the note (`.statpop`: the
  stat, his value and percentile, the tooltip, the league's middle). The old HTML bars (`.prow` / `.trk` / `.bub`) and the scale row are
  gone. The skills note stays under the charts.
* **Under the bars** (`.pbelow2`, `renderBelow`): the 3px red rule, the tab strip (`.btabs .btab`: band-filled buttons 14px apart in 700
  18px condensed, the picked one filled the deep ink — white with navy type in dark mode — xFP build-up · Game log · Backfield for a back;
  tapping the picked tab closes it, `S.ptab = "none"`), and the open tab's content in the white 860px `.btabbody` box (the one rounded
  box on the page) with its tables in the B-Ref dress. The strip keeps its place on the screen across the redraw (`tabY0`), and a
  phone's strip slides sideways with a fade unless every tab fits (`.fits`, centred). The section bleeds to the screen's edges and runs to
  the page's foot (a phone adds the home-bar inset).
* **Phone**: the bar's layout as the baseball's (headshot 50, name 20px, the bio in codes, the season button 36px), one column of charts
  12px in, the Summary's two pill columns wider, the Bio box and the season block 12px in, no sideways page scroll (checked at 390px).
* **A redraw keeps the page where it was**: `route()` holds `main`'s height through the Loading… line when the same hash redraws (a season
  pick, a tab), `player()` clears it once drawn. The season pick and the tab change go through `route()`; the view switch redraws its block.
* **Checked**: `fbcheck.cjs` ALL OK on all 52 states; London (WR), Robinson (RB) and Hurts (QB) shot on a phone and a desktop, light and
  dark, plus the bar stuck, the season list, a year pick (scroll kept), the Game log tab (the strip held still), the phone's view
  dropdown, the Age fade, a tapped bar, Jets and Classic (scratch `player/shots` in the dress scratch folder). Not built, by design: the
  baseball's Filters window and filter chips (nothing to filter here), the IL badge, Back, the Similar row, the popup off the Leaders list.

## The dress, fix round one (23 Oct 2026): what the verifiers found against the baseball site, and what moved

The baseball site was compared page for page with the dress above and every difference listed; this round closes the highs and mediums.
Where things live now, and what is still deliberately different from the baseball site:
* **A name opens his page as a popup over the list** (the baseball's `#xboard.xpop`): on Leaders, Role Watch, Dynasty and Backfields
  (`XPOP_PAGES`) a name — or the whole row on Leaders / Role Watch / Dynasty (`rowPop`, `tr.clk`) — draws `player()` into a fixed
  `section#xboard.xpop` over a `.xpopbg` backdrop (`openPlayer` / `drawPop` / `closeXPop`, `XP = { id }` while it's up); the sticky bar gets
  class `xbar` with a `button.xpopx` × in a strip over the name; ×, the backdrop, Escape or any hash change close it, and the list is exactly
  where it was because nothing redraws it. A season or a tab picked inside redraws the popup in place (`repaint()`; `renderBelow` scrolls
  whichever scroller the strip is in). `bleedBar` runs the bar to the popup's own edges (the popup's 20px / 12px padding is the bar's inset
  there, no extra 13px on a phone); the window scroll listener is `capture`, so the popup's own scroll drives `stickSync`. Every other page
  (a team, a coach, the search) goes to his page as before; a modifier-key click opens the full page in a tab. `route()` now keeps each list
  box's scroll under its key (`LB.keep[key]`), so a list redraws where it was left after a trip to a page and back.
* **The Leaders table** (`leaders()`): a **headline column** — xFP/G, a quarterback's FP/G, the default sort (`headKey`) — sits right after
  Tm, right after the name on a phone (where Tm goes last), as the baseball's xwOBA does; the other columns are whatever Filters ▸ Stats ticks
  (`S.lbCols[pos]`, an ordered list of keys; nothing = every group in its own order; `lbKeys` / `setLbKeys` / `lbGroups`, a run of one group's
  columns keeps its over-header name) with dividing lines where Table format puts them (`S.lbBrk[pos]`). Each column is a spec with its own
  `cell` and `foot`, so the rows, the gap strip and the Qualified avg row are built from one list in the header's order. Stat columns are at
  least 72px (50 on a phone; `th.stat` width) with the names wrapping in a 31px row (`.lbfit`); the Player name is left over the names; a
  desktop's frozen name ends in a hairline, a phone's keeps the red edge; no red rule over the Qualified avg row; row type 400 (names 600
  under Classic), only the sorted cell, the totals and the column names bold.
* **On a phone the sorted column moves up beside the name** on every list page: `table(groups, opts)` finds the `lit` column and, when it
  isn't already right after the frozen columns, lifts it into a group of its own after them (carrying its group's over-header name) and
  re-sorts every row's cells to match (`addRow` takes them in the groups' own order). `opts.front = false` leaves a table alone (the season
  table, the card tabs). The Leaders headline is already there, so a sort by another column fronts that one and the headline follows it.
* **The Filters dropdown on Leaders**: Position = a name search that narrows the list in place (`S.lbQ`; `POP.focus` keeps the cursor
  through the redraw its typing causes) and the four positions as `.poschk` tick labels with each one's qualifier count (one at a time
  here, where the baseball ticks several); Stats = the column sets as buttons (All and each group; a pressed, disabled Custom when the
  ticks match none), a Sort by pill, a tick per column (ticked back on, a column returns to its own place), and a foot of Done · Cancel ·
  Reset to defaults; Table format = the column order (`.olist`: ↑ ↓, Gap after, ×; no drag), then Look — Heat map (every column coloured
  by its percentile), Highlight the sorted stat, Numbers values / percentiles (`S.tbl` via `tblPref()`) — and the Baseball-Reference /
  Classic switch. The other list pages' tab is named **Tables** and holds only that switch (`TABLE_TAB`; Leaders' spec sets `ownTable`).
  The foot is a block with Clear at the left (or a `.row` of buttons).
* **The tab boxes**: each table is a `.brbox` card (`card(name, sub)`: a 14px-cornered frame, the name in the title type with a grey subline
  over a hairline). In the build-up His is painted by his place among the qualifiers on that step's own number (`rk(f)`), ± is painted on
  the cell, the Step / Piece / Wk column is frozen with the red edge, and the yellow cell hangs "Expected FP/G" off its right edge
  (`td.kexp[data-exp]::after`; the table's box `.kbox` is overflow-visible, the two cards stack (`.stack`), and a phone's card slides
  sideways to the word). The strip under the bars opens closed (no default tab).
* **The season table has no group-name row** (B-Ref's own has none): the repeated names say whose they are (Rec Yds / Rec TD, Rush Yds /
  Rush TD, Pass Yds / Pass TD) and a column's tooltip names its group; the red rules still mark the groups.
* **Settings** has four tabs — Stat glossary · Appearance · **Colour key** (`colourKey()`: the scale and what else is coloured) · How this
  page works — left-aligned, wrapping on a phone; the player strip's rules are scoped to `.pbelow2 .btabs`, so the Settings tabs keep their
  own hover and their band-blue picked tab in dark mode. The phone's "Standard ▾" view switch is the dark surface in dark mode.
* **The header**: the phone menu is three across; ✕ Close stays white while open; the current page pales on hover like the rest; the search
  box keeps its white edge (`.top .srch input` outranks the generic input rule); the flat schemes keep the lift on the band's buttons.
  The search tapped empty lists the last five players opened (`fb.recent`, `noteRecent` from `openPlayer` and `route()`), a team code or
  name ("ATL", "Falcons") lists this season's roster first, Escape clears the box.
* **Smaller**: the page bar's buttons are 30px with the rail edge on both layouts (the disabled arrows keep the darker one), Per page 600;
  a pill is 36px / 14px / 0 10px everywhere and an open pill looks no different outside the flat schemes; the current item of a pill's list
  is tinted; the tap note on a bar carries last season's value and percentile (`ensure(y − 1)` with the page); Classic is 13px on a phone
  too, with 30px rows.
* **Not done, on purpose**: `tools/publish.py` wasn't run (the stamp is the merge's job, and the rules of the round said not to); the Position
  tab ticks one position at a time; the column order has arrows but no drag.

## The name column the baseball Leaderboard's (Sean, 23 Oct 2026: "on the leaderboards or tables the player name column takes up less space than it currently does id ideally like it to be identical to how it is on the baseball site")

Every list page's name column is the baseball Leaderboard's (the "name column" rule in the list-pages block of `fb.css`, `fitNames` in `fb.js`, run by `freeze`):
* **Phone**: 116px on every list. That covers Leaders, Role Watch, Dynasty and Coaches, where the coach's name is the first frozen column (`.lbbox.namefz`).
  * A long name steps down to 13 and then 11.5px before it ellipsises, measured on a canvas, exactly as the baseball's does.
  * Role Watch's badge reads **More** on a phone (the IL badge's length) so the name keeps room; it reads "More work" on a desktop and in its tooltip. The 164px Role Watch column is gone.
* **Desktop**: at least 130px, else the widest name.
* **Teams** keeps its own width (`.nonm`), since its second frozen column is the club's code.
* The tables already stand in fixed windows that scroll inside themselves (the list-pages pass).

## Leaders opens on the fantasy core (Sean, 23 Oct 2026: "limit the like leaderboard stats to really just the stats that matter most for fantasy scoring")

`CORE` in `fb.js` (beside `lbAllKeys`) is the column list Leaders opens on when he hasn't picked his own. It sits after the xFP/G headline, or a QB's FP/G.
* **WR / TE**: FP/G · G · Route% · TPRR · Tgt% · WOPR · RZ Tgt · WO% · YPRR · sYPRR.
* **RB**: FP/G · G · Snap% · Car% · Tgt% · Opp/G · WO/G · WO% · HVT/G · GL% · RZ Opp%.
* **QB**: G · Att · Yds · TD · INT · EPA/db · Car · Rush xFP/G · xFP/G.

These are the ones that repeat and follow next season's FP / G (§ Weighted opportunity, Stable YPRR, Dynasty).

Every other column stays in Filters ▸ Stats. "Fantasy core" is the first column-set button, then All and each group. Reset to defaults returns to the core. `S.coreCols` moved every saved list to the core once.

WOPR (Josh Hermsmeyer's weighted opportunity rating) = 1.5 × target share + 0.7 × air-yard share. It is a receiver's share of his team's targets, weighted toward volume, plus how much of its downfield passing he's the target of.

## Adjusted WOPR (Sean, 23 Oct 2026: "are you able to come up with an improved version of wopr and include it?")

**aWOPR** (`adjWopr` / `AW` / `lgTv` in `fb.js`, `awopr` in `M()`) is defined as:

aWOPR = (a × target share + b × air-yard share) × √(his team's targets per game in his games / the league's)

* **Weights**: WR a 2.11 / b 0.09, TE a 1.58 / b 0.62. They sum to 2.2, as WOPR's do, so it reads on WOPR's scale.
* **The league's targets per game** is the season's position players with 40+ targets (pro-rated as `lgYpt` is), 31-36 a game across seasons.
* **Where it shows**: Leaders' Usage group after WOPR and in the WR / TE fantasy core, a player-page bar "Adjusted WOPR" after WOPR, and Dynasty's WR / TE list.

**The study** (scratch `wopr/` in the baseball session's scratchpad: every 40+ target WR / TE season 2016-25, next season with 6+ games; weights fitted on next season's FP / G, held out by season):
* **WOPR's weights are wrong for receivers.** Plain target share forecasts next season's FP / G better than WOPR (.65 vs .64), and a held-out fit puts air-yard share at 0.04 of target share's weight. For tight ends it's about 0.4, near WOPR's own split.
* **Team pass volume matters at its square root**: share × √volume beat share alone and share × volume.
* **What added nothing**: red-zone and end-zone target share, route share, TPRR on top of share, receiving-xFP share, and shrinking the share by games played.

**How it compares with WOPR**:

| | This season's FP / G | Next season's FP / G | Year to year | Half to half (share only) |
|---|---|---|---|---|
| WR, aWOPR | .90 | .66 | .73 | .58 |
| WR, WOPR | .84 | .64 | .72 | .57 |
| TE, aWOPR | .89 | .64 | .71 | |
| TE, WOPR | .86 | .63 | .71 | |

A receiver's aWOPR forecasts next season as well as xFP/G (.66). His own FP / G is still the best single forecast (.70).

## The noise stats off the site (Sean, 23 Oct 2026: "get rid of the unnecessary noise stats")

Every Leaders column was screened with the site's own `M()`. The run loaded `fb.js` headless with its internals exposed (scratch `wopr/noise.cjs` / `noise.py` in the baseball session's scratchpad), over every qualified season 2016-25. Four numbers per stat:
* year-to-year r;
* r with this season's FP / G;
* r with next season's FP / G;
* r with this season's FP per opportunity.

**Out**:
* **WR / TE**:
  * Sep, SepOE and Cushion. They are steady, but their r with any of the three points measures is at most .19.
  * Cont% and ContOE. They repeat at .20-.26 and track nothing.
  * BrkT/Rec (.29-.31, at most .15) and Drop% (.12-.23, at most .20).
  * The Separation and Skills groups went with them; YAC+ (NGS) moved into Efficiency.
* **RB**:
  * Elusive, BrkT/Att, BrkT/Rec, YAC/att and Breakaway%. They repeat at .05-.33 and none tracks points above .27.
  * NGS Efficiency, Time to LOS, 8+ box% and Stuff%: no tie to points (at most .29, mostly under .2).
  * Explosive% and YBC/att stay (.38 with points per opportunity) and moved into Efficiency.
  * The RB bars' Receiving section is TPRR · YPRR · sYPRR, since CROE / YACOE / BrkT for backs repeat at .07-.12.
* **Kept, though they don't repeat**: CROE, YACOE, YPC, RYOE, FPOE / TDOE. They explain this season's points per opportunity at .31-.82 and are the luck read.
* **QB**: nothing went; INT is a count that costs points.

**The cut runs through**: `COLS`, `BARS`, Dynasty's `DY_COLS` (RB's Elusiveness group is gone; Expl% is under Rushing), `DY_SORT` (RB by WO/G) and `SKILL_NOTE`. The glossary follows `COLS`.

**What stays in place**: `METRIC` still defines the removed keys and the build still writes their data, so bringing one back is a one-line `COLS` / `BARS` change. The glossary foot keeps the FTN credit, because the derived counts are still in `data/`. Don't bring the removed stats back unasked.

This supersedes the column lists in the Skills, Separation and Elusiveness entries above.

## The tables follow the baseball site's Appearance (Sean, 23 Oct 2026, from a phone screenshot of the baseball Leaderboard: "make the tables like spacing and everything be identical to how it is on the baseball site like this")

**The cause.** His screenshot was the baseball site's **Classic** tables (Appearance ▸ Tables): 30px rows, 13px type. The football site had its own `fb.tables` setting on his phone, still the default Baseball-Reference look (23px rows, 12px). Measured side by side on a phone, the two Classic tables already matched: row height, type, name column, title, Filters button and page bar.

**The fix.** Both sites share one localStorage origin, so `themes.js` now reads the baseball site's pick on the device whenever the football site has none of its own:
* `FB_TABLES.get()` reads `fb.tables`, else `draft2027.tables`, else the default.
* `FB_THEMES`' `get(k)` reads `fb.<k>`, else `draft2027.<k>`, for scheme, font, theme and view. Same names, same JSON encoding.
* `hasOwn` still counts only the football keys, so "Follow the site default" shows only when something was picked here.
* A pick on the football site's Appearance overrides it for this site only.

**What also changed to match the baseball Leaderboard exactly:**
* A phone's rank column is 22px (`.lbbox:not(.namefz) .br .fz`).
* `fitNames` doesn't shrink names under Classic (`html.tsans`). The baseball's `.name` size is fixed there, so long names ellipsise at full size. The step-down to 13 / 11.5px stays for the Baseball-Reference look, as the baseball site has it.

## No bounce anywhere (Sean, 23 Oct 2026: "get rid of like the bouncyness when I scroll on the mobile version and maybe this is on desktop too")

The block at the end of `fb.css`:
* **The page itself**: `html, body { overscroll-behavior: none }`. The page no longer rubber-bands past its top or foot, on an iPhone or a Mac's trackpad.
* **Every box that scrolls on its own**: the "More about these numbers" note, the Filters dropdown's middle and the pill lists (`.ddmenu`) were `contain`, which still bounced; they're `none` now. The card tabs' strip and the tab cards stop their sideways bounce.
* **Found alongside**: every `.tbox` had `overscroll-behavior: none` on both axes. So on a phone, an up-or-down swipe that started on a table that only slides sideways was swallowed, and the player page and its popup wouldn't scroll over the season table.
  * The fix: `.tbox:not(.lbbox)` blocks only its sideways bounce (`overscroll-behavior-y: auto`). The standing lists' box (`.lbbox`), the one vertical scroller on its page, keeps `none` both ways.
  * Checked headless with the wheel on a phone view (scratch `tbl/swipe3.cjs` / `pop2.cjs`): the page and the popup scroll over the season table, and the table still slides sideways. Synthesised touch gestures don't scroll anything in the headless browser, so they can't test this.
* `footSync`'s colouring of a phone's page canvas stays. It's harmless now that the page doesn't bounce.

## Free separation stand-ins, tested and left out (Sean, 24 Oct 2026: Fantasy Points' "Separation Market Share" chart, then "Do we have the ability to create our own separation metric?", "try and build the first two")

Fantasy Points' route win rate is paid hand charting of every route; nothing free measures openness on every route. Three free stand-ins were built and tested (scratch `osep/build.py` / `study.py` in the baseball session's scratchpad). The data was every WR / TE season with 40+ targets 2022-25 (389 WR, 147 TE), joined to the site's own season lines. Each candidate was scored on year-to-year r, r with this season's FP / G, r with next season's FP / G, and what it adds to next season's FP / G beyond target share + TPRR (partial r).

| | Repeats | This FP/G | Next FP/G | Beyond Tgt% + TPRR |
|---|---|---|---|---|
| Target share (on the site) | .75 | .89 | .67 | — |
| TPRR (on the site) | .68 | .78 | .61 | — |
| Open-target share | .72 | .89 | .65 | −.05 |
| Open rate | .26 | .04 | −.03 | −.09 |
| First-read share | .75 | .83 | .64 | .03 |
| TPRR vs man | .59 | .68 | .55 | .05 |
| Man edge | .21 | .14 | .18 | .07 |

The table shows WRs; TEs were the same or weaker.

* **Open-target share**: his share of his team's targets FTN charted as not contested.
  * The share is target share by another name, a shade worse.
  * The open rate (his targets that were open) is noise.
* **First-read share**: his share of the team's targets where he was the QB's first read (FTN `read_thrown`). It also restates target share; first-read targets per route and the first-read rate add nothing.
* **Man vs zone**: TPRR and YPRR against man and against zone coverage (participation's `defense_man_zone_type`, about half of pass plays, 2022-25 only — the current season's participation isn't published until the offseason).
  * TPRR vs man repeats less than his overall TPRR.
  * The edge (TPRR vs man − vs zone) is noise.

Nothing went on the site. Don't re-run these unasked. If Sean subscribes to Fantasy Points, their route win rate would be a private paste-in, as the Separation entry says.

## Neutral FP / game (Sean, 24 Oct 2026: "a way to quantify someone like Michael Wilson ... good in isolation but they play for a terrible offense", then "his ability to draw targets aka his target share would be part of himself ... run the test and build it")

**nFP/G** (`nfpg` in `M()`, `neutralOf` / `NK` in `fb.js`) is a WR's or TE's points in a league-average offense:

nFP/G = (his target share × the league's team targets per game) × (xFP per target + (his points per target with his QB's misses given back − xFP per target) × targets / (targets + 200)) + his rushing and other points as scored

* **What stays his**: his target share, and his points per target.
* **What becomes the league's**:
  * His team's targets per game in his games become the league's (`lgTv`, the same 40+ target pool as aWOPR).
  * His QB's catchable rate: the catchable targets his QB missed are given back. "Missed" is FTN's `is_catchable_ball` against what his position draws at his depths (`xcat`); each is priced at what a catchable target at that depth is worth (`vcat / ftgt`).
* **Why per-target points are pulled toward expected**: what he does with a target is mostly luck over a season, so it moves toward xFP per target by targets / (targets + 200).
* **Seasons before 2022** have no catchability charting, so they have no QB step.

**Data**: `contested()` in `tools/build_fb.py` also writes `fcat` (catchable targets), `xcat` and `vcat`, using the same air-yard bands and 30-target shrinkage as `xcnt`. `load_ftn` reads `is_catchable_ball`. `data/fb-2022…2026.js` were patched with `--patch-skills` the same day. Only those three fields were added; nothing else moved.

**Where it shows**:
* Leaders' Fantasy group after FP/G, and the WR / TE fantasy core after FP/G.
* A "Neutral FP / game" bar in the player page's Fantasy section.
* A **Neutral FP/G** tab on a WR / TE page (`neutralTab`), a build-up from FP / game:
  * Target share (his) — a display row, it stays.
  * Team pass volume ±, then QB accuracy ±.
  * Points per target, regressed ± → the yellow "Neutral FP/G".
  * A note saying what his offense adds or costs.

**The test** (scratch `osep/neut.py` / `ntest2.py` in the baseball session's scratchpad: every WR / TE season with 40+ targets 2022-24 against the next, 251 WR / 94 TE pairs). Read next season's FP / G:

| | FP/G | xFP/G | nFP/G |
|---|---|---|---|
| WRs who changed teams | .62 | .69 | .69 |
| All WRs | .69 | .69 | .68 |
| All TEs | .60 | .57 | .61 |

* With full conversion credit it read .66 for WRs who changed teams.
* With no conversion credit: .70 for movers, but .67 overall.
* k 200 was the best balance of 50-400.

Michael Wilson 2026: 11.9 FP/G → 14.0 nFP/G. Arizona's pass volume takes 1.8 off at a neutral offense, his QB's catchable rate (64% vs 70%) gives back 1.4, and his poor conversion over six games regresses +2.5.

**Per route** (Sean, 24 Oct 2026: "this exact stat but on a per route basis too"): **nFP/RR** (`nfprr` in `M()`).
* **Formula**: his targets per route × his neutral points per target (`neutralOf(p).npt`: his QB's misses given back, regressed by targets / (targets + 200)). Receiving only, so team volume drops out.
* **Where it shows**: Leaders' Fantasy group and the WR / TE core after nFP/G, a "Neutral FP / route" bar, and a Per route table in the Neutral FP/G tab (Targets / route % (his), FP / route, Neutral FP / route, his against the qualifiers' average).
* **The test** (scratch `osep/nrr.py`, the same pairs):

| | Repeats | Next FP / route | Next FP / route, movers |
|---|---|---|---|
| nFP/RR | .66 | .60 | .60 |
| Receiving FP / route | .58 | .58 | .54 |

  It is level with TPRR and xFP / route. Tight ends are weaker throughout: .46 repeat, .40 next.

## Running backs: EPA and neutral FP / G (Sean, 24 Oct 2026, of a chart of backs' total EPA against touches: "an rb stat like this, and something like this that can in a similar fashion isolate the rb from the offense (like offensive talent around him, OL, coaching, etc) and then also like a +/- or on/off split type thing too")

**EPA** (an **EPA** group on Leaders' RB table, after Efficiency, and on the RB player page's bars): **EPA** (`tepa`, total on his carries and
targets — a target's EPA whether it was caught or not, as the chart counts it), **EPA/Tch** (`epatch`, over carries + catches, the chart's
per-touch) and **EPA/Car** (`epac`). Build: `epa_of` / `epa_all` in `tools/build_fb.py` write `epar` / `epat` per player-season (nflverse's
`epa` summed over the build's own carries and targets); `--patch-skills` now reads every season's play-by-play and writes them too (how
2016-2026 got them on 24 Oct 2026 — only those two fields changed).

**Neutral FP / G for backs** (`neutralRb` / `lgRbVol` / `NRK` in `fb.js`; the RB Fantasy group, the bars, the RB core after FP/G, and the
player page's **Neutral FP/G** tab, `neutralRbTab`): his carry share and target share stay his; his team's carries and targets a game in his
games become the league's (the season's backs with 90+ carries + targets, pro-rated); his rushing per carry becomes xFP per carry + 0.1 ×
his NGS rush yards over expected per carry × carries / (carries + 200) — the touchdowns and yards his line and play-calling handed him drop
out; his receiving per target is regressed as a receiver's (k 200). The tab steps from his FP/G through team run volume, team pass volume,
rushing and receiving to the marked neutral number, with an EPA table and a note under it.

**What the study found** (scratch `rbiso/` in the baseball session's scratchpad; every back with 100+ carries 2016-25, and 90+ carries +
targets for the neutral number, 421 next-season pairs, 97 who changed teams):
* EPA per touch describes the season (r .72 with FP per opportunity, .34 with next season's FP/G) but repeats at .28 and for movers at .04;
  rush EPA per carry .19 / .02. Every attempt to isolate the back's EPA — situation-expected EPA, opponent-adjusted, teammate-relative, a
  ridge model of rusher + offense + defense — repeated at .11-.18 and followed nothing to a new team (≤ .01). NGS RYOE per carry travelled
  (.33 for movers), and rush FPOE per carry a little (.17).
* Neutral FP/G for backs reads next season's FP/G at r .47 for movers (FP/G .47, xFP/G .45) and .60 overall (FP/G .65): a tie for movers,
  behind overall. It shows the offense's effect on his points, not a better forecast; the tooltip and the tab's note say so.
* **On / off** (his team's offensive EPA per play with him on the field against off it, from participation, 2016-25): repeats at r .14 and
  for movers .17; rush EPA on − off .04. Noise — not on the site; Sean can have it anyway if he asks.

## Passing xFP (Sean, 6 Nov 2026: "Can we lock in on the fantasy football site. I really want to create some accurate models as well as just include very very useful stats")

Every pass attempt is priced like a target or a carry: `passes()` / `pfeat()` in `tools/build_fb.py` — attempts only (sacks, spikes and two-point
tries out), the label passing points (yards / 25, 4 a TD, −2 an INT), the features the throw's air yards (and a flag when missing), yard line,
down, distance, side of the field (a throwaway's own code), shotgun, the target's position (none for a throwaway), score difference, seconds
left in the half and no-huddle; `fit_price(..., lo=-2)` leave-one-season-out and anchored per season like the others, plus an expected-TD and an
expected-INT model. A QB's season carries `xp` (passing xFP), `xtp` / `xip` (expected passing TDs / INTs), `ay_p` (air yards on his attempts);
the week rows gained **`xp`** (appended to `meta.wfields`), and `career.js` rows carry `xp xtp xip`. In `fb.js` `passX(p)` (= `xp`, else his
actual passing points on a file built before) is a QB's passing share of xFP everywhere: xFP/G, FPOE/G, the season table, the Teams page
(the week's `xp`). New metrics (`M()`): **Pass xFP/G** `pxg`, **Pass FP/G** `pfpg`, **Pass FPOE/G** `poeg`, **xFP/Att** `xpa`, **FP/Att** `fppa`,
**Pass TDOE** `ptdoe`, **aDOT** `adotp` — Leaders' QB table has a Passing xFP group (Pass xFP/G and Pass FPOE/G in the fantasy core) and the
player page a Passing xFP section of bars. The QB **xFP build-up** is League QB → Attempts / game → xFP / attempt → Carries / game → xFP / carry
(the yellow xFP / G), then Passing TDs over expected, Interceptions vs expected and Passing yards over expected, then the rushing TD and yards
over expected; "Where the gap comes from" gets Passing TD / Interceptions / Passing yards rows.

**What it's worth** (scratch `qbx/` in the baseball session's scratchpad: every QB season with 200+ attempts 2016-25, 345 seasons, 228
back-to-back pairs): passing xFP / G tracks this season's passing FP / G at r .82 (xFP / attempt vs FP / attempt .72; the game-state features
took it from .79 / .65). **Unlike a receiver's, a QB's passing points over expected repeat** — FPOE per attempt year to year r .32, FP / attempt
.38, xFP / attempt .34 — so the passing skill is real, and next season's FP / G follows this season's actual passing points (r .50) more than
its xFP / G (.41); a fit of next season on both gives xFP no weight. So for QBs xFP is the opportunity read (how much and how deep he throws) and
Pass FPOE is the skill, not luck.

## Team environment (Sean, 6 Nov 2026: "Team environment", from a list of stats to add)

Teams ▸ Filters ▸ **View: Environment** (`S.tmView`, `teamsEnv()` in `fb.js`) shows each offense's environment for the season or its last 4 / 8
games: **Scoring** — Implied (the Vegas implied team total, (total ± spread) / 2, averaged over its games), Next (the coming game and its implied
total — the games list carries the next week's line), Pts/G, EPA/play, RZ/G (drives reaching the 20), RZ TD%; **Volume and tendency** — Plays/G,
Pass% (neutral: 1st / 2nd down, win probability 20-80%, outside the last two minutes of a half), PROE (nflverse's `pass_oe` over those plays),
Sec/play (neutral pace, snap to snap on a drive, 0-60 s); **Blocking** — Sack%, Hit% (QB hits incl. sacks per dropback, the free stand-in for
pressure), Line yds (Football Outsiders' adjusted line yards per RB designed carry), Stuff% (RB carries ≤ 0). Each cell coloured by rank among the
32, lower-is-better turned over. **Data**: `team_env()` / `ENV_F` in `tools/build_fb.py` write `data/env.js` (`window.FB_ENV = {f, s: {season:
{team: {w: [per-week sums by f], nx: [week, opp, implied]}}}}`, ~420 KB, loaded with this view only). **What they're worth** (scratch
`qbx/envstudy.py`, every team-season 2016-25; year to year / with this season's team skill-position FP / G / first half's → second half's FP / G):
implied total .60 / .86 / .51, EPA / play .39 / .83 / .51, red-zone trips .32 / .79 / .43, neutral pass rate .40 / .57 / .26, PROE .39 / .54 / .26,
sack rate .34 / −.58 / −.32, line yards .35 / .34 / .19, plays / game .24 / .45 / .17, pace .43 / −.23 / −.13, RZ TD% .11 / .56 / .26. A week's
implied total tracks that week's team skill FP at r .42 (5,278 team-weeks). OL pass / run block win rates (ESPN) and PFF grades aren't free.

## Trends (Sean, 6 Nov 2026: "Weekly usage trends")

**Trends** (`#trends`, `trendsPage()` in `fb.js`, in the header after Role Watch; Filters ▸ Position WR / TE / RB) lists every player with 5+ games
this season (a game = 5%+ of the snaps) by his **last three games against his games before them** for each share — WR / TE: Snap%, Route%, Tgt%;
RB: Snap%, Opp% (carries + targets over the team's), Car%, Tgt% — each with **Before · Last 3 · Next 4 · Δ**. Next 4 = a + b·Before + c·Last 3
(`TR_FIT`), Δ = Next 4 − Before; a **Rising** / **Falling** badge (`.rwflag`, `.down` blue) when the main share's Δ is 2.5+ points of target share
(WR / TE) or 4+ of opportunity share (RB) (`TR_MAIN` / `TR_FLAG`). The player page (not QBs) has a **Usage trend** tab (`usageTab`): the main
share by week as bars, the three-game rolling line in red, the next four's projection dashed, and a week table with Before / Last 3 / Next 4 rows.
The weekly shares are computed in the app (`usageWeeks`, `trTeamTot`): the team's targets and carries summed from every player's week rows,
its dropbacks from `data/env.js`. This season's routes are the build's estimate (snap share × team dropbacks), so Route% follows Snap% until the
season's participation is published.

**The fit** (scratch `qbx/trend.py`: every 2017-25 player-season at every week with 2+ games before the last three and 3+ of the next four
played, 18,067 windows), weight on Before / Last 3, r at the next four (Before alone / Last 3 alone / both), the median share of a one-sd jump that
held: WR snap .18 / .65 (.70 / .80 / .81), route .17 / .66 (.71 / .81 / .82, 87% held), target .37 / .48 (.76 / .78 / .81, 52%); TE route .27 / .63
(.83 / .87 / .88), target .47 / .46 (.81 / .82 / .85); RB snap .24 / .60, opportunity .32 / .58 (.81 / .85 / .87, 60%), carry .27 / .62, target
.41 / .39. Playing time follows the last three games; target share is half signal, half noise.

## Projections and Schedule (Sean, 6 Nov 2026: "Rest-of-season projections" and "Strength of schedule")

**Schedule** (`#schedule`, `schedulePage()`): View **Remaining schedule** — each offense's games left and, per position, its remaining opponents'
average matchup factor ("Rest") and the same over weeks 15-17 ("Wk 15-17"), +% softer; View **Defense vs position** — each defense's PPR points
allowed a game to each position, Raw (allowed over what those offenses scored there in their other games, ratio of sums) and Factor (Raw shrunk
toward 1 by n / (n + 30), `SOS_K`). `defFactors(y)` builds them from the season's week rows; `sosOf(y, tm, g, from, to)` averages a team's remaining
opponents from `data/env.js`'s new **`rs`** list (every unplayed regular-season game, `[week, "@OPP" | "OPP"]`, from the games list). **Projections**
(`#proj`, `projPage()` / `rosOf()`): everyone with 3+ games (5%+ snaps) and 4+ FP / G — To date (FP/G, xFP/G, Last 3), Inputs (last season's FP / G,
his team's average implied total in his games, his SOS), Rest of season (Proj FP / G, Δ vs to date, games left, Total = Proj × games left, no
injuries assumed). `ROS_B` holds the per-position linear fit (fpg, xfpg, last-3 fpg, last-3 xfpg, last season fpg or 0, has-last-season, implied,
sos, constant). Both pages are in the header after Trends; Projections opens a name as the popup.

**The tests** (scratch `qbx/ros2.py` – `ros4.py`, every 2016-25 player at weeks 4-14 with 3+ games before and after and 4+ FP / G, each season
held out of its own fit; 24,179 player-windows): rest-of-season mean miss model / FP-to-date — QB 3.15 / 3.66, RB 3.26 / 3.54, WR 3.09 / 3.32, TE
2.52 / 2.77 (r .49 / .68 / .69 / .65); adding xFP, the last three, last season each helped; the implied total and the schedule factor added nothing
measurable (r ±.003), nor did letting the weights change with games played. A defense's matchup factor to date tracks its own rest of season at r
.21 (QB), .21 (RB), .17 (WR), .15 (TE) over 3,520 defense-windows a position, and the best shrink was 30+ games — so the Schedule page is honest
that a matchup is mostly noise; every figure sits within a few percent.

## O-line models (Sean, 6 Nov 2026: "O line models too")

Teams ▸ Environment's blocking columns are two groups now. **Pass blocking**: **OL Sk%** (sacks FTN's charting doesn't put on the QB, per charted
dropback, 2022 on — `olsk` / `fdb` in the env week rows), **QB Sk%** (`qfsk`, the QB-fault sacks, ~40% of all), Sack%, Hit%. **Run blocking**:
**Adj LY** (`alyx` per team-season: `ol_run_adjust()` in `tools/build_fb.py`, a ridge on every RB designed carry's line yards with the offense,
the defense and the rusher as effects and down / distance / field position / shotgun / defenders in the box — participation's `defenders_in_box`,
else FTN's `n_defense_box` — as the situation; season only), Line yds, Stuff%. `ENV_F` gained `olsk qfsk fdb`; `load()` reads participation's
`defenders_in_box` and FTN's `n_defense_box is_qb_fault_sack is_play_action`; `team_env(y, pbp, games, pos, part, ftn)`.

**What the tests found** (scratch `ol/` in the baseball session's scratchpad, every season 2016-25):
* **Pressure is mostly the quarterback's.** A three-way ridge (offense, passer, defense + situation, pass rushers, screens, play action) can't split
  the line from a QB who takes every snap — the two effects are the same team-season — and behind the same line a team's second QB's sack + hit
  rate follows the starter's at r .12 (raw sack rate .17); a QB who changes teams keeps his (sack + hit rate r .52 for movers, .64 for stayers).
* **FTN's charting does split it**: the line's own sacks (not QB-fault) carry from a team's starter to its other QB at r .47 (60 team-seasons
  2022-25) and repeat odd / even weeks at .45; opponent-adjusting them made them less steady (.32), so they ship raw.
* **Run blocking**: adjusted line yards repeat odd / even at r .38 (raw .37) and a second back's line yards follow the line fitted without him at
  .17 (raw .15) — a little cleaner than raw, never strong; run blocking is the noisier half (split-half sack + hit .60-.65).
* **For fantasy, neither adds to the player's own numbers**: a back's second-half YPC from his first half r .282, with the adjusted line .285; a
  QB's second-half sack rate .486 → .487, EPA / dropback .481 → .495. The line ratings are descriptive.
* Not built: individual linemen (participation lists who was on the field, so an on / off plus-minus is possible for 2016-25, but this season's
  participation isn't published until it ends), and pressure / time to throw for the season in progress (participation again).

## The projection models (Sean, 7 Nov 2026: "My goal is basically to be able to get some sort of model that projects players as accurate as possible, can you do so for each position using literally every input that is possible")

`tools/build_ros.py` → **`data/ros.js`** (`window.FB_ROS = {meta: {season, through, built, features, mae}, p: {id: {ros, nxt, G, fpg, xfpg, left, nxw,
nxi, nxf}}}`), run by the update workflow's **Projections** step after Role Watch (non-fatal; ~10 minutes, most of it the history's snapshots).
The Projections page reads it: **Proj** under Rest of season is the model's (the page's old five-input linear fit, `rosOf` / `ROS_B`, stands in for
a player the file lacks, and its inputs still fill the To date / Inputs columns), and a **Next game** column is the model's next-game points.
* **Rows**: a snapshot of every player after every week K of every season 2016-25 (74,146), features from weeks ≤ K only; games = weeks with
  5%+ of the snaps. Targets: his FP / G over the rest of the season (3+ games) and his next game's points (when he played his team's next game).
* **Inputs (104)**: FP, xFP and FP − xFP a game to date, over the last three and last game; snap %, targets / carries / weighted opportunities a game,
  target, carry, air-yard, opportunity, weighted-opportunity, red-zone, goal-line and end-zone shares, targets per estimated route (snap share ×
  team dropbacks, the same every season — this season has no real routes yet), each to date and over the last three (a few for the last game);
  aDOT, yards per target and carry, catch rate and YAC over expected, EPA per target / carry, TD rate, 10+ yard and stuffed runs, deep / end-zone /
  goal-line / inside-10 looks a game, FP and xFP per opportunity; a QB's attempts, EPA / dropback, CPOE, sack rate, YPA, TD and INT rates, air yards
  per attempt, scrambles; games missed; his last two seasons (games, FP / G, xFP / G, snap %, target and carry share, QB EPA); age, draft pick and
  round, years in the league, height, weight; his team's average implied total, plays, dropbacks, neutral pass rate, points, EPA / play and its QB's
  EPA / dropback; the next game's implied total, home / away and the opponent's matchup factor, the remaining schedule's factor and implied total,
  games left; Role Watch's preseason points and share and its current projections (not for QBs); the week.
* **The model**: per position and target, the average of a ridge (medians filled in, a missing flag per input, standardised; α 1000 rest of season,
  300 next game) and a gradient-boosted tree model held tight (8 leaves, 600 rows a leaf, half the inputs per split, 300 rounds at 0.03). A loose
  boosted model on all 104 inputs did *worse* than the old linear fit (WR 3.11 vs 3.03): each player-season is ~17 near-identical snapshots, which a
  free model memorises.
* **Backtest** (`--study`, every season held out of its own fit; mean miss QB / RB / WR / TE): rest of season **3.05 / 3.02 / 2.93 / 2.39** (r .60 /
  .73 / .73 / .70) against 3.25 / 3.24 / 3.03 / 2.43 for the old linear fit and 3.99 / 3.58 / 3.34 / 2.70 for FP / G to date; next game **5.97 /
  5.26 / 5.28 / 4.42** (r .44 / .56 / .52 / .49) against 6.19 / 5.43 / 5.39 / 4.51 and 6.46 / 5.58 / 5.57 / 4.67. A single game is mostly noise —
  the best model explains about a quarter of it.
* `--snap FILE` pickles the snapshots and `--study --from-snap FILE` reruns the backtest from them in ~2 minutes.

## Preseason projections (Sean, 7 Nov 2026: "models that pre season project points using literally every single possible input available ... could've predicted Jaylen Warren, Ashton Jeanty, Chuba Hubbard, Bucky Irving, cmc, Omarion Hampton being bad ... the individuals own skill/talent, their coaching staffs ability to generate production as well as their playcalling history and preferences, their teams qb and his skill, their o line")

`tools/build_pre.py` → **`data/pre.js`** (`window.FB_PRE = {meta: {seasons, current, inputs, mae}, s: {season: {id: {p, pm, mk, adp, act, g, tm, age, p1, why}}}}`),
the update workflow's **Preseason** step (non-fatal, ~4 minutes), and the **Preseason** page (`#preseason`, `preseasonPage()`, in the header after
Projections; Filters ▸ Position / Season). A row per player-season (his team = his first game row's; the target his FP / G in games with 5%+ snaps,
4+ needed); who's projected (`eligible`): a Week 1 starting QB, anyone with an ADP or a Role Watch line, 6+ FP / G last season, or a round 1-3 rookie.
* **Inputs (165)**: his last season line by line as rates (`season_feats`: FP / xFP / FPOE a game, snap %, target / carry / air-yard / opportunity /
  red-zone / goal-line / end-zone share, route %, TPRR, YPRR, aDOT, yards per target / catch / carry, catch rate and YAC over expected, NGS rush yards
  over expected, TD luck, EPA per target / carry, explosive / stuffed runs, broken tackles, yards before / after contact, drops, separation, separation
  over expected, NGS YAC+, efficiency, 8+ boxes, high-value touches, a QB's dropbacks, attempts, EPA, CPOE, sack rate, YPA, TD / INT rates, passing xFP
  and passing over expected, scrambles); the season before a subset (`P2KEYS`); his career (seasons, FP / G, best season); age, draft pick and round,
  years in the league, rookie, height, weight, the combine (40, vertical, broad, cone, shuttle, bench, speed score; nflverse `combine.parquet` by PFR id)
  and a new-team flag; his team the year before (`team_tables`: plays, neutral pass rate, PROE, points, EPA, sack and hit rate, line yards, adjusted line
  yards, the line's sacks, Vegas totals, red-zone trips, lead-back share, backs used, RB target / carry share, its production and xFP at his position);
  the Week 1 Vegas total; his team's Week 1 QB (the games list's `home_qb_id` / `away_qb_id`: last season's EPA / dropback, CPOE, FP / G, passing xFP
  and over expected, sack rate, YPA, volume, scrambles, draft pick, rookie, new to the team; whether he is that QB); the play-caller's and head
  coach's history before the season (`coach_hist`: their teams' average production by position, xFP at RB / WR / TE, pace, pass rate, PROE, points,
  EPA, lead-back share, backs used, RB target share, seasons) and whether either is new; the depth chart at kickoff (teammates in his group who played
  by week 2: their opportunities the year before, his share of the room's, the best teammate's FP / G, the best teammate's draft pick, round 1-3
  rookies added, and the group's opportunities that left); the market (ADP, Role Watch's ADP line, and Role Watch's preseason model, which has ADP in it).
* **The model**: the in-season `Blend` (ridge + regularised trees) at preseason scale — ridge α 300, 60 rows a leaf (the sample is ~1,000
  player-seasons a position; the in-season settings, 600 a leaf, squashed every projection toward the middle: predictions' sd 1.5 against 5.2).
  **Model** (`p`) uses no market input; **+ ADP** (`pm`) adds ADP and Role Watch's lines where the season has them (2026 has no saved ADP).
* **Backtest** (`--study`; every eligible player-season 2017-25 with 4+ games, each season held out of its own fit; mean miss in FP / G, QB / RB /
  WR / TE): model **3.14 / 2.67 / 2.52 / 1.82** (r .65 / .78 / .78 / .78); with the market **3.14 / 2.54 / 2.44 / 1.76**; the market alone (Role
  Watch's fit on ADP) — / 2.76 / 2.71 / 2.23; last season's FP / G 3.93 / 3.02 / 2.84 / 1.98. The model with no market input beats the market at
  every position, and the two together are best.
* **Why** (`why()`): each group of inputs — his last two seasons, his career, age / draft / athleticism, his team's offense and line, his QB, his
  play-caller and head coach, the depth chart — set to the training medians and the whole model run again; the difference is the group's push. The
  page shows the three biggest; the tooltip all seven. Across the board the coaching, QB and line groups push least (±0.5 a game) — the same finding
  as the staff study of 13 Oct — and his own last two seasons, draft capital and the depth chart most.
* **Sean's cases**: Jeanty 2025 model 11.5 (+ ADP 14.5) against the market's 16.7, scored 14.4; Hubbard 2024 9.6 against 8.1, scored 16.1 (the
  breakout a backup's injury and a role won in camp made, which nothing at kickoff shows); Irving 2024 5.4 against 6.4, scored 14.4; Warren 2025 7.8
  (+ ADP 10.0) against 9.8, scored 13.6; CMC 2025 14.3 (+ ADP 17.2) against 17.8, scored 24.4 — the model leaned on his injured 2024; Hampton 2026
  15.7, 8.9 through week 9. The model beats the market on average; the big breakouts and busts are mostly injuries and camp battles it can't see.
* Not in it: college production (no free source reachable from the build — cfbfastR's data repos aren't open to this session), preseason injury
  news, and camp depth charts. Next season (2027) needs its rosters: until its games start the page shows the latest season it has.
* `--snap FILE` pickles the rows and `--from-snap FILE` reuses them (the study in ~1 minute, the file in ~3).

### The preseason models, rebuilt per position and tested forward (Sean, 12 Nov 2026: "test the models on the past 5 years, and make it so each model (the models can be different for each different position), are set out to predict each players scoring based on any possible variables like their prior year scoring, age, what year theyre in, their college data, the combine testing/ras, athleticism, any spearation metrics, any open metrics, their coaching staff, OC, o line, i want the model to be as good at projection points per game as possible")

* **The test is forward now**: every 2021-25 season scored by models fitted only on the seasons before it (`--study`). The 7 Nov leave-one-season-out
  test let a model see later seasons; on the forward test the 7 Nov models miss by **3.26 / 2.63 / 2.57 / 1.85** (QB / RB / WR / TE, r .66 / .78 /
  .79 / .78). The page's past seasons from 2020 on (`FWD_FROM`) are the forward fits too; 2017-19 (too few seasons before them) still every other season.
* **New inputs** (216 in all): **college production** (`tools/college.py`, `col_*`) — ESPN's college box scores, every FBS game 2010 on, from
  sportsdataverse's `espn_cfb_player_box` / `espn_cfb_team_box` releases (downloaded to `.cache/fb/cfb/`, ~16 MB), joined by ESPN id (nflverse's
  `players.parquet` `espn_id`; ESPN keeps one id from college to the pros; 3,862 players matched): his last college season's share of his team's
  receiving yards and TDs (dominator), receiving yards per team pass attempt, rushing and scrimmage share, yards / TDs / catches a game, his best and
  career dominator, breakout age (first 20% dominator; a back's first 20% scrimmage share), college seasons and games, and a passer's completion rate,
  YPA, TD / INT rates, attempts and QBR from his last 100-attempt season (CFBD needs a key and Sports Reference blocks the cloud, so ESPN's it is);
  an **athletic score** built like RAS (`ras`, `ras_size / speed / expl / agil`: each test's percentile among the combine's players at his position, 0-10,
  averaged by area, three of four areas needed — ras.football answers 429 to a build); **how open he got** — FTN's contested-target rate and contested
  over expected, catchable-target rate and catchable targets a game (2022 on), Next Gen cushion beside the separation already in; **his role at the end of
  last season** (`l6_*`: FP, xFP, snaps, opportunities, targets and routes a game over his last six games) and games missed (`p1_gmiss`). Not
  available: ESPN's Open Score and Reception Perception (not public data), PFF grades.
* **The models** (`Pre` in `build_pre.py`): **QB** its own blend (ridge α 1000 at half, trees 30 rows a leaf, inputs clipped to their 1st-99th
  percentile — the clip alone fixed a ridge that tiny-sample rates had been dragging, TE ridge 2.05 → 1.84), without the head coach's history, the
  combine / athletic score and the late-season inputs. **RB / WR / TE** one boosted-tree model on all three with a flag per position (12 leaves, 40 rows
  a leaf, 500 rounds at .03), 80%, plus each position's own ridge, 20%. `Blend` (build_ros.py) takes `w` (the ridge's weight) and `clip` now; its
  defaults are the old behaviour, so the in-season projections don't move.
* **What was tried** (scratch `fbm/`): ridge alone, trees alone, blends at .3 / .5 / .7, leaf sizes, game-weighted rows, a rookie / veteran split, five
  tree seeds averaged — none beat the pooled design; pooling WR + TE alone helped TE, pooling all three helped all three. A nested selection (each
  test season dropping input groups by forward folds on the three seasons before it) gave QB 3.27 / RB 2.57 / WR 2.57 / TE 1.80 per position; the
  groups it kept dropping for QBs are the ones left out above. Per group in the final model (the miss with the group left out, + = the group helps):
  college RB +0.02, TE +0.03 (rookie TEs +0.14), WR −0.03 (masking it for WRs alone cost RBs and TEs more than WRs gained, so it stays); the athletic
  score and combine, FTN / NGS openness, coaching, the line ±0.01 (noise); the late-season role +0.01-0.02.
* **Result** (forward, 2021-25, mean miss in FP / G, QB / RB / WR / TE): **3.21 / 2.52 / 2.51 / 1.73** (r .68 / .80 / .80 / .82); with ADP 3.21 /
  2.44 / 2.43 / 1.69; ADP alone — / 2.68 / 2.65 / 2.23; last season's FP / G (players with one) 4.04 / 2.91 / 2.81 / 1.84. Rookies: 3.65 / 3.05 / 2.78 / 1.87.
  The Why column has two more groups, college production and athleticism (a rookie's "last two seasons" push is his missing NFL line set to an average
  player's — read it as "no NFL history").

### Round two (Sean, 12 Nov 2026: "Is it possible at all to add anything in to better predict each position", then "Yeah sure" to the depth chart, contracts, more seasons and injuries)

* **How much is left**: a season's FP / G carries week-to-week noise no preseason model can see — its standard error averaged over 2021-25
  gives a floor on the mean miss of ~1.9 / 1.3 / 1.3 / 0.9 (QB / RB / WR / TE). Round one sat at 3.21 / 2.52 / 2.51 / 1.73, so about half of
  each miss was reachable at most.
* **`tools/extras.py`**: the **Week 1 depth chart** (nflverse `depth_charts_<y>`: the league's weekly charts through 2024, week 1; from 2025 ESPN's
  daily captures, the last before the season's first game — `dc_rank` at his spot, `dc_start`, `dc_listed`), **contracts** (nflverse
  `historical_contracts`, Over The Cap: the deal in force at kickoff — `k_cap` share of the cap, `k_gtd` / `k_apy` inflated, `k_new` signed this
  league year, `k_left`, `k_rookie`, `k_second`, `k_n`; a deal's date isn't in the file, so an in-season extension counts from its league year),
  and **injury history** (weekly reports: weeks Out / Doubtful, listed, soft-tissue, last season and three) — **tested and left out**: it made
  RB / WR / TE worse (2.46 / 2.42 / 1.67 without it against 2.48 / 2.43 / 1.68 with) and QB only 0.01 better. Depth chart and contracts together:
  QB 3.21 → 3.17, RB 2.52 → 2.46, WR 2.51 → 2.42, TE 1.73 → 1.67 (the depth chart most for WR, contracts most for QB and WR).
* **More seasons to learn from** (`data/train/`): `build_fb.py --seasons 2012-2026 --write 2012,2013,2014,2015` once (snap counts start 2012; no
  participation before 2016, so routes are estimated as in a season in progress; no NGS / FTN) — `fb-2012…2015.js`, and the players, team-seasons
  and team environments only those seasons have (`index.js`, `teams.js`, `env.js`). `load()` reads them; the site never does (`publish.py` stamps
  only `data/*.js`). Training from 2013 instead of 2017: QB 3.16 → 3.10, RB 2.47 → 2.43, WR 2.42 → 2.38, TE 1.65-1.67. Every past season the
  page shows (2017 on) is now a forward fit (`FWD_FROM`). They never change, so nothing rebuilds them.
* **Result** (forward 2021-25, mean miss in FP / G): **3.11 / 2.44 / 2.39 / 1.67** (r .71 / .81 / .81 / .83); with ADP 3.11 / 2.40 / 2.38 / 1.63.
  Rookies 3.29 / 3.00 / 2.61 / 1.95. Why has one more group, the depth chart at kickoff and his contract.

## This week and the upside model (Sean, 12 Nov 2026: "implement all of the changes" from the review of both sites)

* **This week** (`#week`, `weekPage` in `fb.js`, the default page): a start/sit comparison of any two players on the projection models' next-game and rest-of-season numbers (`data/ros.js`) with the upside numbers beside them and a verdict (next game 60% / rest of season 40%; "close call" under 0.6), and **risers** — players whose rest-of-season line is 2+ points a game above the preseason model's, with the breakout odds. League-blind: the site has no league connection, so "available" is yours to check.
* **Upside** (`tools/upside.py`, run after `build_pre.py` by the workflow's Preseason step, non-fatal): per skill player, forward-fitted on earlier seasons, **`bo`** = chance he beats his preseason projection by 4+ points a game (gradient-boosted classifier) and **`hi`** = his 80th-percentile points a game (quantile regressor), from the projection, last year's points, age, years in the league, draft round, the market gap and position; written into `data/pre.js` and shown on the Preseason page. Held out 2021-25: the top tenth by `bo` broke out 17.5% of the time against 8.2% for the rest (9.1% base); the ceiling covers 79%. It is a modest lift, not a Golden detector.
* **ADP**: already automated — the workflow saves FFC's ADP from 15 August (`tools/fetch_adp.py`); 2026 has none only because the step was added after August.
* Not built yet: a Sleeper League tab (needs a league id), draft tools, the phone bottom bar, a trade / dynasty value number.

## The baseball site's look, and Redraft, Dynasty and Prospects (Sean, 1 Jan 2027: "Make the theme and everything identical. And for it I want to expand it to have fantasy football redraft, dynasty football, college to nfl prospect stuff, and I also want to have like KTC rankings for both dynasty and redraft in there too")

**Where this disagrees with a section above, this one is right**: the Titans scheme, the red stripe, ☰ Menu, Research ▾, the Tables switch, the Google Fonts link and the tab strip under the bars are gone.

* **Look**: two schemes, UNC (`unc-main`, the default) and Cowboys, word for word from the baseball site's `themes.js`; every device moved once (`fb.uniform1`). The styles are the `@layer now` block at the end of
  `fb.css`, every declaration `!important`: an important rule in a layer beats every rule outside it, so **write new styles there**. `paint()` writes a cell's heat color inline and an important background would cover it, so a rule that
  colors cells leaves out `[style*="--heat"]`. When the baseball site's look changes, this block is what to change. Fonts are files in `fonts/`. Icons: `node tools/build_icons.cjs` (needs Playwright).
* **Pages** (`SECTIONS` in `fb.js`): Home, Leaders, Redraft, Dynasty, Prospects, Settings, in the header and a phone's bottom bar. A section's other pages are in the list at the left of its bar (`pagePick`): Teams, Role Watch … under Leaders,
  Projections, Start / sit, My league … under Redraft. `#dynasty` is the rankings now; the old Dynasty page is Career years (`#classes`). A new page goes in `SECTIONS`, `LIST_PAGES` if it is a list, and `route()`.
* **A player's page**: the jersey header, then tabs (`playerTabs`): Stats (Bio and Usage, the season table, the bars), xFP build-up, Neutral FP/G, Game log, Usage trend, Backfield, College, and Bio last on a phone.
* **Trade values** (`tools/build_values.py` → `data/values.js`): FantasyCalc's public API, from trades in real leagues, 12 teams, PPR, one quarterback and superflex, redraft and dynasty; the experts are FantasyPros' consensus from DynastyProcess's
  open data (no superflex list for redraft). **KeepTradeCut's numbers can't be used**: its terms forbid automated collection and showing them on another site. FantasyCalc's tiers are by position, so the heavier lines show with one position picked.
  FantasyCalc has to stay credited on the pages.
* **Prospects** (`tools/build_prospects.py` → `data/prospects.js`, loaded only where needed): everyone drafted at the four positions since 2013 with his college seasons and first three NFL years, and the next class off ESPN's board.
  Proj = PPR points a game of his best season in his first three (ridge by position on production, size and pick). **Held out class by class it is no better than the pick alone** (r, projection / pick / production alone: WR .61 / .62 / .33, RB .67 / .68 / .37,
  QB .77 / .74 / .43, TE .67 / .66 / .39); the page says so. The next class has no picks yet, so ESPN's board stands in, untested. Opponents aren't adjusted for. ESPN numbers players differently before 2019, so those are matched by name, last season and school.
* **The update** redoes both on its Monday, Tuesday and Friday runs all year; a failure keeps the last file.
* **Not built**: a mock draft room like the baseball site's. It needs redraft draft positions, which come out in the summer.

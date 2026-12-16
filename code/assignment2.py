"""ECO346 Assignment 2 - FA24-BED-051. Run from the repo root: python code/assignment2.py"""
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import linkage, leaves_list
from scipy.spatial.distance import squareform
from statsmodels.tsa.filters.hp_filter import hpfilter

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
FIG = Path(__file__).resolve().parents[1] / "figures"
FIG.mkdir(exist_ok=True)
FOCUS = "ISR"
MINE = ["ISR", "ROU", "PSE", "CHL", "TCD", "PAK"]
NAMES = {"ISR": "Israel", "ROU": "Romania", "PSE": "West Bank and Gaza",
         "CHL": "Chile", "TCD": "Chad", "PAK": "Pakistan"}
COL = dict(zip(MINE, ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#000000"]))
plt.rcParams.update({"svg.fonttype": "none", "axes.spines.top": False,
                     "axes.spines.right": False, "font.size": 9})

def save(fig, name):
    fig.savefig(FIG / f"{name}.svg", bbox_inches="tight")
    fig.savefig(f"/tmp/{name}.png", dpi=110, bbox_inches="tight")
    plt.close(fig)

def end_labels(ax, ends, x, log=False, gap=0.05):
    """Write country names at the right-hand end, pushed apart so they do not overlap."""
    f, inv = (np.log, np.exp) if log else (lambda v: v, lambda v: v)
    lo, hi = (f(v) for v in ax.get_ylim())
    step, last = gap * (hi - lo), -np.inf
    for c, y in sorted(ends.items(), key=lambda kv: kv[1]):
        last = max(f(y), last + step)
        ax.text(x, inv(last), NAMES[c], color=COL[c], va="center")

# ---------- cross-section ----------
IND = ["gdppc_ppp", "life_exp", "u5mr", "ter_gross", "internet", "lfp_female", "fertility", "urban"]
wdi = pd.read_csv(BASE + "wdi_multi.csv")
cs = (wdi[wdi.year.between(2019, 2024)].sort_values("year")
      .groupby("iso3")[IND].last().dropna())
print("Cross-section countries:", len(cs))
assert len(cs) == 137

# ---------- Q1 ----------
def score(x, lo, hi):
    return ((x - lo) / (hi - lo)).clip(0, 1)

s = pd.DataFrame({
    "GDP pc (log)": score(np.log(cs.gdppc_ppp), np.log(100), np.log(75000)),
    "Life exp.": score(cs.life_exp, 20, 85),
    "Under-5 mort. (rev.)": score(cs.u5mr, 200, 0),
    "Tertiary": score(cs.ter_gross, 0, 100),
    "Internet": score(cs.internet, 0, 100),
    "Women LFP": score(cs.lfp_female, 0, 100)})
five = s.iloc[:, :5]
idx = pd.DataFrame({"I1": five.mean(axis=1),
                    "I2": five.prod(axis=1) ** (1 / 5),
                    "I3": s.mean(axis=1)})
rank = idx.rank(ascending=False, method="min").astype(int)
print(rank.loc[MINE])
print("Mean absolute rank change, my six:",
      (rank.I2 - rank.I1).loc[MINE].abs().mean(), (rank.I3 - rank.I1).loc[MINE].abs().mean())
print("Mean absolute rank change, all 137:",
      (rank.I2 - rank.I1).abs().mean(), (rank.I3 - rank.I1).abs().mean())
print(s.loc[MINE].round(3).T)

fig, ax = plt.subplots(figsize=(8, 6))
for c in MINE:
    y = rank.loc[c].values
    ax.plot([0, 1, 2], [y[1], y[0], y[2]], "-o", color=COL[c], lw=2)
    ax.text(-0.08, y[1], f"{NAMES[c]} {y[1]}", ha="right", va="center", color=COL[c])
    ax.text(2.08, y[2], f"{y[2]} {NAMES[c]}", va="center", color=COL[c])
    ax.text(1, y[0] - 2, str(y[0]), ha="center", color=COL[c])
# I1 sits in the middle so that both comparisons start from it
ax.set_xticks([0, 1, 2], ["I2\ngeometric, 5", "I1\narithmetic, 5", "I3\narithmetic, 6"])
ax.set_xlim(-0.9, 2.9); ax.invert_yaxis(); ax.set_ylabel("World rank (1 = highest, of 137)")
ax.set_title("Figure 1. World ranks under three indices")
save(fig, "figure1_slopegraph")

# ---------- Q2 ----------
d = cs.copy(); d["gdppc_ppp"] = np.log(d.gdppc_ppp)
corr = d.corr(method="spearman")
order = leaves_list(linkage(squareform((1 - corr).values, checks=False), method="average"))
corr = corr.iloc[order, order]
lab = {"gdppc_ppp": "GDP pc (log)", "life_exp": "Life expectancy", "u5mr": "Under-5 mortality",
       "ter_gross": "Tertiary enrol.", "internet": "Internet use", "lfp_female": "Women LFP",
       "fertility": "Fertility", "urban": "Urban share"}
print(corr.round(2))
print("Mean |rho| with others:", ((corr.abs().sum() - 1) / 7).sort_values().round(3))

fig, ax = plt.subplots(figsize=(7.5, 6))
im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
names = [lab[c] for c in corr.columns]
ax.set_xticks(range(8), names, rotation=45, ha="right"); ax.set_yticks(range(8), names)
for i in range(8):
    for j in range(8):
        v = corr.iat[i, j]
        ax.text(j, i, f"{v:.2f}", ha="center", va="center", color="white" if abs(v) > 0.6 else "black")
fig.colorbar(im, label="Spearman rank correlation", shrink=0.8)
ax.set_title("Figure 2a. How the eight indicators move together (137 countries)")
save(fig, "figure2a_heatmap")

fig, axes = plt.subplots(2, 3, figsize=(10, 6), sharex=True, sharey=True)
med = s.median()
for ax, c in zip(axes.flat, MINE):
    ax.barh(s.columns, s.loc[c], color=COL[c])
    ax.plot(med.values, range(6), "|", color="grey", ms=16, mew=2)
    ax.set_title(NAMES[c]); ax.set_xlim(0, 1)
axes[0, 0].invert_yaxis()
fig.suptitle("Figure 2b. Goalpost scores (grey tick = median of 137 countries)")
fig.tight_layout()
save(fig, "figure2b_profiles")

# ---------- panel ----------
mpd = pd.read_csv(BASE + "mpd2023.csv")
wide = mpd[mpd.year.between(1950, 2022)].pivot(index="year", columns="countrycode", values="gdppc")
wide = wide.dropna(axis=1).drop(columns=["RUS", "SUN", "CSK", "YUG"], errors="ignore")
print("Panel countries:", wide.shape[1], "years:", wide.shape[0])
assert wide.shape == (73, 141)

# ---------- Q3 ----------
y = wide[FOCUS]
BASE_YEAR = 1973
ln = np.log(y)
ma = ln.rolling(5, center=True).mean()
_, hp = hpfilter(ln, lamb=100)
growth = 100 * (ln[2022] - ln[1950]) / 72
print("Average growth:", round(growth, 2))
print(pd.DataFrame({"gdppc": y, "ln": ln, "ma": ma, "hp": hp}).loc[2015:].round(4))

fig, a = plt.subplots(2, 2, figsize=(10, 7))
a[0, 0].plot(y, color=COL[FOCUS]); a[0, 0].set_title("(a) Level, linear axis")
a[0, 1].plot(y, color=COL[FOCUS]); a[0, 1].set_yscale("log"); a[0, 1].set_title("(b) Level, log axis")
ticks = [t for t in [5000, 10000, 20000, 40000] if y.min() * .9 < t < y.max() * 1.1]
a[0, 1].set_yticks(ticks, [f"{t:,}" for t in ticks]); a[0, 1].minorticks_off()
a[1, 0].plot(100 * y / y[BASE_YEAR], color=COL[FOCUS]); a[1, 0].axhline(100, color="grey", lw=.8, ls=":")
a[1, 0].set_title(f"(c) Index, {BASE_YEAR} = 100")
a[1, 1].plot(ln, color="grey", lw=1, label="log GDP pc")
a[1, 1].plot(ma, color="#D55E00", label="5-year centred MA")
a[1, 1].plot(hp, color="#0072B2", ls="--", label="HP trend (λ = 100)")
a[1, 1].set_title("(d) Trend and cycle"); a[1, 1].legend(frameon=False)
a[0, 0].set_ylabel("GDP per capita (2011 int. $)")
fig.suptitle("Figure 3. Israel, GDP per capita, 1950–2022")
fig.tight_layout()
save(fig, "figure3_israel")

# ---------- Q4 ----------
fig, ax = plt.subplots(figsize=(10, 6))
ax.plot(wide, color="lightgrey", lw=.5)
for c in MINE:
    ax.plot(wide[c], color=COL[c], lw=2)
ax.set_yscale("log")
end_labels(ax, {c: wide[c][2022] for c in MINE}, 2023, log=True, gap=0.04)
ax.set_xlim(1950, 2038); ax.set_ylabel("GDP per capita (2011 int. $, log scale)")
ax.set_title("Figure 4a. Six countries among 141 trajectories")
save(fig, "figure4a_trajectories")

fig, ax = plt.subplots(figsize=(10, 6))
doubling, ends = {}, {}
for c in MINE:
    hit = wide.index[wide[c] >= 2 * wide[c][1950]]
    if len(hit) == 0:
        doubling[c] = None; continue
    t0 = doubling[c] = int(hit[0])
    w = wide[c].loc[t0 - 10:t0 + 25]
    idx_ = 100 * w / wide[c][t0]
    ax.plot(w.index - t0, idx_, color=COL[c], lw=2, label=f"{NAMES[c]} ({t0})")
print("Doubling years:", doubling)
ax.axvline(0, color="grey", lw=.8); ax.axhline(100, color="grey", lw=.8, ls=":")
ax.set_xlabel("Years from doubling year (t = 0)"); ax.set_ylabel("GDP per capita (100 at t = 0)")
missing = [NAMES[c] for c in MINE if doubling[c] is None]
if missing:
    ax.text(0.01, 0.72, "Never doubled by 2022: " + ", ".join(missing), transform=ax.transAxes)
ax.legend(frameon=False, title="Country (doubling year)")
ax.set_title("Figure 4b. Event time around the first doubling")
save(fig, "figure4b_event_time")

six = np.log(wide[MINE]).std(axis=1)
world = np.log(wide).std(axis=1)
print("SD six:", round(six[1950], 2), round(six[2022], 2), "SD world:", round(world[1950], 2), round(world[2022], 2))
fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(six, color="#0072B2", lw=2, label="My six countries")
ax.plot(world, color="grey", lw=2, label="All 141 countries")
ax.set_ylim(0); ax.set_ylabel("SD of log GDP per capita"); ax.legend(frameon=False)
ax.set_title("Figure 4c. Sigma convergence, 1950–2022")
save(fig, "figure4c_sigma")

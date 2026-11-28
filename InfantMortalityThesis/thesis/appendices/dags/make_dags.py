"""TikZ DAGs for Appendix C from plan/dags/*.dagitty (background confounders as one box).
Run from InfantMortalityThesis/: python thesis/appendices/dags/make_dags.py plan/dags thesis/appendices/dags
Prints any edge that crosses a third box ("HITS")."""
import re, sys
from pathlib import Path
DAGS = Path(sys.argv[1]); OUT = Path(sys.argv[2])

def read(p):
    t = re.sub(r"//.*", "", p.read_text()); e = []
    for a, b in re.findall(r"(\w+)\s*->\s*(\{[^}]*\}|\w+)", t):
        for x in b.strip("{}").split():
            if (a, x) not in e: e.append((a, x))
    return e

LABEL = {"Smoke0": "Smoking before\\\\pregnancy", "BMI": "BMI", "HTN": "Hypertension", "DM": "Diabetes",
 "GA": "Gestational\\\\age", "BW": "Birth\\\\weight", "U": "U", "Death": "Infant\\\\death",
 "IPI": "Interval since\\\\last pregnancy", "PriorLoss": "Earlier fetal\\\\loss", "PriorDead": "Earlier child\\\\now dead",
 "PrevPTB": "Earlier\\\\preterm birth", "Uprior": "U$_\\text{prior}$"}
BASE = ["Age", "Race", "Nativity", "Edu", "Pay", "Parity", "Year"]
GTEXT = "Background: age, race and Hispanic origin, nativity, education,\\\\payment, birth order, cohort year"
LAYOUT = {
 "shared": {"Smoke0": (1.0, -3.5), "BMI": (4.0, -1.85), "HTN": (6.8, -1.45), "DM": (9.9, -4.3),
            "Death": (13.0, -2.6), "GA": (7.6, -8.0), "BW": (10.4, -6.6), "U": (12.0, -9.6)},
}
LAYOUT["interval"] = dict(LAYOUT["shared"])
ADJ = {"hypertension": ("HTN", ["Smoke0", "BMI"]), "diabetes": ("DM", ["Smoke0", "BMI"]),
 "bmi": ("BMI", ["Smoke0"]), "smoking": ("Smoke0", []),
 "interval": ("IPI", ["Smoke0", "PriorLoss", "PriorDead", "PrevPTB"])}
LATENT = {"U", "Uprior"}
GY = 0.0
GX = {'shared': (-0.6, 13.8), 'interval': (-7.2, 13.8)}
ROUTE = {('IPI', 'BMI'): '(IPI) -| (BMI)', ('Uprior', 'GA'): '(Uprior) |- (GA)', ('Uprior', 'Death'): '(Uprior) |- (13.45, -11.0) -- (13.45,0 |- Death.south)',
         ('IPI', 'Death'): '(IPI) |- (13.15, -10.5) -- (13.15,0 |- Death.south)'}

def size(n):
    ls = re.sub(r"\$.*?\$", "U", LABEL[n]).split("\\\\")
    return (0.15 * max(len(s) for s in ls) + 0.4) / 2, 0.25 + 0.17 * len(ls)
def hits(p, q, c, hw, hh):
    return any(abs(p[0]+t/300*(q[0]-p[0])-c[0]) < hw and abs(p[1]+t/300*(q[1]-p[1])-c[1]) < hh for t in range(1, 300))

def build(name, extra_pos):
    x, adj = ADJ[name]
    GX0, GX1 = GX['interval' if name == 'interval' else 'shared']
    e = read(DAGS / f"dag_{name}.dagitty")
    pos = dict(LAYOUT["interval" if name == "interval" else "shared"]); pos.update(extra_pos)
    own = [(a, b) for a, b in e if a not in BASE and b not in BASE]
    gt = sorted({b for a, b in e if a in BASE and b not in BASE}, key=lambda n: pos[n][0])
    nodes = sorted({n for ed in own for n in ed} | set(gt))
    bad = []
    for a, b in own:
        if (a, b) in ROUTE: continue
        segs = [(pos[a], pos[b])]
        for n in set(nodes) - {a, b}:
            if any(hits(p, q, pos[n], *size(n)) for p, q in segs): bad.append(f"{a}->{b} through {n}")
    for t in gt:
        for n in set(nodes) - {t}:
            if hits((pos[t][0], GY), pos[t], pos[n], *size(n)): bad.append(f"G->{t} through {n}")
    L = ["\\begin{tikzpicture}[x=1cm, y=1cm,",
         "  n/.style={draw, rounded corners=2pt, align=center, font=\\footnotesize, inner sep=3pt, minimum height=0.8cm, fill=white},",
         "  a/.style={n, fill=gray!20}, l/.style={n, dashed}, ex/.style={n, very thick},",
         "  e/.style={-{Stealth[length=1.8mm]}, semithick}]",
         f"  \\node[a, minimum width={GX1-GX0}cm] (G) at ({(GX0+GX1)/2}, {GY}) {{{GTEXT}}};"]
    for n in nodes:
        st = "ex" if n in (x, "Death") else "a" if n in adj else "l" if n in LATENT else "n"
        L.append(f"  \\node[{st}] ({n}) at {pos[n]} {{{LABEL[n]}}};")
    L.append("  \\begin{scope}[on background layer]")
    for t in gt:
        L.append(f"    \\draw[e] (G.south -| {t}) -- ({t});")
    for a, b in own:
        L.append(f"    \\draw[e{', dashed' if a in LATENT else ''}] {ROUTE.get((a, b), f'({a}) -- ({b})')};")
    L += ["  \\end{scope}", "\\end{tikzpicture}"]
    (OUT / f"dag_{name}.tex").write_text("\n".join(L) + "\n")
    print(name, "group->", gt, "| own edges", len(own), "| HITS:", bad or "none")

IPI_POS = {"IPI": (-2.0, -7.0), "PrevPTB": (-5.8, -2.2), "PriorLoss": (-3.3, -2.2), "PriorDead": (-0.7, -2.2), "Uprior": (-5.8, -9.0)}
for nm in ADJ: build(nm, IPI_POS if nm == "interval" else {})

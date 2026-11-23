"""Dénombrement (OS MEP 10e): counting techniques and complete problems.

Level: 0 = Facile, 1 = Moyen, 2 = Expert. Every answer that comes from a situation with
constraints is also counted by brute force (itertools), and the tests check both agree.
"""
from __future__ import annotations

from itertools import permutations, product
from math import comb, factorial, perm

from .base import GenContext, Generated, register

NAMES = ["Agathe", "Bruno", "Chloé", "Dylan", "Emma", "Félix", "Gaëlle", "Hugo", "Inès", "Jules", "Léa", "Malik",
         "Nora", "Oscar", "Paula", "Quentin", "Rose", "Samir", "Tina", "Yann"]


def n_(x: int) -> str:
    """Integer with Swiss thousands separators: 25999974 -> 25 999 974."""
    return f"{x:,}".replace(",", " ")


def answer(ctx: GenContext, prompt: str, value: int, explain: str, hint: str, unit: str = "") -> Generated:
    return Generated(kind="number", category=ctx.title, prompt=prompt, answer=float(value), tol=0.5, unit=unit,
                     hint=hint, explain=f"{explain}<br>Réponse : <strong>{n_(value)}</strong>")


def fact_str(n: int) -> str:
    """5! = 5 · 4 · 3 · 2 · 1"""
    return f"{n}! = " + " · ".join(str(i) for i in range(n, 0, -1)) if n > 1 else f"{n}! = 1"


def falling(n: int, k: int) -> str:
    return " · ".join(str(n - i) for i in range(k))


# ================================================================== techniques

MENUS = [  # (situation, [(what, how many)]) ; the counts are drawn at random
    ("Au restaurant, le menu du jour propose", ["entrées", "plats", "desserts", "boissons"]),
    ("Pour s'habiller, Léa a", ["t-shirts", "pantalons", "paires de baskets", "casquettes"]),
    ("Pour aller de Lausanne à Zermatt en passant par Brigue, il y a", ["trajets de Lausanne à Brigue",
                                                                       "trajets de Brigue à Zermatt"]),
    ("Pour composer sa pizza, on choisit", ["pâtes", "sauces", "fromages", "garnitures"]),
]


@register("denombrement.multiply")
def multiply(ctx: GenContext) -> Generated:
    hint = "Principe multiplicatif : pour chaque choix de la 1re étape, on a toutes les possibilités de la 2e. On multiplie."
    if ctx.level < 2:
        situation, things = ctx.pick(MENUS)
        k = min(len(things), 2 + ctx.level)
        counts = [ctx.rnd(2, 6) for _ in range(k)]
        listed = ", ".join(f"{c} {t}" for c, t in zip(counts, things[:k]))
        total = 1
        for c in counts:
            total *= c
        steps = " · ".join(map(str, counts))
        prompt = f"{situation} {listed}. On choisit un élément de chaque sorte. Combien de choix différents y a-t-il ?"
        return answer(ctx, prompt, total, f"Un arbre a {counts[0]} branches, chacune se divise en {counts[1]}…<br>{steps} = {n_(total)}", hint)
    a, b, c = ctx.rnd(2, 5), ctx.rnd(2, 5), ctx.rnd(2, 6)
    total = (a + b) * c
    prompt = (f"Au menu : en entrée, {a} soupes <em>ou</em> {b} salades (une seule entrée), puis {c} plats. "
              f"Combien de repas différents (une entrée et un plat) peut-on composer ?")
    explain = (f"« ou » s'additionne : {a} + {b} = {a + b} entrées possibles.<br>« et puis » se multiplie : "
               f"{a + b} · {c} = {total}")
    return answer(ctx, prompt, total, explain, "« ou » = on additionne les possibilités ; « et » (étapes successives) = on multiplie.")


@register("denombrement.repeat")
def repeat(ctx: GenContext) -> Generated:
    hint = "Chaque position peut prendre toutes les valeurs (la répétition est permise) : n · n · … · n = nᵏ."
    kind = ctx.pick({0: ["cadenas", "piece"], 1: ["de", "code"], 2: ["un_a_k", "k_chiffres"]}[min(ctx.level, 2)])
    if kind == "cadenas":
        k = ctx.rnd(3, 5)
        v = 10 ** k
        return answer(ctx, f"Un cadenas a {k} molettes, chacune de 0 à 9. Combien de codes différents existe-t-il ?", v,
                      f"{' · '.join(['10'] * k)} = 10<sup>{k}</sup> = {n_(v)}", hint)
    if kind == "piece":
        k = ctx.rnd(3, 8)
        v = 2 ** k
        return answer(ctx, f"On lance une pièce {k} fois et on note la suite des résultats (P ou F). Combien de suites différentes ?", v,
                      f"2 résultats à chaque lancer : {' · '.join(['2'] * k)} = 2<sup>{k}</sup> = {v}", hint)
    if kind == "de":
        k = ctx.rnd(2, 4)
        v = 6 ** k
        return answer(ctx, f"On lance un dé {k} fois et on note les résultats dans l'ordre. Combien de suites différentes ?", v,
                      f"6 faces à chaque lancer : 6<sup>{k}</sup> = {n_(v)}", hint)
    if kind == "code":
        L, D = ctx.rnd(1, 2), ctx.rnd(2, 3)
        v = 26 ** L * 10 ** D
        return answer(ctx, f"Un code est formé de {L} lettre{'s' if L > 1 else ''} (A à Z) suivie{'s' if L > 1 else ''} de {D} chiffres. "
                           "Combien de codes différents ?", v,
                      f"26<sup>{L}</sup> · 10<sup>{D}</sup> = {n_(26 ** L)} · {n_(10 ** D)} = {n_(v)}", hint)
    if kind == "un_a_k":
        k = ctx.rnd(2, 6)
        v = 10 ** k - 1
        return answer(ctx, f"Un numéro va de 1 à {k} chiffres (pas de 0 devant, le numéro 0 n'existe pas). "
                           "Combien de numéros différents ?", v,
                      f"Ce sont tous les nombres de 1 à {n_(10 ** k - 1)} : il y en a {n_(v)}. "
                      f"(On peut aussi compter 9 + 90 + 900 + … : les nombres à 1 chiffre, à 2 chiffres…)",
                      "Écris le plus petit et le plus grand numéro possible.")
    k = ctx.rnd(2, 5)
    v = 9 * 10 ** (k - 1)
    return answer(ctx, f"Combien y a-t-il de nombres entiers à exactement {k} chiffres ?", v,
                  f"Le 1er chiffre ne peut pas être 0 : 9 choix ; les autres : 10 choix.<br>9 · 10<sup>{k - 1}</sup> = {n_(v)}",
                  "Attention au premier chiffre : un nombre ne commence pas par 0.")


@register("denombrement.factorial")
def factorial_q(ctx: GenContext) -> Generated:
    hint = "Pour la 1re place : n choix, pour la 2e : n − 1… On multiplie : n! (factorielle)."
    if ctx.level < 2:
        n = ctx.rnd(3, 5) if ctx.level == 0 else ctx.rnd(6, 8)
        v = factorial(n)
        names = ", ".join(NAMES[:n - 1]) + f" et {NAMES[n - 1]}"
        return answer(ctx, f"{names} s'assoient sur un banc de {n} places. Combien de dispositions différentes ?", v,
                      f"1re place : {n} choix, 2e : {n - 1}, … dernière : 1.<br>{fact_str(n)} = {n_(v)}", hint)
    n = ctx.rnd(5, 8)
    if ctx.rng.random() < 0.5:
        v = factorial(n - 1)
        return answer(ctx, f"{n} personnes font la queue. Jules arrive le premier et reste en tête. "
                           "Combien d'ordres différents pour la file ?", v,
                      f"Jules est fixé : on range les {n - 1} autres.<br>{fact_str(n - 1)} = {n_(v)}", hint)
    v = factorial(n) // factorial(n - 3)
    return answer(ctx, f"{n} chevaux font une course. Combien de tiercés dans l'ordre (1er, 2e, 3e) sont possibles ?", v,
                  f"On ne range que 3 places : {falling(n, 3)} = {v}. (Ce n'est pas {n}! : les autres places ne comptent pas.)",
                  "On ne s'intéresse qu'aux 3 premières places.")


@register("denombrement.arrange")
def arrange(ctx: GenContext) -> Generated:
    hint = "Choix successifs sans remise : n · (n − 1) · (n − 2)… autant de facteurs que de places."
    if ctx.level == 0:
        n = ctx.rnd(4, 9)
        v = perm(n, 3)
        return answer(ctx, f"{n} élèves participent à une course. Combien de podiums différents (or, argent, bronze) ?", v,
                      f"Or : {n} choix, argent : {n - 1}, bronze : {n - 2}.<br>{falling(n, 3)} = {v}", hint)
    if ctx.level == 1:
        n, k = ctx.rnd(8, 20), ctx.pick([2, 3])
        roles = ["président·e", "secrétaire", "caissier·ère"][:k]
        v = perm(n, k)
        return answer(ctx, f"Un club de {n} membres élit un·e {' et un·e '.join(roles)} (deux rôles différents, une personne par rôle). "
                           "Combien de choix possibles ?", v, f"{falling(n, k)} = {v}", hint)
    k = ctx.rnd(3, 4)
    v = 9 * perm(9, k - 1)
    return answer(ctx, f"Combien de nombres à {k} chiffres ont tous leurs chiffres <strong>différents</strong> ?", v,
                  f"1er chiffre : 9 choix (pas 0) ; 2e : 9 choix (0 est permis, mais pas le 1er) ; puis 8, 7…<br>"
                  f"9 · {falling(9, k - 1)} = {n_(v)}", "Commence par le chiffre qui a une contrainte : le premier ne peut pas être 0.")


@register("denombrement.handshake")
def handshake(ctx: GenContext) -> Generated:
    hint = "Chacune des n personnes serre la main des n − 1 autres, mais chaque poignée est comptée deux fois : n(n − 1) : 2."
    if ctx.level == 0:
        n = ctx.rnd(4, 15)
        v = comb(n, 2)
        return answer(ctx, f"{n} personnes se serrent toutes la main une fois. Combien de poignées de main ?", v,
                      f"{n} · {n - 1} : 2 = {n * (n - 1)} : 2 = {v}", hint)
    if ctx.level == 1:
        n = ctx.rnd(5, 20)
        t = comb(n, 2)
        return answer(ctx, f"À une fête, chacun trinque une fois avec chacun des autres. On entend {t} tintements. "
                           "Combien de personnes y a-t-il ?", n,
                      f"On cherche n tel que n(n − 1) : 2 = {t}, donc n(n − 1) = {2 * t}. "
                      f"Deux nombres qui se suivent : {n} · {n - 1} = {2 * t}. Il y a {n} personnes.",
                      "n(n − 1) : 2 = nombre de tintements. Essaie des valeurs de n, ou cherche deux nombres consécutifs dont le produit vaut le double.")
    d = ctx.rnd(5, 20)
    v = comb(d + 1, 2)
    return answer(ctx, f"Des amis trinquent. Une personne arrive en retard et tout le monde trinque à nouveau : "
                       f"il y a {d} tintements de plus que la 1re fois. Combien de tintements y a-t-il la 2e fois ?", v,
                  f"La nouvelle personne trinque avec chacune des personnes déjà là : il y en avait donc {d}.<br>"
                  f"Maintenant {d + 1} personnes : {d + 1} · {d} : 2 = {v}.",
                  "Les tintements « en plus » sont ceux de la personne qui arrive : un avec chaque personne présente.")


@register("denombrement.choose")
def choose(ctx: GenContext) -> Generated:
    hint = "L'ordre ne compte pas : compte d'abord comme si l'ordre comptait, puis divise par le nombre d'ordres du groupe."
    if ctx.level < 2:
        n, k = (ctx.rnd(5, 12), 2) if ctx.level == 0 else (ctx.rnd(6, 12), 3)
        v = comb(n, k)
        what = "une équipe de 2 élèves" if k == 2 else "un groupe de 3 délégué·es (sans rôle)"
        return answer(ctx, f"Dans une classe de {n} élèves, on choisit {what}. Combien de choix différents ?", v,
                      f"Avec l'ordre : {falling(n, k)} = {perm(n, k)}. Chaque groupe est compté {factorial(k)} fois "
                      f"({' · '.join(str(i) for i in range(k, 0, -1))} ordres).<br>{perm(n, k)} : {factorial(k)} = {v}", hint)
    n = ctx.pick([4, 5, 6, 8])
    k = ctx.rnd(1, n - 1)
    v = comb(n, k)
    return answer(ctx, f"On lance une pièce {n} fois. Combien de suites contiennent exactement {k} fois « pile » ?", v,
                  f"On choisit les {k} lancers (parmi {n}) qui donnent pile : l'ordre de ce choix ne compte pas.<br>"
                  f"{falling(n, k)} : {k}! = {perm(n, k)} : {factorial(k)} = {v}",
                  "Une suite est décidée par les numéros des lancers qui donnent pile.")


@register("denombrement.which")
def which(ctx: GenContext) -> Generated:
    n, k = ctx.rnd(5, 9), 3
    situations = [
        ("rep", f"Un code de {k} chiffres choisis parmi {n} touches (on peut répéter une touche)."),
        ("rep", f"On lance un dé à {n} faces {k} fois et on note les résultats dans l'ordre."),
        ("arr", f"Un podium (1er, 2e, 3e) parmi {n} coureurs."),
        ("arr", f"Un code de {k} chiffres tous différents, choisis parmi {n} touches."),
        ("comb", f"Choisir {k} délégués (sans rôle) parmi {n} élèves."),
        ("comb", f"Choisir {k} parfums de glace différents parmi {n} pour une coupe (l'ordre ne compte pas)."),
        ("fact", f"Ranger {n} livres différents sur une étagère."),
        ("fact", f"Placer {n} personnes dans une file d'attente."),
    ]
    kind, text = ctx.pick(situations)
    forms = {"rep": f"{n} · {n} · {n}", "arr": falling(n, k), "comb": f"({falling(n, k)}) : (3 · 2 · 1)",
             "fact": f"{n}!"}
    why = {"rep": "La répétition est permise : chaque position a toujours les mêmes possibilités.",
           "arr": "L'ordre compte et on ne répète pas : le nombre de choix diminue de 1 à chaque fois.",
           "comb": "On choisit un groupe : l'ordre ne compte pas, on divise par le nombre d'ordres (3! = 6).",
           "fact": "On range tous les éléments : n · (n − 1) · … · 1 = n!."}
    choices = ctx.shuffle(list(forms.values()))
    return Generated(kind="choice", category=ctx.title, choices=choices, answer=choices.index(forms[kind]),
                     prompt=f"Quel calcul donne le nombre de possibilités ?<br><strong>{text}</strong>",
                     hint="Deux questions : l'ordre compte-t-il ? peut-on répéter ?", max_tries=2,
                     explain=f"<strong>{forms[kind]}</strong><br>{why[kind]}")


def line_count(n: int, ok) -> int:
    return sum(1 for p in permutations(range(n)) if ok(p))


@register("denombrement.constraint")
def constraint(ctx: GenContext) -> Generated:
    """A row of n people with one constraint; the answer is counted by brute force (n ≤ 7)."""
    n = ctx.rnd(4, 6) if ctx.level < 2 else ctx.rnd(5, 7)
    names = ctx.shuffle(NAMES)[:n]
    X, Y = names[0], names[1]
    kind = ctx.pick({0: ["end", "first"], 1: ["together", "first_last"], 2: ["apart", "together"]}[min(ctx.level, 2)])
    pos = lambda p, who: p.index(who)  # noqa: E731
    if kind == "end":
        v = line_count(n, lambda p: pos(p, 0) in (0, n - 1))
        text = f"{X} veut être à une extrémité du banc"
        explain = f"{X} : 2 places possibles (gauche ou droite). Les {n - 1} autres : {n - 1}!.<br>2 · {factorial(n - 1)} = {v}"
    elif kind == "first":
        v = line_count(n, lambda p: pos(p, 0) == 0)
        text = f"{X} s'assied tout à gauche"
        explain = f"{X} est placé·e. Les {n - 1} autres : {fact_str(n - 1)} = {v}"
    elif kind == "first_last":
        v = line_count(n, lambda p: pos(p, 0) == 0 and pos(p, 1) == n - 1)
        text = f"{X} s'assied tout à gauche et {Y} tout à droite"
        explain = f"Deux places sont fixées. Les {n - 2} autres : {fact_str(n - 2)} = {v}"
    elif kind == "together":
        v = line_count(n, lambda p: abs(pos(p, 0) - pos(p, 1)) == 1)
        text = f"{X} et {Y} veulent être côte à côte"
        explain = (f"On colle {X} et {Y} en un bloc : on range {n - 1} « objets » ({n - 1}! = {factorial(n - 1)}), "
                   f"et dans le bloc il y a 2 ordres ({X}-{Y} ou {Y}-{X}).<br>2 · {factorial(n - 1)} = {v}")
    else:
        v = line_count(n, lambda p: abs(pos(p, 0) - pos(p, 1)) != 1)
        text = f"{X} ne veut pas être à côté de {Y}"
        explain = (f"On compte le contraire : tout ({n}! = {factorial(n)}) moins les cas où ils sont côte à côte "
                   f"(2 · {n - 1}! = {2 * factorial(n - 1)}).<br>{factorial(n)} − {2 * factorial(n - 1)} = {v}")
    listed = ", ".join(names[:-1]) + f" et {names[-1]}"
    return answer(ctx, f"{listed} s'assoient sur un banc de {n} places. {text}. Combien de dispositions ?", v, explain,
                  "Place d'abord les personnes qui ont une contrainte ; « pas côte à côte » = tout − côte à côte.")


# ================================================================== problems

def _seat_names(rows: list[tuple[int, str]]) -> list[str]:
    return [f"{r}{c}" for r, letters in rows for c in letters]


def _adjacent(a: str, b: str) -> bool:
    return a[:-1] == b[:-1] and abs(ord(a[-1]) - ord(b[-1])) == 1


@register("denombrement.prob_plane")
def prob_plane(ctx: GenContext) -> Generated:
    """Family seats in a plane, constraints on window and neighbours (PDF « Voyage en avion »)."""
    r = ctx.rnd(2, 20)
    rows = [(r, "ABC"), (r + 1, "AB")] if ctx.rng.random() < 0.5 else [(r, "AB"), (r + 1, "ABC")]
    seats = _seat_names(rows)
    kids = ctx.shuffle(["Gaspard", "Zélie", "Ulysse", "Nina", "Théo", "Lou"])[:3]
    people = kids + ["papa", "maman"]
    a, b, c = kids
    rules = []
    if ctx.level == 0:
        rules = [("window", a)]
    elif ctx.level == 1:
        rules = [("window", a), ("next", b, "papa")]
    else:
        rules = ctx.pick([[("window", b), ("window", c), ("notnext", a, b)],
                          [("window", a), ("next", b, "maman"), ("notnext", a, c)]])

    def ok(assign: dict[str, str]) -> bool:
        for rule in rules:
            if rule[0] == "window" and not assign[rule[1]].endswith("A"):
                return False
            if rule[0] == "next" and not _adjacent(assign[rule[1]], assign[rule[2]]):
                return False
            if rule[0] == "notnext" and _adjacent(assign[rule[1]], assign[rule[2]]):
                return False
        return True

    good = [dict(zip(people, p)) for p in permutations(seats) if ok(dict(zip(people, p)))]
    words = {"window": "{0} veut s'asseoir à la fenêtre", "next": "{0} veut être à côté de {1}",
             "notnext": "{0} ne veut pas être à côté de {1}"}
    text = " ; ".join(words[rule[0]].format(*rule[1:]) for rule in rules)
    first = rules[0][1]
    cases = {}
    for g in good:
        cases[g[first]] = cases.get(g[first], 0) + 1
    table = "<br>".join(f"• {first} en {s} : {cases.get(s, 0)} configuration{'s' if cases.get(s, 0) > 1 else ''}"
                        for s in seats if s.endswith("A") or rules[0][0] != "window")
    if len(rules) == 1:
        table += "<br>(dans chaque cas, les 4 autres personnes sur les 4 places libres : 4! = 24)"
    plan = "<br>".join(f"<strong>rangée {row}</strong> : " + " ".join(f"{row}{l}" for l in letters) for row, letters in rows)
    prompt = (f"<strong>Voyage en avion.</strong> {', '.join(kids)} et leurs parents (papa, maman) ont les places "
              f"{', '.join(seats[:-1])} et {seats[-1]}. Les places A sont à la fenêtre ; deux places voisines ont le même "
              f"numéro de rangée et des lettres qui se suivent.<br>{plan}<br>Contraintes : {text}.<br>"
              "Combien de configurations différentes respectent ces contraintes ?")
    explain = (f"<strong>Méthode :</strong> on place d'abord {first}, puis les personnes qui ont une contrainte, "
               "puis les autres (principe multiplicatif), et on additionne les cas.<br>" + table
               + f"<br>Total : {' + '.join(str(cases.get(s, 0)) for s in seats if cases.get(s, 0))} = {len(good)}")
    return answer(ctx, prompt, len(good), explain,
                  f"Fais un tableau des cas selon la place de {first}. Dans chaque cas, place les autres contraintes, puis les "
                  "personnes libres (3 personnes libres sur 3 places : 3! = 6).")


def _walks(n: int) -> list[str]:
    half = n // 2
    return ["".join(s) for s in product("PF", repeat=n) if s.count("P") == half]


def _ruined(s: str) -> bool:
    score = 0
    for c in s:
        score += 1 if c == "P" else -1
        if score < 0:
            return True
    return False


@register("denombrement.prob_ruin")
def prob_ruin(ctx: GenContext) -> Generated:
    """Heads or tails, score +1/−1, back to 0 after n throws (PDF « La ruine à pile ou face »)."""
    n = {0: 4, 1: 6, 2: ctx.pick([6, 8])}[min(ctx.level, 2)]
    walks = _walks(n)
    story = (f"<strong>La ruine à pile ou face.</strong> Un joueur lance une pièce : pile = +1 point, face = −1 point. "
             f"Après {n} lancers, son score est de 0 (autant de piles que de faces).<br>")
    if ctx.rng.random() < 0.4:
        v = len(walks)
        return answer(ctx, story + f"De combien de façons différentes ses {n} lancers ont-ils pu se dérouler ?", v,
                      f"Il faut {n // 2} piles parmi {n} lancers : on choisit les places des piles.<br>"
                      f"{falling(n, n // 2)} : {n // 2}! = {perm(n, n // 2)} : {factorial(n // 2)} = {v}",
                      "Une partie est décidée par les numéros des lancers qui donnent pile.")
    safe = [w for w in walks if not _ruined(w)]
    v = len(walks) - len(safe)
    listing = ", ".join(safe)
    return answer(ctx, story + "Il est <em>passé par la ruine</em> si, à un moment, son score a été négatif. "
                               f"Parmi toutes les parties possibles, combien l'ont fait passer par la ruine ?", v,
                  f"Toutes les parties : {len(walks)} (choisir les {n // 2} piles parmi {n}).<br>"
                  f"On compte le contraire, les parties où le score reste ≥ 0 : elles commencent par P et, à chaque "
                  f"moment, il y a au moins autant de P que de F. Il y en a {len(safe)} : {listing}.<br>"
                  f"Passées par la ruine : {len(walks)} − {len(safe)} = {v}",
                  "Compte plutôt les parties qui ne passent jamais par la ruine (score toujours ≥ 0), puis soustrais du total.")


@register("denombrement.prob_plates")
def prob_plates(ctx: GenContext) -> Generated:
    """Number plates (PDF « Plaques d'immatriculation »)."""
    kind = ctx.pick({0: ["vaud"], 1: ["suisse", "vaud"], 2: ["suisse", "letters"]}[min(ctx.level, 2)])
    if kind == "vaud":
        k = ctx.rnd(4, 6)
        v = 10 ** k - 1
        return answer(ctx, f"<strong>Plaques.</strong> Dans un canton, une plaque porte l'abréviation du canton et un numéro "
                           f"de 1 à {k} chiffres (pas de 0 devant). Combien de plaques différentes dans ce canton ?", v,
                      f"Les numéros vont de 1 à {n_(10 ** k - 1)} : {n_(v)} plaques.<br>Pour {k} = 6 : 999 999 plaques, "
                      "alors que le canton de Vaud compte environ 850 000 habitants : en comptant aussi les motos, "
                      "remorques et camions, les plaques pourraient un jour manquer !",
                      "Écris le plus petit et le plus grand numéro.")
    if kind == "suisse":
        k = ctx.rnd(5, 6)
        v = 26 * (10 ** k - 1)
        return answer(ctx, f"<strong>Plaques.</strong> En Suisse (26 cantons), une plaque porte l'abréviation du canton et "
                           f"un numéro de 1 à {k} chiffres. Combien de plaques différentes dans toute la Suisse ?", v,
                      f"Par canton : {n_(10 ** k - 1)} numéros (de 1 à {n_(10 ** k - 1)}).<br>"
                      f"26 cantons : 26 · {n_(10 ** k - 1)} = {n_(v)}",
                      "Compte d'abord pour un canton, puis multiplie par le nombre de cantons.")
    v = 26 ** 4 * 1000
    return answer(ctx, "<strong>Plaques.</strong> En France, une plaque s'écrit AB-123-CD : 2 lettres, 3 chiffres "
                       "(de 000 à 999), 2 lettres. Combien de plaques sont possibles (sans aucune restriction) ?", v,
                  f"26 · 26 · 10 · 10 · 10 · 26 · 26 = 26<sup>4</sup> · 10<sup>3</sup> = {n_(26 ** 4)} · 1000 = {n_(v)}",
                  "Principe multiplicatif : une possibilité par position, 26 pour une lettre, 10 pour un chiffre.")


@register("denombrement.prob_toast")
def prob_toast(ctx: GenContext) -> Generated:
    """Everyone clinks glasses; a late guest arrives (PDF « Santé ! »)."""
    host, late = ctx.pick([("Laurent", "Floriane"), ("Maya", "Noé"), ("Sacha", "Elsa")])
    d = ctx.rnd(6, 18)
    story = (f"<strong>Santé !</strong> Pour son anniversaire, {host} a invité des amis : tout le monde trinque, chacun "
             f"une fois avec chacun. {late} arrive en retard ; on lui tend un verre et tout le monde trinque une 2e fois. "
             f"{host} compte {d} tintements de plus que la 1re fois. Tous les invités sont alors arrivés.<br>")
    explain0 = (f"{late} trinque avec chaque personne déjà là : les {d} tintements en plus, ce sont les siens. "
                f"Il y avait donc {d} personnes ({host} et {d - 1} invités).")
    if ctx.rng.random() < 0.5:
        return answer(ctx, story + f"Combien {host} a-t-il/elle d'invités ?", d,
                      f"{explain0}<br>Avec {late} : {d - 1} + 1 = {d} invités ({host} n'est pas un invité !).",
                      f"Avec qui {late} trinque-t-il/elle ? Attention : {host} ne compte pas comme invité.")
    v = comb(d + 1, 2)
    return answer(ctx, story + f"Combien y a-t-il eu de tintements après l'arrivée de {late} ?", v,
                  f"{explain0}<br>Maintenant {d + 1} personnes : {d + 1} · {d} : 2 = {v} tintements.",
                  "n personnes qui trinquent toutes ensemble : n(n − 1) : 2 tintements.")


@register("denombrement.prob_bench")
def prob_bench(ctx: GenContext) -> Generated:
    """Waiting room bench (PDF « Chez le dentiste »), with a constraint from level 1."""
    n = ctx.rnd(5, 7)
    names = ctx.shuffle(NAMES)[:n]
    listed = ", ".join(names[:-1]) + f" et {names[-1]}"
    story = f"<strong>Chez le dentiste.</strong> {listed} attendent sur un banc de {n} places."
    kind = "free" if ctx.level == 0 else ctx.pick(["together", "ends", "apart"] if ctx.level == 2 else ["together", "ends"])
    X, Y = names[0], names[1]
    if kind == "free":
        v = factorial(n)
        return answer(ctx, story + " De combien de façons différentes peuvent-ils s'asseoir ?", v,
                      f"1re place : {n} choix, puis {n - 1}… : {fact_str(n)} = {n_(v)}",
                      "Combien de choix pour la 1re place ? Et pour la 2e ?")
    if kind == "together":
        v = line_count(n, lambda p: abs(p.index(0) - p.index(1)) == 1)
        return answer(ctx, story + f" {X} et {Y} sont venus ensemble et veulent être côte à côte. Combien de dispositions ?", v,
                      f"Bloc {X}+{Y} : on range {n - 1} objets ({n - 1}! = {factorial(n - 1)}), 2 ordres dans le bloc.<br>"
                      f"2 · {factorial(n - 1)} = {n_(v)}", "Colle les deux personnes en un seul « bloc ».")
    if kind == "ends":
        v = line_count(n, lambda p: {p.index(0), p.index(1)} == {0, n - 1})
        return answer(ctx, story + f" {X} et {Y} veulent les deux places au bout du banc. Combien de dispositions ?", v,
                      f"{X} et {Y} : 2 façons d'occuper les deux bouts. Les {n - 2} autres : {n - 2}! = {factorial(n - 2)}.<br>"
                      f"2 · {factorial(n - 2)} = {n_(v)}", "Place d'abord les deux personnes qui ont une contrainte.")
    v = line_count(n, lambda p: abs(p.index(0) - p.index(1)) != 1)
    return answer(ctx, story + f" {X} et {Y} se sont disputés et ne veulent pas être côte à côte. Combien de dispositions ?", v,
                  f"Tout : {n}! = {n_(factorial(n))}. Côte à côte : 2 · {n - 1}! = {n_(2 * factorial(n - 1))}.<br>"
                  f"{n_(factorial(n))} − {n_(2 * factorial(n - 1))} = {n_(v)}",
                  "Compte le contraire (côte à côte), puis soustrais-le du total.")


def _paths(w: int, h: int, avoid=None, through=None) -> int:
    """Shortest paths on a grid from (0,0) to (w,h), steps right or up, counted step by step."""
    grid = [[0] * (h + 1) for _ in range(w + 1)]
    for x in range(w + 1):
        for y in range(h + 1):
            if (x, y) == avoid:
                continue
            grid[x][y] = 1 if (x, y) == (0, 0) else (grid[x - 1][y] if x else 0) + (grid[x][y - 1] if y else 0)
    if through:
        tx, ty = through
        return _paths(tx, ty) * _paths(w - tx, h - ty)
    return grid[w][h]


@register("denombrement.prob_paths")
def prob_paths(ctx: GenContext) -> Generated:
    w, h = (ctx.rnd(2, 3), ctx.rnd(2, 3)) if ctx.level == 0 else (ctx.rnd(3, 5), ctx.rnd(2, 4))
    story = (f"<strong>Chemins en ville.</strong> Les rues forment un quadrillage. Pour aller de la maison (coin en bas à "
             f"gauche) à l'école, il faut faire {w} pâtés de maisons vers la droite et {h} vers le haut, en allant "
             f"toujours vers la droite (D) ou vers le haut (H).")
    total = _paths(w, h)
    base = (f"Un chemin = un mot de {w + h} lettres avec {w} D et {h} H : on choisit les {h} places des H parmi {w + h}.<br>"
            f"{falling(w + h, h)} : {h}! = {perm(w + h, h)} : {factorial(h)} = {total}")
    if ctx.level < 2:
        return answer(ctx, story + " Combien de chemins différents ?", total, base,
                      "Écris un chemin comme un mot : DDHDH… Combien de mots possibles ? (Ou note à chaque carrefour le nombre de chemins qui y arrivent.)")
    tx, ty = ctx.rnd(1, w - 1), ctx.rnd(1, h - 1)
    v = _paths(w, h, through=(tx, ty))
    return answer(ctx, story + f" La boulangerie est au carrefour situé {tx} pâtés à droite et {ty} vers le haut. "
                               "Combien de chemins passent par la boulangerie ?", v,
                  f"Maison → boulangerie : {_paths(tx, ty)} chemins ; boulangerie → école ({w - tx} D, {h - ty} H) : "
                  f"{_paths(w - tx, h - ty)} chemins.<br>Principe multiplicatif : {_paths(tx, ty)} · {_paths(w - tx, h - ty)} = {v}",
                  "Coupe le trajet en deux parties et multiplie.")


@register("denombrement.prob_numbers")
def prob_numbers(ctx: GenContext) -> Generated:
    kinds = {0: ["digits_set", "distinct"], 1: ["distinct", "even_distinct", "digits_set_norep"],
             2: ["seven", "even_distinct", "greater"]}[min(ctx.level, 2)]
    kind = ctx.pick(kinds)
    if kind == "digits_set":
        s = ctx.rnd(3, 5)
        digits = "".join(str(i) for i in range(1, s + 1))
        v = sum(1 for x in range(100, 1000) if set(str(x)) <= set(digits))
        return answer(ctx, f"Combien de nombres à 3 chiffres peut-on écrire avec les chiffres {', '.join(digits)} "
                           "(on peut répéter un chiffre) ?", v, f"{s} · {s} · {s} = {v}", "Chaque position : combien de chiffres possibles ?")
    if kind == "digits_set_norep":
        s = ctx.rnd(4, 6)
        digits = "".join(str(i) for i in range(1, s + 1))
        v = sum(1 for x in range(100, 1000) if set(str(x)) <= set(digits) and len(set(str(x))) == 3)
        return answer(ctx, f"Combien de nombres à 3 chiffres tous différents peut-on écrire avec les chiffres {', '.join(digits)} ?",
                      v, f"{s} · {s - 1} · {s - 2} = {v}", "Sans répétition : le nombre de choix diminue de 1 à chaque position.")
    if kind == "distinct":
        v = sum(1 for x in range(100, 1000) if len(set(str(x))) == 3)
        return answer(ctx, "Combien de nombres à 3 chiffres ont trois chiffres différents ?", v,
                      "Centaines : 9 choix (pas 0) ; dizaines : 9 (0 permis, pas le chiffre des centaines) ; unités : 8.<br>9 · 9 · 8 = 648",
                      "Commence par le chiffre des centaines : il ne peut pas être 0.")
    if kind == "even_distinct":
        v = sum(1 for x in range(100, 1000) if len(set(str(x))) == 3 and x % 2 == 0)
        return answer(ctx, "Combien de nombres <strong>pairs</strong> à 3 chiffres ont trois chiffres différents ?", v,
                      "On sépare deux cas selon le chiffre des unités.<br>• Unités = 0 : centaines 9 choix, dizaines 8 : 9 · 8 = 72.<br>"
                      "• Unités = 2, 4, 6 ou 8 (4 choix) : centaines 8 choix (ni 0, ni le chiffre des unités), dizaines 8 : 4 · 8 · 8 = 256.<br>"
                      f"Total : 72 + 256 = {v}",
                      "Commence par les unités (contrainte « pair »), mais sépare le cas où l'unité est 0 : il change les choix des centaines.")
    if kind == "seven":
        v = sum(1 for x in range(100, 1000) if "7" in str(x))
        return answer(ctx, "Combien de nombres à 3 chiffres contiennent au moins un 7 ?", v,
                      f"Le contraire : aucun 7. Centaines : 8 choix (ni 0 ni 7), dizaines : 9, unités : 9 : 8 · 9 · 9 = 648.<br>"
                      f"Nombres à 3 chiffres : 900. Au moins un 7 : 900 − 648 = {v}",
                      "« Au moins un » : compte le contraire (aucun 7) et soustrais du total.")
    m = ctx.pick([300, 400, 500, 600])
    v = sum(1 for x in range(m + 1, 1000) if len(set(str(x))) == 3)
    first = m // 100
    return answer(ctx, f"Combien de nombres à 3 chiffres tous différents sont plus grands que {m} ?", v,
                  f"Centaines : {first}, …, 9, soit {10 - first} choix ({m} lui-même a deux 0, il ne compte pas). "
                  f"Puis dizaines : 9 choix, unités : 8.<br>{10 - first} · 9 · 8 = {v}",
                  "Le chiffre des centaines doit être au moins le premier chiffre de " + str(m) + ".")


@register("denombrement.prob_flags")
def prob_flags(ctx: GenContext) -> Generated:
    c = ctx.rnd(4, 7)
    if ctx.level == 0 or ctx.rng.random() < 0.4:
        v = sum(1 for p in product(range(c), repeat=3) if len(set(p)) == 3)
        return answer(ctx, f"<strong>Drapeaux.</strong> Un drapeau a 3 bandes verticales, chacune d'une couleur. On dispose de "
                           f"{c} couleurs et les 3 bandes sont de couleurs toutes différentes. Combien de drapeaux ?", v,
                      f"{c} · {c - 1} · {c - 2} = {v}", "Sans répétition, l'ordre des bandes compte.")
    v = sum(1 for p in product(range(c), repeat=3) if p[0] != p[1] and p[1] != p[2])
    return answer(ctx, f"<strong>Drapeaux.</strong> Un drapeau a 3 bandes verticales. On dispose de {c} couleurs ; deux bandes "
                       "<em>voisines</em> doivent être de couleurs différentes (la 1re et la 3e peuvent être pareilles). "
                       "Combien de drapeaux ?", v,
                  f"Bande du milieu ou de gauche : {c} choix ; la suivante : {c - 1} (pas la même que sa voisine) ; "
                  f"la 3e : {c - 1} (seulement différente du milieu).<br>{c} · {c - 1} · {c - 1} = {v}",
                  "La 3e bande n'a qu'une voisine : le milieu.")


@register("denombrement.prob_tournament")
def prob_tournament(ctx: GenContext) -> Generated:
    n = ctx.rnd(5, 16)
    kind = ctx.pick({0: ["one"], 1: ["one", "two"], 2: ["two", "inverse"]}[min(ctx.level, 2)])
    if kind == "one":
        v = comb(n, 2)
        return answer(ctx, f"<strong>Tournoi.</strong> {n} équipes s'affrontent : chaque équipe joue une fois contre chaque autre. "
                           "Combien de matchs ?", v, f"Chaque équipe joue {n - 1} matchs, et chaque match compte 2 équipes : "
                                                     f"{n} · {n - 1} : 2 = {v}",
                      "Combien de matchs joue une équipe ? Chaque match a-t-il été compté deux fois ?")
    if kind == "two":
        v = n * (n - 1)
        return answer(ctx, f"<strong>Championnat.</strong> {n} équipes jouent un match aller et un match retour contre chaque autre. "
                           "Combien de matchs en tout ?", v, f"Chaque paire joue 2 matchs : 2 · ({n} · {n - 1} : 2) = {n} · {n - 1} = {v}",
                      "Aller-retour : le double d'un tournoi simple.")
    t = comb(n, 2)
    return answer(ctx, f"<strong>Tournoi.</strong> Dans un tournoi où chaque équipe joue une fois contre chaque autre, il y a eu "
                       f"{t} matchs. Combien d'équipes ?", n,
                  f"n(n − 1) : 2 = {t}, donc n(n − 1) = {2 * t} = {n} · {n - 1}. Il y a {n} équipes.",
                  "Cherche deux nombres consécutifs dont le produit vaut le double du nombre de matchs.")


@register("denombrement.prob_committee")
def prob_committee(ctx: GenContext) -> Generated:
    g, b = ctx.rnd(4, 9), ctx.rnd(4, 9)
    if ctx.level < 2:
        v = comb(g, 2) * comb(b, 2)
        return answer(ctx, f"<strong>Comité.</strong> Une classe a {g} filles et {b} garçons. On forme un comité de 2 filles et "
                           "2 garçons (sans rôle). Combien de comités différents ?", v,
                      f"Filles : {g} · {g - 1} : 2 = {comb(g, 2)} ; garçons : {b} · {b - 1} : 2 = {comb(b, 2)}.<br>"
                      f"Et (on fait les deux choix) : {comb(g, 2)} · {comb(b, 2)} = {v}",
                      "Choisis les filles, puis les garçons, et multiplie.")
    v = comb(g + b, 3) - comb(b, 3)
    return answer(ctx, f"<strong>Comité.</strong> Une classe a {g} filles et {b} garçons. On forme un groupe de 3 élèves contenant "
                       "<em>au moins une fille</em>. Combien de groupes différents ?", v,
                  f"Tous les groupes de 3 : {g + b} · {g + b - 1} · {g + b - 2} : 6 = {comb(g + b, 3)}.<br>"
                  f"Groupes sans fille (3 garçons) : {b} · {b - 1} · {b - 2} : 6 = {comb(b, 3)}.<br>"
                  f"Au moins une fille : {comb(g + b, 3)} − {comb(b, 3)} = {v}",
                  "« Au moins une » : compte le contraire (aucune fille) et soustrais du total.")


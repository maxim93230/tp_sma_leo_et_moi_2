from collections import deque
import random

def table_rangs(prefs, m):
    n = len(prefs)
    rang = [[m] * m for _ in range(n)]
    for j in range(n):
        for pos, i in enumerate(prefs[j]):
            rang[j][i] = pos
    return rang

def gale_shapley(prefs_p, prefs_r, stats):
    n = len(prefs_p)
    rang_r = table_rangs(prefs_r, n)

    part = [None] * n 
    fiance_r = [None] * n 
    prochain = [0] * n 
    libres = deque(range(n))
    stats["propositions"] = 0

    while libres:
        i = libres.popleft()
        if prochain[i] >= n:
            continue

        j = prefs_p[i][prochain[i]]
        prochain[i] += 1
        stats["propositions"] += 1

        if fiance_r[j] is None:
            part[i] = j
            fiance_r[j] = i
        else:
            i_actuel = fiance_r[j]
            if rang_r[j][i] < rang_r[j][i_actuel]:
                part[i] = j
                fiance_r[j] = i
                part[i_actuel] = None
                libres.append(i_actuel)
            else:
                libres.append(i)
    return part

def paires_instables(part, prefs_p, prefs_r):
    n = len(prefs_p)
    rang_p = table_rangs(prefs_p, n)
    rang_r = table_rangs(prefs_r, n)

    part_r = [None] * n
    for i, j in enumerate(part):
        part_r[j] = i

    instables = []
    for i in range(n):
        for j in range(n):
            if part[i] != j:
                if (rang_p[i][j] < rang_p[i][part[i]] and rang_r[j][i] < rang_r[j][part_r[j]]):
                    instables.append((i, j))
    return instables

def est_stable(part, prefs_p, prefs_r):
    return len(paires_instables(part, prefs_p, prefs_r)) == 0

def hopitaux_residents_listes_completes(prefs_r, prefs_h, capacites, stats):
    nr = len(prefs_r)
    nh = len(prefs_h)
    rang_h = table_rangs(prefs_h, nr)

    admis = [[] for _ in range(nh)]
    prochain = [0] * nr
    libres = deque(range(nr))
    stats["propositions"] = 0

    while libres:
        i = libres.popleft()
        if prochain[i] >= nh:
            continue

        h = prefs_r[i][prochain[i]]
        prochain[i] += 1
        stats["propositions"] += 1

        if len(admis[h]) < capacites[h]:
            admis[h].append(i)
        else:
            pire = max(admis[h], key=lambda r: rang_h[h][r])
            if rang_h[h][i] < rang_h[h][pire]:
                admis[h].remove(pire)
                admis[h].append(i)
                libres.append(pire)
            else:
                libres.append(i)

    return admis

def affectation_valide(admis, prefs_r, prefs_h, capacites):
    nr = len(prefs_r)
    nh = len(prefs_h)
    if len(admis) != nh:
        return False

    vus = set()
    for j in range(nh):
        if len(admis[j]) > capacites[j]:
            return False
        for i in admis[j]:
            if i < 0 or i >= nr or i in vus:
                return False
            if j not in prefs_r[i] or i not in prefs_h[j]:
                return False
            vus.add(i)
    return True

def hopitaux_residents(prefs_r, prefs_h, capacites, stats):
    nr = len(prefs_r)
    nh = len(prefs_h)
    rang_h = table_rangs(prefs_h, nr)

    admis = [[] for _ in range(nh)]
    prochain = [0] * nr
    libres = deque(range(nr))
    stats["propositions"] = 0

    while libres:
        i = libres.popleft()

        if prochain[i] >= len(prefs_r[i]):
            continue

        h = prefs_r[i][prochain[i]]
        prochain[i] += 1
        stats["propositions"] += 1

        if rang_h[h][i] == nr or capacites[h] == 0:
            libres.append(i)
            continue

        if len(admis[h]) < capacites[h]:
            admis[h].append(i)
        else:
            pire = max(admis[h], key=lambda r: rang_h[h][r])
            if rang_h[h][i] < rang_h[h][pire]:
                admis[h].remove(pire)
                admis[h].append(i)
                libres.append(pire)
            else:
                libres.append(i)
    return admis

def paires_instables_hr(admis, prefs_r, prefs_h, capacites):
    nr = len(prefs_r)
    nh = len(prefs_h)
    rang_r = table_rangs(prefs_r, nh)
    rang_h = table_rangs(prefs_h, nr)

    aff_r = [None] * nr
    for j in range(nh):
        for i in admis[j]:
            aff_r[i] = j

    instables = []
    for i in range(nr):
        for j in range(nh):
            if aff_r[i] == j:
                continue
            if rang_r[i][j] == nh or rang_h[j][i] == nr:
                continue
            i_prefere_j = (aff_r[i] is None) or (rang_r[i][j] < rang_r[i][aff_r[i]])
            if not i_prefere_j:
                continue
            if len(admis[j]) < capacites[j]:
                instables.append((i, j))
            elif len(admis[j]) > 0:
                pire = max(admis[j], key=lambda r: rang_h[j][r])
                if rang_h[j][i] < rang_h[j][pire]:
                    instables.append((i, j))
    return instables

def generer_instance_mariage(n):
    prefs_p = [random.sample(range(n), n) for _ in range(n)]
    prefs_r = [random.sample(range(n), n) for _ in range(n)]
    return prefs_p, prefs_r

def generer_instance_incomplete(nr, nh, taux=0.5):
    kr = max(1, int(nh * taux))
    kh = max(1, int(nr * taux))
    prefs_r = [random.sample(range(nh), kr) for _ in range(nr)]
    prefs_h = [random.sample(range(nr), kh) for _ in range(nh)]
    capacites = [1] * nh
    for _ in range(nr - nh):
        capacites[random.randrange(nh)] += 1
    return prefs_r, prefs_h, capacites


if __name__ == "__main__":

    prefs_hommes = [
        [0, 1, 2],  # Xavier : Amy, Bea, Claire
        [1, 0, 2],  # Yohan  : Bea, Amy, Claire
        [0, 1, 2],  # Zach   : Amy, Bea, Claire
    ]
    prefs_femmes = [
        [0, 1, 2],  # Amy    : Xavier, Yohan, Zach
        [0, 1, 2],  # Bea    : Xavier, Yohan, Zach
        [1, 0, 2],  # Claire : Yohan, Xavier, Zach
    ]

    stats = {}
    couplage = gale_shapley(prefs_hommes, prefs_femmes, stats)
    print("Couplage :", couplage)
    print("Propositions :", stats["propositions"])

    couplage_nul = [2, 0, 1]

    print("Stable :", est_stable(couplage, prefs_hommes, prefs_femmes))
    print("Instable :", est_stable(couplage_nul, prefs_hommes, prefs_femmes))

    random.seed(42)
    nb_instances = 500

    for n in [5, 10, 20, 50]:
        total_props = 0
        tous_stables = True
        for _ in range(nb_instances):
            pp, pr = generer_instance_mariage(n)
            st = {}
            part = gale_shapley(pp, pr, st)
            total_props += st["propositions"]
            if not est_stable(part, pp, pr):
                tous_stables = False
        print(
            f"n={n:2d} ({nb_instances} instances) -> stable={tous_stables}, "
            f"propositions moyennes={total_props / nb_instances:.2f} (max"
            f" théorique={n*n})"
        )

    print("Réponse 1.3 : Non notre mesure ne prouve pas que le résultat est toujours stable, on ne peut pas affirmer qu'on ne trouvera pas un contre-exemple, qui invaliderait donc la propriété, avec d'autres valeurs. Un seul échec aurait prouvé que la propriété est fausse.")

    print("Exo 2 --------------------------")
    # Internes 0..4 (I1..I5), Hôpitaux 0..2 (H1..H3)
    prefs_r_ex2 = [
        [1, 0, 2],  # I1 : H2, H1, H3
        [2, 1, 0],  # I2 : H3, H2, H1
        [2, 1, 0],  # I3 : H3, H2, H1
        [0, 2, 1],  # I4 : H1, H3, H2
        [2, 1, 0],  # I5 : H3, H2, H1
    ]
    prefs_h_ex2 = [
        [1, 0, 2, 3, 4],  # H1 (2 pl.) : I2, I1, I3, I4, I5
        [2, 4, 0, 1, 3],  # H2 (2 pl.) : I3, I5, I1, I2, I4
        [0, 3, 2, 1, 4],  # H3 (1 pl.) : I1, I4, I3, I2, I5
    ]
    capacites_ex2 = [2, 2, 1]

    stats = {}
    admis = hopitaux_residents_listes_completes(
        prefs_r_ex2, prefs_h_ex2, capacites_ex2, stats
    )
    print("Admis :", admis)
    print("Propositions :", stats["propositions"])

    nb_reg = 200
    n = 15
    ok_reg = True
    for _ in range(nb_reg):
        pp, pr = generer_instance_mariage(n)
        s1, s2 = {}, {}
        part_gs = gale_shapley(pp, pr, s1)
        admis_hr = hopitaux_residents_listes_completes(pp, pr, [1] * n, s2)
        part_hr = [None] * n
        for j, liste in enumerate(admis_hr):
            part_hr[liste[0]] = j
        if part_gs != part_hr or s1["propositions"] != s2["propositions"]:
            ok_reg = False
    print(f"Non-régression Ex 2 ({nb_reg} instances, n={n}) : {ok_reg}")  # True

    nb_inst = 300
    for nr, nh in [(10, 3), (30, 6), (60, 10)]:
        ok_valide = True
        ok_stable = True
        total_props = 0
        for _ in range(nb_inst):
            prefs_r = [random.sample(range(nh), nh) for _ in range(nr)]
            prefs_h = [random.sample(range(nr), nr) for _ in range(nh)]
            capacites = [1] * nh
            for _ in range(nr - nh):
                capacites[random.randrange(nh)] += 1

            st = {}
            admis = hopitaux_residents_listes_completes(prefs_r, prefs_h, capacites, st)
            total_props += st["propositions"]
            if not affectation_valide(admis, prefs_r, prefs_h, capacites):
                ok_valide = False
            if len(paires_instables_hr(admis, prefs_r, prefs_h, capacites)) != 0:
                ok_stable = False
        print(
            f"nr={nr:2d}, nh={nh:2d} ({nb_inst} instances) -> valide={ok_valide}, "
            f"stable={ok_stable}, props_moy={total_props / nb_inst:.2f} (borne"
            f" nr*nh={nr*nh})"
        )

    print("Exo 3 ------------------------")

    ok_reg = True
    for _ in range(nb_reg):
        prefs_r = [random.sample(range(5), 5) for _ in range(25)]
        prefs_h = [random.sample(range(25), 25) for _ in range(5)]
        capacites = [5, 5, 5, 5, 5]
        s1, s2 = {}, {}
        res1 = hopitaux_residents_listes_completes(prefs_r, prefs_h, capacites, s1)
        res2 = hopitaux_residents(prefs_r, prefs_h, capacites, s2)
        if res1 != res2 or s1["propositions"] != s2["propositions"]:
            ok_reg = False
    print(f"Non-régression Ex 3 ({nb_reg} instances) : {ok_reg}")

    for nr, nh in [(10, 4), (30, 8), (60, 12)]:
        somme_affectes = 0
        somme_vides = 0
        tous_stables = True
        for _ in range(nb_inst):
            pr, ph, cap = generer_instance_incomplete(nr, nh, taux=0.5)
            st = {}
            admis = hopitaux_residents(pr, ph, cap, st)
            nb_aff = sum(len(a) for a in admis)
            nb_vides = sum(cap) - nb_aff
            somme_affectes += nb_aff
            somme_vides += nb_vides
            if not (affectation_valide(admis, pr, ph, cap) and len(paires_instables_hr(admis, pr, ph, cap)) == 0):
                tous_stables = False
        print(
            f"nr={nr:2d}, nh={nh:2d} ({nb_inst} inst.) -> affectés"
            f" moy={somme_affectes/nb_inst:.2f}, places"
            f" vides moy={somme_vides/nb_inst:.2f}, stable={tous_stables}"
        )
    print("Réponses 3.3 : On remarque que le nombre de résidents affectés en moyenne + le nombre de places vides en moyennes = nombre de résidents totaux, on remarque également que c'est également stable")






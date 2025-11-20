from typing_extensions import Concatenate
import os
import re
from itertools import product

def contrainte_liaison(data,cout):
    n = len(data.stations)
    list_final = []
    list_des_porter = []

    for a, b in data.links:
        porter1 = f"{a} {b + n}"
        porter2= f"{b} {a + n}"
        list_des_porter.append(porter1)
        e_dom_a = data.stations[a].e_dom
        r_dom_a = data.stations[a].r_dom
        e_dom_b = data.stations[b].e_dom
        r_dom_b = data.stations[b].r_dom

        # Utilisation de itertools.product pour éviter 4 boucles imbriquées
        liste_des_combinaison = [
            [e_dom_a.index(ei), r_dom_b.index(rj), cout ]
            for ei, rj in product(e_dom_a, r_dom_b)
            if abs(ei - rj) > 0
        ]
        if liste_des_combinaison:
            list_final.append(liste_des_combinaison)
        else:
            # On enlève directement le porter si la liste est vide
            list_des_porter.pop()

        list_des_porter.append(porter2)
        liste_des_combinaison1 = [
            [e_dom_b.index(ej),  r_dom_a.index(ri),cout]
            for ej, ri in product( e_dom_b, r_dom_a)
            if abs(ej - ri) > 0
        ]

        if liste_des_combinaison:
            list_final.append(liste_des_combinaison1)
        else:
            # On enlève directement le porter si la liste est vide
            list_des_porter.pop()

    return list_des_porter, list_final


def contrainte_em_re_station(data,cout):
    n = len(data.stations)
    list_final = []
    list_des_porter = []

    for idx, station in enumerate(data.stations):
        porter = f"{idx} {idx + n}"
        e_dom = station.e_dom
        r_dom = station.r_dom
        delta = station.delta

        liste_des_combinaison = [
            [e_dom.index(em), r_dom.index(rec), cout]
            for em, rec in product(e_dom, r_dom)
            if abs(delta - abs(em - rec))> 0
        ]

        if liste_des_combinaison:
            list_des_porter.append(porter)
            list_final.append(liste_des_combinaison)

    return list_des_porter, list_final


def sous_fonction_contrainte_interference(stations, x, y, delta,cout):
    n = len(stations)
    em_i, em_j = stations[x].e_dom, stations[y].e_dom
    rec_i, rec_j = stations[x].r_dom, stations[y].r_dom

    def sous_fonction(x, y, tab1, tab2, delta1,cout):
        tab1_tab2 = [
            [tab1.index(i), tab2.index(j), cout]
            for i, j in product(tab1, tab2)
            if abs(i - j) < delta1
        ]
        return f"{x} {y}", tab1_tab2

    entete = []
    couple = []

    for a, b, tab1, tab2 in [
        (x, y, em_i, em_j),
        (x + n, y + n, rec_i, rec_j),
        (x, y + n, em_i, rec_j),
        (x + n, y, rec_i, em_j)
    ]:
        ent, tab = sous_fonction(a, b, tab1, tab2, delta,cout)
        if tab:  # on ignore les couples vides
            entete.append(ent)
            couple.append(tab)

    return entete, couple


def contrainte_interference(data,cout):
    list_des_porter = []
    list_final = []

    for inter in data.interferences:
        entete, couple = sous_fonction_contrainte_interference(
            data.stations, inter.i, inter.j, inter.delta
        ,cout)
        list_des_porter.extend(entete)
        list_final.extend(couple)

    return list_des_porter, list_final


def taille_dom(data):
    return [len(st.e_dom) for st in data.stations] + [len(st.r_dom) for st in data.stations]


def ecriture_cost_fonc(f, ariete, list_des_porter, default_cost,list_final):
    for entete, contraintes in zip(list_des_porter, list_final):
        if contraintes:
            f.write(f"{ariete} {entete} {default_cost} {len(contraintes)} \n")
            f.writelines(' '.join(map(str, c)) + "\n" for c in contraintes)


def ecrire_entete(f, name, nb_variable, dom_max, nb_f_count, list_taille_dom):
    f.write(f"{name} {nb_variable} {dom_max} {nb_f_count} 45000\n")
    f.write(' '.join(map(str, list_taille_dom)) + "\n")

def ecriture_file(f,data,name):
    list_taille_dom= taille_dom(data)
    #dom_max=max(list(data.E)+list(data.R))
    dom_max=max(list_taille_dom)
    nb_variable= 2* len(data.stations)
    nb_f_count=0
    list_des_porter1,list_final1=contrainte_liaison(data,1)
    nb_f_count+= len(list_des_porter1)
    list_des_porter2,list_final2=contrainte_em_re_station(data,10)
    nb_f_count+= len(list_des_porter2)
    list_des_porter3,list_final3=contrainte_interference(data,100)
    nb_f_count+= len(list_des_porter3)
    ecrire_entete(f,name,nb_variable, dom_max,nb_f_count,list_taille_dom)
    ecriture_cost_fonc(f,2,list_des_porter1,0,list_final1 )
    ecriture_cost_fonc(f,2,list_des_porter2,0,list_final2)
    ecriture_cost_fonc(f,2,list_des_porter3,0,list_final3)

def ecriture(fichier_wcsp,i):
    name="cellar"+str(i)+".wcsp"
    print(name)
    data = load_problem_from_file(fichier_wcsp)
    f= open(name,"w")
    ecriture_file(f,data,"cellar"+str(i))
    f.close()




def extract_nums(filename):
    nums = re.findall(r'[\d.]+', filename)
    return [float(x) for x in nums]

fichier_wcsp = sorted(fichier_wcsp, key=extract_nums)
for files in range(10):
    file= fichier_wcsp[files]
    print(file)
    ecriture(file,files)
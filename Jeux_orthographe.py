import os
import random
from datetime import date, timedelta
from pathlib import Path


DOSSIER = Path(__file__).resolve().parent
FICHIER_MOTS = DOSSIER / "dictionnaire_francais.txt"
FICHIER_SCORE = DOSSIER / "score.txt"
FICHIER_JOUR = DOSSIER / "Motdujour.txt"
FICHIER_WINSTREAK = DOSSIER / "winstreak.txt"
FICHIER_PARTICIPATION = DOSSIER / "participation_jour.txt"


def charger_scores():
    scores = {}

    try:
        with open(FICHIER_SCORE, "r", encoding="utf-8") as fichier:
            for numero, ligne in enumerate(fichier, start=1):
                if not ligne.strip():
                    continue

                try:
                    joueur, score = ligne.strip().rsplit(";", 1)
                    scores[joueur] = int(score)
                except ValueError:
                    print(f"Attention : ligne {numero} invalide dans score.txt.")
    except FileNotFoundError:
        pass

    return scores


def sauvegarder_scores(scores):
    with open(FICHIER_SCORE, "w", encoding="utf-8") as fichier:
        for joueur, score in scores.items():
            fichier.write(f"{joueur};{score}\n")


def etat_mot_du_jour(joueur):
    aujourd_hui = date.today().isoformat()
    try:
        with open(FICHIER_PARTICIPATION, "r", encoding="utf-8") as fichier:
            for ligne in fichier:
                parties = ligne.rstrip("\r\n").split(";", 2)
                if (
                    len(parties) >= 2
                    and parties[0] == aujourd_hui
                    and parties[1] == joueur
                ):
                    # Les anciennes lignes date;joueur indiquent une victoire.
                    return parties[2] if len(parties) == 3 else "trouve"
    except FileNotFoundError:
        pass
    return None


def enregistrer_partie_du_jour(joueur, resultat):
    aujourd_hui = date.today().isoformat()
    with open(FICHIER_PARTICIPATION, "a", encoding="utf-8") as fichier:
        fichier.write(f"{aujourd_hui};{joueur};{resultat}\n")


def afficher_menu():
    print("\n********************** MENU **********************")
    print("* 1 - découvrir un mot                           *")
    print("* 2 - proposer une réponse                       *")
    print("* 3 - afficher les scores                        *")
    print("* 4 - demander un indice                         *")
    print("* 5 - tricher                                    *")
    print("* 6 - s'entrainer                                *")
    print("* 7 - quitter                                    *")
    print("* 8 - voir les winstreak                          *")
    return input("* Votre choix : ").strip()


def mot_aleatoire():
    try:
        with open(FICHIER_MOTS, "r", encoding="utf-8") as fichier:
            mots = []
            for ligne in fichier:
                if ";" in ligne:
                    mot, definition = ligne.strip().split(";", 1)
                    if mot.strip():
                        mots.append((mot.strip(), definition.strip()))
    except FileNotFoundError:
        print("Impossible de trouver dictionnaire_francais.txt.")
        print("Place-le dans le même dossier que ce programme.")
        return None

    if not mots:
        print("Le fichier dictionnaire_francais.txt ne contient aucun mot.")
        return None

    return random.choice(mots)


def mot_du_jour():
    date_aujourdhui = date.today().isoformat()

    try:
        with open(FICHIER_JOUR, "r", encoding="utf-8") as fichier:
            for ligne in fichier:
                parties = ligne.rstrip("\n").split(";", 2)
                if len(parties) == 3 and parties[0] == date_aujourdhui:
                    return parties[1].strip(), parties[2].strip()
    except FileNotFoundError:
        pass

    tirage = mot_aleatoire()
    if tirage is None:
        return None

    mot, definition = tirage
    with open(FICHIER_JOUR, "w", encoding="utf-8") as fichier:
        fichier.write(f"{date_aujourdhui};{mot};{definition}\n")
    return mot, definition


def afficher_mot(mot, lettres_revelees):
    for index, lettre in enumerate(mot):
        if index in lettres_revelees:
            print(lettre, end=" ")
        else:
            print("_", end=" ")
    print()

def charger_winstreak():
    winstreaks = {}
    try:
        with open(FICHIER_WINSTREAK, "r", encoding="utf-8") as fichier:
            for numero, ligne in enumerate(fichier, start=1):
                if not ligne.strip():
                    continue
                try:
                    joueur, streak, derniere_victoire = ligne.rstrip("\n").rsplit(
                        ";", 2
                    )
                    winstreaks[joueur] = (
                        int(streak),
                        date.fromisoformat(derniere_victoire),
                    )
                except ValueError:
                    print(f"Attention : ligne {numero} invalide dans winstreak.txt.")
    except FileNotFoundError:
        pass

    limite = date.today() - timedelta(days=1)
    changement = False
    for joueur, (serie, derniere_victoire) in winstreaks.items():
        if derniere_victoire < limite and serie != 0:
            winstreaks[joueur] = (0, derniere_victoire)
            changement = True

    if changement:
        sauvegarder_winstreak(winstreaks)

    return winstreaks


def sauvegarder_winstreak(winstreaks):
    with open(FICHIER_WINSTREAK, "w", encoding="utf-8") as fichier:
        for joueur, (streak, derniere_victoire) in winstreaks.items():
            fichier.write(f"{joueur};{streak};{derniere_victoire.isoformat()}\n")


def enregistrer_victoire(joueur, winstreaks):
    aujourd_hui = date.today()
    ancienne_serie = winstreaks.get(joueur)

    if ancienne_serie is not None and ancienne_serie[1] == aujourd_hui:
        return ancienne_serie[0]

    if (
        ancienne_serie is not None
        and ancienne_serie[1] == aujourd_hui - timedelta(days=1)
    ):
        serie = ancienne_serie[0] + 1
    else:
        serie = 1

    winstreaks[joueur] = (serie, aujourd_hui)
    sauvegarder_winstreak(winstreaks)
    return serie


def afficher_winstreak(scores, winstreaks):
    joueurs = set(scores) | set(winstreaks)
    if not joueurs:
        print("Aucun participant enregistré pour le moment.")
        return

    aujourd_hui = date.today()
    hier = aujourd_hui - timedelta(days=1)
    print("\nWinstreak des participants :")
    for joueur in sorted(joueurs):
        serie, derniere_victoire = winstreaks.get(joueur, (0, None))
        if derniere_victoire not in (aujourd_hui, hier):
            serie = 0
        print(f"{joueur} : {serie} jour(s)")


def entraînement():
    print("\nMode entraînement :")
    while True:
        tirage = mot_aleatoire()
        if tirage is None:
            return
        mot, definition = tirage
        lettres_revelees = {0, len(mot) - 1}
        afficher_mot(mot, lettres_revelees)

        while True:
            proposition = input(
                "Propose un mot (ou tape 'exit' pour quitter l'entraînement) : "
            ).strip()
            if proposition.lower() == "exit":
                return

            if proposition.casefold() == mot.casefold():
                print("Bravo ! Tu as trouvé le mot.")
                break
            else:
                erreurs = compter_erreurs(mot.casefold(), proposition.casefold())
                print(f"Dommage ! Tu as fait {erreurs} erreur(s) d'orthographe.")
                afficher_lettre_juste(mot.casefold(), proposition.casefold())
                afficher_mot(mot, lettres_revelees)


def compter_erreurs(mot, proposition):
    erreurs = sum(
        lettre_mot != lettre_proposition
        for lettre_mot, lettre_proposition in zip(mot, proposition)
    )
    return erreurs + abs(len(mot) - len(proposition))


def afficher_lettre_juste(mot, proposition):
    lettres_justes = [
        lettre_mot if lettre_mot == lettre_proposition else "_"
        for lettre_mot, lettre_proposition in zip(mot, proposition)
    ]
    print("Lettres justes : " + " ".join(lettres_justes))


def supprimer_joueur(joueur):
    scores = charger_scores()
    winstreaks = charger_winstreak()
    supprime = False

    if joueur in scores:
        del scores[joueur]
        sauvegarder_scores(scores)
        print(f"Le joueur '{joueur}' a été supprimé des scores.")
        supprime = True

    if joueur in winstreaks:
        del winstreaks[joueur]
        sauvegarder_winstreak(winstreaks)
        print(f"Le joueur '{joueur}' a été supprimé des winstreaks.")
        supprime = True

    try:
        with open(FICHIER_PARTICIPATION, "r", encoding="utf-8") as fichier:
            lignes = fichier.readlines()
    except FileNotFoundError:
        lignes = []

    lignes_conservees = [
        ligne for ligne in lignes
        if (
            len(ligne.rstrip("\r\n").split(";", 2)) < 2
            or ligne.rstrip("\r\n").split(";", 2)[1] != joueur
        )
    ]
    if len(lignes_conservees) != len(lignes):
        with open(FICHIER_PARTICIPATION, "w", encoding="utf-8") as fichier:
            fichier.writelines(lignes_conservees)
        print(f"Les participations de '{joueur}' ont été supprimées.")
        supprime = True

    if not supprime:
        print(f"Aucune donnée trouvée pour le joueur '{joueur}'.")


def donner_indice(definition, mot, lettres_revelees, definition_utilisee):
    print("1 - Voir la définition (coûte 3 points)")
    print("2 - Révéler une lettre (coûte 1 point)")
    choix = input("Ton choix : ").strip()

    if choix == "1":
        if definition_utilisee:
            print("Tu as déjà utilisé la définition pour ce mot.")
            return 0, definition_utilisee
        print(f"Définition : {definition or 'Aucune définition disponible.'}")
        return 3, True

    if choix == "2":
        lettres_cachees = [
            index for index in range(len(mot))
            if index not in lettres_revelees
        ]
        if not lettres_cachees:
            print("Il n'y a plus de lettre à révéler.")
            return 0, definition_utilisee

        index = random.choice(lettres_cachees)
        lettres_revelees.add(index)
        print(f"Indice : la lettre en position {index + 1} est « {mot[index]} ».")
        return 1, definition_utilisee

    print("Choix invalide.")
    return 0, definition_utilisee


def main():
    joueur = input("Ton nom : ").strip()
    if not joueur:
        joueur = "Joueur"

    scores = charger_scores()
    scores.setdefault(joueur, 0)
    winstreaks = charger_winstreak()

    mot_actuel = None
    definition_actuelle = ""
    mot_resolu = False
    triche_utilisee = False
    penalite = 0
    definition_utilisee = False
    lettres_revelees = set()

    while True:
        choix = afficher_menu()

        if choix == "1":
            etat = etat_mot_du_jour(joueur)
            if etat is not None:
                if etat == "triche":
                    print(
                        "Tu as terminé le mot du jour sans le trouver. "
                        "Tu peux t'entraîner (option 6)."
                    )
                else:
                    print(
                        "Tu as déjà trouvé le mot du jour. "
                        "Tu peux t'entraîner (option 6)."
                    )
                continue

            if mot_actuel is not None and not mot_resolu:
                print("Tu as déjà un mot en cours :")
                afficher_mot(mot_actuel, lettres_revelees)
                continue

            tirage = mot_du_jour()
            if tirage is None or tirage[0] is None:
                mot_actuel = None
                continue
            mot_actuel, definition_actuelle = tirage
            mot_resolu = False
            triche_utilisee = False
            penalite = 0
            definition_utilisee = False
            lettres_revelees = {0, len(mot_actuel) - 1}
            afficher_mot(mot_actuel, lettres_revelees)

        elif choix == "2":
            etat = etat_mot_du_jour(joueur)
            if etat is not None:
                if etat == "triche":
                    print(
                        "Tu as terminé le mot du jour sans le trouver. "
                        "Tu peux t'entraîner (option 6)."
                    )
                else:
                    print(
                        "Tu as déjà trouvé le mot du jour. "
                        "Tu peux t'entraîner (option 6)."
                    )
                continue

            if mot_actuel is None:
                print("Découvre d'abord un mot avec l'option 1.")
                continue

            if mot_resolu or triche_utilisee:
                print(
                    "Tu as déjà trouvé le mot du jour. "
                    "Tire-en un nouveau avec l'option 6."
                )
                continue

            proposition = input("Propose un mot : ").strip()

            if proposition.casefold() == mot_actuel.casefold():
                print("Bravo !")
                points = max(0, len(mot_actuel) - penalite)
                if not triche_utilisee:
                    scores[joueur] += points
                    print(f"Tu gagnes {points} point(s) !")
                    serie = enregistrer_victoire(joueur, winstreaks)
                    print(f"Ton winstreak est maintenant de {serie} jour(s) !")
                enregistrer_partie_du_jour(joueur, "trouve")
                mot_resolu = True
                sauvegarder_scores(scores)
            else:
                print("Dommage !")
                erreurs = compter_erreurs(mot_actuel.casefold(), proposition.casefold())
                print(f"Tu as fait {erreurs} erreur(s) d'orthographe.")
                afficher_lettre_juste(mot_actuel.casefold(), proposition.casefold())

        elif choix == "3":
            print("\nScores :")
            for nom, score in sorted(scores.items()):
                print(f"{nom} : {score}")

        elif choix == "4":
            if mot_actuel is None:
                print("Découvre d'abord un mot avec l'option 1.")
            elif mot_resolu or triche_utilisee:
                print("Ce mot est déjà terminé. Tire-en un nouveau avec l'option 6.")
            else:
                cout, definition_utilisee = donner_indice(
                    definition_actuelle,
                    mot_actuel,
                    lettres_revelees,
                    definition_utilisee,
                )
                penalite += cout
                afficher_mot(mot_actuel, lettres_revelees)

        elif choix == "5":
            if mot_actuel is None:
                print("Découvre d'abord un mot avec l'option 1.")
            elif mot_resolu:
                print("Tu as déjà trouvé ce mot.")
            else:
                print(
                    f"Le mot était : {mot_actuel}. "
                    "Aucun point ne sera gagné pour ce mot."
                )
                triche_utilisee = True
                mot_resolu = True
                enregistrer_partie_du_jour(joueur, "triche")

        elif choix == "6":
            entraînement()
        
        elif choix == "7":
            sauvegarder_scores(scores)
            print(f"Au revoir, {joueur} !")
            break

        elif choix == "8":
            afficher_winstreak(scores, winstreaks)

        elif choix == "9":
            if joueur == "Florian":
                mot_de_passe_admin = os.environ.get("JEU_ORTHOGRAPHE_ADMIN_PASSWORD")
                if not mot_de_passe_admin:
                    print("La variable JEU_ORTHOGRAPHE_ADMIN_PASSWORD n'est pas définie.")
                    continue
                mdp = input("Mot de passe : ").strip()
                if mdp != mot_de_passe_admin:
                    print("Mot de passe incorrect.")
                    continue
                else:
                    joueur_a_supp = input("Nom du joueur à supprimer : ").strip()
                    supprimer_joueur(joueur_a_supp)
                    scores.pop(joueur_a_supp, None)
                    winstreaks.pop(joueur_a_supp, None)
                    continue
        else:
            print("Choix invalide.")


if __name__ == "__main__":
    main()


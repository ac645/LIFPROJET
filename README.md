# Cell

![Screenshot](assets/screenshot.png)

Cell est un logiciel de visualisation d'automate cellulaire.

## Fonctionnalités

- Possibilité de mettre la simulation en pause, d'avancer d'une seule étape à la fois, de nettoyer la grille ou de la peupler aléatoirement.
- Modification par l'utilisateur de la grille en pleine simulation
- Accélération de la vitesse de la simulation
- Zoom
- Grille infinie
- Générations procédurales de veines
- Plusieurs automates cellulaires fournis :
  * Jeu de la vie et ses variations (Day & Night, HighLife)
  * Automates inédits : _Survival of Environment_ et _Squid Game_
- Création d'automates cellulaires simplifiée
- Configuration extensive des automates cellulaires incluant :
  * le changement d'état
  * un coloriage des cellules en fonction de leur état
  * leur interaction avec leur environnement
  * définition de motif apparaissant au lancement de la simulation
  * leur vitesse d'évolution
  * la définition de poids pour le peuplement aléatoire de la grille
- Visualisation de statistiques sur la session en cours via le serveur Dash local
- Export des données de session (format CSV ou JSON)

## Installation

```bash
pip install -r requirements.txt
```

### Dépendances

- `pygame`
- `pygame_widgets`
- `pandas`

### Dépendances optionnelles

- `dash`
- `Flask`
- `plotly`

Ces dépendances sont requises pour utiliser le serveur Dash local affichant des statistiques sur la session en cours. Cell fonctionnera même si une des dépendances ci-dessus n'est pas installée, à condition qu'il ne soit pas lancé avec l'argument `--dash-server`.

## Lancement

```bash
python main.py
```

### Arguments CLI

- `-h`, `--help`: affichage de l'aide
- `--debug`: activation du mode debug
- `--dash-server`: lancement du serveur local Dash
- `--no-threading`: désactivation du multiprocessing
- `-r`, `--rules {GAME_OF_LIFE,HIGH_LIFE,DAY_AND_NIGHT,SURVIVAL,SQUID_GAME}`: choix des règles pour la simulation

## Manuel

### Boutons

- ⏸️/▶️ : mettre en pause la simulation
- ⏭️ : avancer la simulation d'une étape à la fois
- 🧽 : nettoyer la grille
- 🎥 : appuyer pour commencer l'enregistrement de la session, le bouton s'affiche alors en vert. Rappuyer pour arrêter la simulation. Un fichier  sera exporté dans le dossier de travail courant (CWD).
- 🎲 : peupler la grille aléatoirement

### Touches

- `Clic gauche` : ajout d'une cellule à l'endroit pointé par la souris.
- `Clic droite` : suppression d'une cellule à l'endroit pointé par la souris.
- `Flèche haut/bas/gauche/droite` et `Cliquer déposer` : déplacement sur la grille.
- `Molette` : gestion du zoom.
- `D` et `Espace` : affichage des informations de débogage.
- `Ctrl + =` : accélération de la vitesse de la simulation
- `Ctrl + -` : diminution de la vitesse de la simulation

## Organisation du code

```diagramme ASCII
cell/
├─ sprites/ Sprites utilisés par l'interface graphique de Cell
│
├─ src/
│  ├─ args.py
│  │  Gestion de l'interface en ligne de commande.
│  │
│  ├─ cell.py
│  │  Encapsulation d'une cellule.
│  │
│  ├─ dash.py
│  │  Gestion du serveur Dash.
│  │
│  ├─ cell.py
│  │  Énumération représentant les différentes directions.
│  │
│  ├─ game.py
│  │  Gestion de l'interface graphique.
│  │
│  ├─ grid.py
│  │  Gestion de la grille de cellules.
│  │
│  ├─ rules.py
│  │  Définition des règles utilisées par les automates cellulaires.
│  │
│  ├─ statistics.py
│  │  Calcul et export des statistiques sur la session en cours.
│  │
│  └─ veins.py
│     Implémentation de la génération procédurale des veines.
├─ main.py
└─ README.md
```

## Répartition du travail

### Avancement des tâches par semaine
8: semaine du 17 mars

| Tâche/Semaine                                            | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10| 11| 12| 13|
|----------------------------------------------------------|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gestion basique de la grille                             | X |   |   |   |   |   |   |   |   |   |   |   |   |
| Amélioration de l'interface graphique                    | X |   | X |   | X |   | X |   |   |   |   |   |   |
| Pouvoir utiliser la souris pour interagir avec la grille |   | X |   |   |   |   |   |   |   |   |   |   |   |
| Export CSV/JSON                                          |   | X | X |   |   |   |   |   |   |   |   |   |   |
| Ajout de boutons pour interagir (pause, aléatoire, etc)  |   | X | X |   |   |   |   |   |   |   |   |   |   |
| Correction de bugs                                       |   | X | X |   |   |   |   | X | X | X |   |   |   |
| Amélioration de la propreté du code                      |   | X | X |   |   |   | X |   |   |   |   |   |   |
| Support de règles arbitraires                            |   |   | X |   |   |   |   | X |   |   |   |   |   |
| Support environnement                                    |   |   | X | X |   |   |   |   |   |   |   |   |   |
| Multiprocessing du calcul des cellules                   |   |   | X |   | X |   | X |   |   | X |   |   |   |
| Interface en ligne de commande                           |   |   |   |   |   |   | X |   |   |   |   |   |   |

### Répartition des tâches

| Tâche/Membre du groupe                                   | Safwan | Adrien | Timéo |
|----------------------------------------------------------|--------|--------|-------|
| Gestion basique de la grille                             |   X    |   X    |   X   |
| Amélioration de l'interface graphique                    |   X    |   X    |   X   |
| Pouvoir utiliser la souris pour interagir avec la grille |   X    |   X    |       |
| Export CSV/JSON                                          |        |        |   X   |
| Ajout de boutons pour interagir (pause, aléatoire, etc)  |   X    |   X    |       |
| Correction de bugs                                       |   X    |   X    |   X   |
| Amélioration de la propreté du code                      |   X    |   X    |   X   |
| Support de règles arbitraires                            |   X    |        |   X   |
| Support environnement                                    |        |   X    |       |
| Multiprocessing du calcul des cellules                   |        |        |   X   |
| Interface en ligne de commande                           |        |        |   X   |

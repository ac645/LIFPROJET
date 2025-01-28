# Construction d’un automate cellulaire pour simuler les interactions entre cellules biologiques

Ce projet se concentre sur le développement d'un un simulateur basé sur un automate cellulaire ou un système multi-agents permettant de modéliser les interactions entre cellules biologiques (exemple : prolifération cellulaire, communication, et réponse aux signaux environnementaux). Ce projet peut être appliqué à des domaines tels que la biologie des tissus, la modélisation des tumeurs, ou la réponse immunitaire.

L’idée est de construire un environnement où les cellules sont représentées par des agents ou des cellules sur une grille. Chaque cellule suit un ensemble de règles ou de comportements pour évoluer en fonction de :
- Ses propres caractéristiques internes (état, énergie, type, etc.).
- Les interactions avec ses voisines.
- Les signaux ou stimuli provenant de l’environnement.

Par exemple :
- Une cellule saine peut se diviser si elle a suffisamment de ressources.
- Une cellule tumorale peut proliférer rapidement et émettre des signaux pour perturber l’environnement.
- Une cellule immunitaire peut détecter et attaquer des cellules anormales.

## Cahiers des charges

- Nouvelles règles
- Nouveaux boutons sur la droite (Avancer d'une étape, Choix des règles, Reset, Record, Random)
- Couleurs des cellules en fonction des règles
- Environnement
- Exporter image avec Dash
- Paramétrer la vitesse d'évolution de la grille

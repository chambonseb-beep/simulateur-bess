# Simulateur BESS

Page en ligne protégée par un code d'accès. Le simulateur est chiffré (AES-256-GCM, clé dérivée du code par PBKDF2-SHA256, 2 000 000 itérations) : ce dépôt ne contient aucune version en clair.

- Ouvrir la page, saisir le code. « Se souvenir sur cet appareil » garde la clé dans le navigateur.
- Pour oublier le code sur un appareil : ajouter `#oublier` à l'adresse.
- Après 3 codes incorrects, la page se bloque 30 minutes dans ce navigateur.

## Prix de capacité aFRR

`afrr.json` contient la moyenne des 12 derniers mois des produits journaliers aFRR de 4 h (Swissgrid, via Balancing Services) et le profil par heure. Une tâche planifiée le recalcule chaque semaine avec `tools/maj_afrr.js` ; la page le lit au démarrage (section « 5. Hypothèses aFRR »). Ces données sont publiques : elles ne révèlent rien du simulateur.

## Revenu de marché FCR

`fcr.json` contient le revenu de marché FCR d'1 MW offert 100 % du temps sur les 12 derniers mois complets, calculé comme le tableau de bord « FCR Suisse 1 MW » (somme des prix suisses de chaque bloc de 4 h × cours BCE du jour). Une tâche planifiée le recalcule au début de chaque mois avec `tools/maj_fcr.py` ; la page le lit au démarrage (champ « Revenu de marché FCR », section « 5. Hypothèses du BP – FCR et marché »). Une valeur saisie à la main est gardée.

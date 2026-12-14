# Simulateur BESS

Page en ligne protégée par un code d'accès. Le simulateur est chiffré (AES-256-GCM, clé dérivée du code par PBKDF2-SHA256, 2 000 000 itérations) : ce dépôt ne contient aucune version en clair.

- Ouvrir la page, saisir le code. « Se souvenir sur cet appareil » garde la clé dans le navigateur.
- Pour oublier le code sur un appareil : ajouter `#oublier` à l'adresse.
- Après 3 codes incorrects, la page se bloque 30 minutes dans ce navigateur.

## Prix de capacité aFRR

`afrr.json` contient la moyenne des 12 derniers mois des produits journaliers aFRR de 4 h (Swissgrid, via Balancing Services) et le profil par heure. Une tâche planifiée le recalcule chaque semaine avec `tools/maj_afrr.js` ; la page le lit au démarrage (section « 5. Hypothèses aFRR »). Ces données sont publiques : elles ne révèlent rien du simulateur.

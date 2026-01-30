Vérifications rapides pour la section "Mon Profil"

1) Tester le chargement et le layout
- Ouvrir http://localhost:8000/accounts/profile/ (ou http://192.168.0.105:8000/accounts/profile/)
- Sur un grand écran (>1400px) vous devez voir :
  - une colonne de gauche (avatar + actions)
  - à droite : la carte "Informations personnelles" en haut (sur toute la largeur), puis deux colonnes de cartes (Coordonnées / Contact d'urgence / Mes indicateurs / Activité récente)

2) Forcer le fuseau horaire du navigateur
- Dans la console JS du navigateur, exécuter :
  var tz = Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC';
  fetch('{% raw %}{% url "accounts:profile_set_timezone" %}{% endraw %}', { method: 'POST', headers: {'Content-Type':'application/json','X-CSRFToken': document.cookie.match('(^|;)\\s*' + 'csrftoken' + '\\s*=\\s*([^;]+)') ? document.cookie.match('(^|;)\\s*' + 'csrftoken' + '\\s*=\\s*([^;]+)')[2] : '' }, body: JSON.stringify({timezone: tz}) })
- Alternativement, la première visite du site déclenche automatiquement l'envoi du timezone du navigateur (voir `base.html`) et le cookie `django_timezone` est créé.

3) Vérifier que les dates affichées dans "Activité récente" correspondent au fuseau choisi
- Ouvrir la page et comparer les heures listées dans "Activité récente" avec l'heure locale du navigateur.
- Si le profil utilisateur définit un fuseau (dans l'interface), celui-ci prendra la priorité.

4) Si vous préférez que la conversion se fasse côté client
- Nous renvoyons actuellement des chaînes de date formatées depuis le serveur (ex: "2025-11-16 15:00").
- Option alternative : renvoyer ISO timestamps UTC et faire le toLocaleString() côté JS pour garantir l'heure du navigateur.

Notes techniques
- Middleware utilisé : `accounts.middleware.TimezoneMiddleware` (active le fuseau par requête en se basant sur `user.profile.timezone` ou cookie `django_timezone`).
- Endpoints utilisés : `articles:user_dashboard_data` pour récupérer KPI et activité récente.

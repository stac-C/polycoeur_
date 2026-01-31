# 🚀 GUIDE DE DÉPLOIEMENT - Dashboard Phase 2

## 📋 Pré-Déploiement Checklist

### Backend Vérifications
- [ ] API endpoint `/articles/user-dashboard-data/` fonctionne
- [ ] Retourne JSON valide avec tous les champs requis
- [ ] Response time < 500ms
- [ ] Supporte les paramètres `?days=7,30,90,180`

### Frontend Vérifications
- [ ] `templates/articles/user_dashboard.html` validé
- [ ] Chart.js CDN (3.9.1) accessible
- [ ] Aucune erreur console
- [ ] CSS complet sans conflits
- [ ] JavaScript sans erreurs de syntaxe

### Environnement Vérifications
- [ ] Django DEBUG=True en dev, False en prod
- [ ] ALLOWED_HOSTS configuré correctement
- [ ] STATIC_URL et STATIC_ROOT correctement définis
- [ ] Collectstatic exécuté en prod

---

## 🔧 Étapes d'Installation

### Étape 1: Télécharger le Fichier Modifié

```bash
# Fichier à modifier/copier:
templates/articles/user_dashboard.html
```

**Emplacement exact:**
```
polycoeur/
└── templates/
    └── articles/
        └── user_dashboard.html  ⭐ Ce fichier
```

### Étape 2: Vérifier la Syntaxe Django

```bash
cd polycoeur/
python manage.py check
```

Expected output:
```
System check identified no issues (0 silenced).
```

### Étape 3: Tester Localement

```bash
# Démarrer le serveur dev
python manage.py runserver

# Accéder à:
http://localhost:8000/dashboard/  # ou votre URL

# Vérifier:
# 1. Aucune erreur 500
# 2. Pas d'erreurs console (F12)
# 3. Graphiques visibles
# 4. Données s'affichent
```

### Étape 4: Valider en Production

```bash
# Collectez les fichiers statiques
python manage.py collectstatic --noinput

# Vérifiez les permissions
# Templates doivent être lisibles par le serveur web

# Redémarrez le serveur web (nginx/apache)
sudo systemctl restart nginx  # ou apache2
```

---

## 🧪 Tests Fonctionnels

### Test 1: Chargement Initial
```javascript
// F12 → Console
// Vérifier que fetch retourne 200
fetch('/articles/user-dashboard-data/?days=30')
  .then(r => {
    console.log('Status:', r.status);
    return r.json();
  })
  .then(data => console.log('Data:', data))
```

### Test 2: Graphique Jauge
```javascript
// Vérifier que le graphique existe
window.successRateGaugeChart  // Doit être une instance Chart.js
successRateGaugeChart.data.datasets[0].data  // [67, 33]
```

### Test 3: Changement de Période
```bash
1. Ouvrir Dashboard
2. Cliquer sur dropdown "7 jours"
3. Attendre que les graphiques se redessinent
4. Vérifier que:
   - Données changent
   - Pas d'erreurs console
   - Gaule se redessine
   - Line chart se redessine
```

### Test 4: Auto-refresh
```bash
1. Sélectionner "30 secondes" dans auto-refresh
2. Attendre 30 secondes
3. Vérifier que:
   - Données se mettent à jour
   - Heure de mise à jour change
   - Aucun flickering
```

---

## 📊 Monitoring Post-Déploiement

### Métriques à Suivre

1. **Performance**
   - Temps de chargement page
   - Temps de fetch API
   - Temps de rendu charts

2. **Erreurs**
   - Erreurs 500 Dashboard
   - Erreurs console JavaScript
   - Erreurs réseau (Network tab)

3. **Usage**
   - Nombre d'utilisateurs accédant au dashboard
   - Durée moyenne de session
   - Sections les plus visitées

### Commandes Monitoring

```bash
# Logs Django
tail -f /var/log/django/error.log

# Logs Nginx
tail -f /var/log/nginx/error.log

# Vérifier Chart.js CDN
curl -I https://cdn.jsdelivr.net/npm/chart.js@3.9.1/dist/chart.min.js
```

---

## 🔄 Rollback Plan

### Si Erreurs Détectées

1. **Erreur Immédiate (avant 5 minutes)**
   ```bash
   # Revert le fichier
   git checkout HEAD -- templates/articles/user_dashboard.html
   
   # Redémarrer serveur
   sudo systemctl restart nginx
   ```

2. **Erreur après 1h**
   ```bash
   # Vérifier les logs
   tail -100 /var/log/django/error.log
   
   # Revert si nécessaire
   git revert HEAD
   ```

3. **Erreur après 24h**
   ```bash
   # Créer un rapport d'incident
   # Analyser les logs en profondeur
   # Corriger et redéployer
   ```

### Checklist Rollback
- [ ] Backup du fichier créé avant déploiement
- [ ] Git repository up-to-date
- [ ] Procédure de redémarrage serveur documentée
- [ ] Personne contactable 24/7 en cas de problème

---

## 📦 Fichiers à Déployer

### Fichier Principal
```
templates/articles/user_dashboard.html (1156 lignes)
```

### Aucune Migration Django Nécessaire
- ✅ Pas de modèles modifiés
- ✅ Pas de nouvelles tables
- ✅ Pas de changements DB

### Dépendances Externes
- ✅ Chart.js 3.9.1 (déjà inclus via CDN)
- ✅ Django 3.0+ (déjà requis)
- ✅ Python 3.6+ (déjà requis)

---

## 🌍 Déploiement Multi-Environnement

### Développement
```bash
python manage.py runserver
# http://localhost:8000/dashboard/
```

### Staging
```bash
# Sur serveur staging
git pull origin develop
python manage.py collectstatic --noinput
sudo systemctl restart gunicorn
# https://staging.example.com/dashboard/
```

### Production
```bash
# Sur serveur production
git pull origin main
python manage.py collectstatic --noinput
sudo systemctl restart gunicorn
sudo systemctl restart nginx
# https://example.com/dashboard/
```

---

## 🔐 Considérations de Sécurité

### Headers de Sécurité
```python
# Django settings.py
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_SECURITY_POLICY = {
    'default-src': ("'self'", 'cdn.jsdelivr.net'),
    'script-src': ("'self'", 'cdn.jsdelivr.net'),
}
```

### Validation des Données
✅ Input validation: La requête `?days=` accepte seulement 7,30,90,180  
✅ Output encoding: Tous les strings en JSON encodés  
✅ CSRF: Django CSRF middleware actif  

### API Rate Limiting
```python
# Optionnel: ajouter throttling
from rest_framework.throttling import UserRateThrottle

class DashboardThrottle(UserRateThrottle):
    rate = '100/hour'  # 100 requests par heure
```

---

## 📝 Documentation pour les Users

### Email Announcement
```
Subject: 🎉 Améliorations Dashboard - Graphiques Visuels!

Bonjour,

Nous avons amélioré le Dashboard avec:
✨ Graphiques visuels pour vos statistiques
📊 Jauge de taux de succès
📈 Courbe de soumissions
⚡ Chargement 2x plus rapide
📱 Design responsive mobile

Accédez à: https://example.com/dashboard/
```

### Documentation Utilisateur
- Créer un guide FAQ
- Ajouter une video tour du nouveau dashboard
- Créer des screenshots annotées

---

## 🐛 Débogage Courants

### Problème: Jauge ne s'affiche pas
```javascript
// Console check:
document.getElementById('successRateGauge')  // Doit exister
window.Chart  // Doit être défini
window.successRateGaugeChart  // Doit être une instance après fetch
```

**Solution:**
1. Vérifier que Chart.js est chargé (Network tab)
2. Vérifier que Canvas ID est correct
3. Vérifier qu'aucune erreur JavaScript n'arrête l'exécution

### Problème: API retourne 404
```bash
# Vérifier que l'URL est correcte
curl http://localhost:8000/articles/user-dashboard-data/?days=30

# Vérifier les URL patterns
python manage.py show_urls | grep dashboard
```

**Solution:**
1. Vérifier que l'endpoint existe dans `articles/urls.py`
2. Vérifier que la vue existe et retourne JSON
3. Vérifier l'authentification (utilisateur loggé?)

### Problème: Données ne se mettent pas à jour
```javascript
// Vérifier que fetchAndRender est appelé
// Ajouter un console.log
function fetchAndRender(days) {
    console.log('Fetching with days:', days);
    // ...
}

// Vérifier le listener
document.getElementById('userRange').addEventListener('change', (e) => {
    console.log('Changed to:', e.target.value);
    fetchAndRender(e.target.value);
});
```

**Solution:**
1. Vérifier que l'event listener est attaché
2. Vérifier que l'ID du dropdown est correct
3. Vérifier que fetchAndRender ne lance pas d'erreur

---

## 📈 KPIs Post-Déploiement

Mesurer après 1 semaine:

| KPI | Cible | Réel |
|-----|-------|------|
| Erreurs 500 | 0 | ? |
| Erreurs JS Console | 0 | ? |
| Chargement page | < 2s | ? |
| Fetch API | < 500ms | ? |
| Utilisateurs satisfaits | > 95% | ? |

---

## 🎯 Checklist Finale

### Avant Déploiement
- [ ] Code reviewed par un pair
- [ ] Tests unitaires passent
- [ ] Tests d'intégration passent
- [ ] Documentation complète
- [ ] Backup de l'ancienne version
- [ ] Rollback plan documenté

### Pendant Déploiement
- [ ] Déploiement en off-peak (faible traffic)
- [ ] Monitoring des logs en temps réel
- [ ] Personne disponible pour rollback immédiat
- [ ] Communication avec l'équipe support

### Après Déploiement
- [ ] Vérifier qu'aucune erreur n'apparaît
- [ ] Tester sur au moins 3 navigateurs
- [ ] Tester sur mobile
- [ ] Attendre 24h sans problème avant validation
- [ ] Documenter les apprentissages

---

## 📞 Support & Escalation

### Si Problème Critique
1. **Slack/Email:** Notifier l'équipe dev
2. **Rollback:** Revert immédiatement si > 1% d'erreurs
3. **Post-mortem:** Analyser la cause après 24h

### Si Problème Mineur
1. **Log:** Documenter dans GitHub Issues
2. **Fix:** Corriger et redéployer en off-peak
3. **Monitor:** Vérifier la correction

### Contacts
- **Dev Lead:** [Nom] - [Email]
- **DevOps:** [Nom] - [Email]
- **Support:** [Email Support]

---

## ✅ Déploiement Valide

Critères de succès:
- ✅ Pas d'erreur 500 après 1h
- ✅ Pas d'erreur JavaScript console
- ✅ Tous les graphiques visibles
- ✅ Données correctes
- ✅ Performance améliorée
- ✅ Responsive mobile OK

---

**Date Recommandée de Déploiement:** Mardi-Jeudi 10h-14h (off-peak)  
**Durée Estimée:** 15 minutes  
**Risque:** Très Faible (template change only)  
**Rollback Time:** < 2 minutes  

🚀 **PRÊT POUR DÉPLOIEMENT!**


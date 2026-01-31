# ✅ TESTING GUIDE - Admin Dashboard Phase 3

## 📊 Sections à Tester

### 1. 👥 Utilisateurs Actifs
**Où:** 2e ligne de cartes de métriques

**Éléments à vérifier:**
- [ ] Nombre d'utilisateurs affiché en gros
- [ ] Emoji tendance visible (📈/📉/➡️)
- [ ] Couleur tendance appliquée (vert/rouge/gris)
- [ ] Nombre correspond aux données réelles

**Noms d'éléments:**
- `#adminActiveUsersCount` - Nombre utilisateurs
- `#adminUsersTrend` - Emoji tendance

---

### 2. 📈 Moyenne/Jour
**Où:** 2e ligne de cartes, colonne 2

**Éléments à vérifier:**
- [ ] Nombre moyen affiché (2-3 chiffres)
- [ ] Emoji tendance visible
- [ ] Couleur verte (#28a745)
- [ ] Valeur correspond à moyenne soumissions

**Noms d'éléments:**
- `#adminAvgSubmissionsCount` - Nombre moyen
- `#adminAvgTrend` - Emoji tendance

---

### 3. 📊 Soumissions par Jour
**Où:** Sous le titre "Soumissions par jour"

**Éléments à vérifier:**
- [ ] Bar Chart visible en grand (fullwidth)
- [ ] Axes X et Y avec labels
- [ ] Barres bleues (#007bff)
- [ ] Légende affichée "Soumissions"
- [ ] Responsive: sur mobile, graphique prend 100% width

**Canvas:**
- `#adminChart` - Graphique principal

---

### 4. ⏱️ Temps Moyen d'Approbation
**Où:** Bas de la section, colonne 2

**Éléments à vérifier:**
- [ ] Nombre de jours affiché en gros (couleur rouge)
- [ ] Avec décimales (ex: 2.5)
- [ ] Canvas pour line chart présent
- [ ] Graphique affiche la courbe d'approbation

**Noms d'éléments:**
- `#adminApprovalTimeDays` - Nombre jours
- `#adminApprovalTimeChart` - Canvas pour graphique

---

## 🔄 Test des Fonctionnalités

### Test 1: Changement de Période
```
1. Sélectionner "7 jours" dans le dropdown
2. Vérifier que:
   - [ ] Nombre utilisateurs change
   - [ ] Moyenne/jour change
   - [ ] Bar chart se redessine
   - [ ] Temps approbation se met à jour
   - [ ] Aucune erreur console

3. Répéter avec 30, 90, 180 jours
```

### Test 2: Auto-refresh
```
1. Sélectionner "30 secondes" dans auto-refresh
2. Attendre 30 secondes
3. Vérifier que:
   - [ ] Les 4 cartes se mettent à jour
   - [ ] Graphiques se redessinent
   - [ ] Aucun flickering
   - [ ] Aucune erreur
```

### Test 3: Mode Sombre
```
1. Cliquer sur toggle "🌙 / ☀️"
2. Vérifier que:
   - [ ] Cartes deviennent sombres
   - [ ] Texte reste lisible
   - [ ] Graphiques s'adaptent
   - [ ] Emojis tendance visibles
```

### Test 4: Responsive Mobile
```
1. Redimensionner à 480px
2. Vérifier que:
   - [ ] Cartes KPI empilées
   - [ ] Graphiques prennent 100% width
   - [ ] Bar chart lisible
   - [ ] Pas de scrolling horizontal
```

---

## 🐛 Débogage Console (F12)

```javascript
// Test 1: Vérifier les éléments
document.getElementById('adminActiveUsersCount')  // Doit retourner <div>
document.getElementById('adminApprovalTimeDays').textContent  // Doit retourner un nombre

// Test 2: Vérifier les graphiques
window.mainChart  // Bar chart
window.statusChart  // Pie chart
window.topCategoriesChart  // Bar chart
window.approvalTimeChart  // Line chart

// Test 3: Tester le fetch
fetch('/articles/admin-dashboard/data/?days=30')
  .then(r => r.json())
  .then(payload => console.log('Payload:', payload))
```

---

## 📋 Points de Vérification Critiques

| Point | Vérifier | Résultat |
|-------|----------|----------|
| **Utilisateurs** | Nombre affiché | ✅/❌ |
| **Tendance emoji** | 📈/📉/➡️ visible | ✅/❌ |
| **Couleur tendance** | Vert/Rouge/Gris | ✅/❌ |
| **Moyenne/jour** | Nombre + tendance | ✅/❌ |
| **Bar chart** | Fullwidth, barres visibles | ✅/❌ |
| **Axes** | X et Y avec labels | ✅/❌ |
| **Temps approbation** | Nombre + graphique | ✅/❌ |
| **Auto-refresh** | Mise à jour toutes les 30s | ✅/❌ |
| **Période change** | Tous les graphiques se redessinent | ✅/❌ |
| **Responsive** | Mobile sans cassure | ✅/❌ |

---

## 🚀 Commandes de Test Rapide

### Python Shell
```python
from django.contrib.auth import get_user_model
from articles.models import Submission
from articles.views_dashboard_clean import admin_dashboard_data
from django.test import RequestFactory

# Créer une requête test
factory = RequestFactory()
request = factory.get('/admin-dashboard/data/?days=30')
request.user = User.objects.filter(is_staff=True).first()

# Obtenir les données
response = admin_dashboard_data(request)
print(response.json())
```

---

## ✨ Points Positifs de cette Implémentation

✅ **Pas de duplication** - Même fetch, même données  
✅ **Responsive** - Fonctionne mobile/tablet/desktop  
✅ **Métriques visuelles** - Nombres en gros + emojis  
✅ **Tendance dynamique** - Couleurs adaptées  
✅ **Performance** - Charts détruits/recréés = pas de memory leak  
✅ **Accessibilité** - Emojis + labels clairs  
✅ **Auto-refresh** - Mise à jour automatique  

---

## 📞 En cas de Problème

### Nombre d'utilisateurs ne s'affiche pas
- Vérifier que `#adminActiveUsersCount` existe
- Vérifier que `payload.active_users` existe
- Console check: `document.getElementById('adminActiveUsersCount').textContent`

### Emoji tendance ne change pas
- Vérifier que `getTrendColor()` et `getTrendArrow()` fonctionnent
- Vérifier que `payload.trend` est 'up', 'down', ou 'stable'
- Console: `getTrendArrow('up')` doit retourner "📈 Hausse"

### Bar chart ne se redessine pas
- Vérifier que `mainChart.destroy()` fonctionne
- Vérifier que `mainChart = null` après destroy
- Vérifier les données `payload.dates` et `payload.counts`

### Graphique approval time vide
- Vérifier que `payload.approval_times.values` n'est pas vide
- Vérifier qu'il y a des approuvés dans la période
- Console: `document.getElementById('adminApprovalTimeDays').textContent`

---

## 🎯 Résumé Quick Check

### 30 Secondes
```
☐ Ouvrir /admin/dashboard/
☐ Voir les 4 cartes: Utilisateurs, Moyenne, Soumissions, Approbation
☐ F12 Console → pas d'erreurs
☐ Changer période → graphiques se redessinent
```

### 5 Minutes
```
☐ Tester 7, 30, 90, 180 jours
☐ Vérifier responsive (F12, resize)
☐ Mode sombre (toggle)
☐ Attendreune actualisation auto
```

### 15 Minutes (Full)
```
☐ Tous les tests au-dessus
☐ Testsur iPhone/Android (si possible)
☐ Vérifier les données (Python shell)
☐ Consulter logs pour erreurs
☐ Valider avec stakeholders
```

---

**Date de test recommandée:** Immédiatement après déploiement  
**Durée estimée:** 15-30 minutes  
**Personne responsable:** QA / Développeur principal

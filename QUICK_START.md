# 🚀 QUICK START - Test des Graphiques

## 1️⃣ Installation & Démarrage

```bash
# Activez votre virtualenv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# Installez les dépendances
pip install -r requirements.txt

# Effectuez les migrations
python manage.py migrate

# Créez un superuser (optionnel pour test)
python manage.py createsuperuser

# Démarrez le serveur
python manage.py runserver
```

---

## 2️⃣ Accéder au Dashboard

**URL**: `http://127.0.0.1:8000/articles/user-dashboard/`

Vous devez être connecté (utilisateur avec des soumissions)

---

## 3️⃣ Tester chaque Section

### ✅ Test 1: Répartition par Statut (🎯)
1. Allez sur le dashboard
2. **Attendez le chargement** (~1-2s)
3. Cherchez la section: **"🎯 Répartition par statut"**
4. **Vérifiez**:
   - ✓ Graphique Doughnut s'affiche
   - ✓ 3 couleurs visibles (jaune, vert, rouge)
   - ✓ Chiffres affichés à côté de chaque segment
   - ✓ Pas de message "Chargement..."

**Données attendues** (exemple):
```
○ En attente: 5
○ Approuvés: 35
○ Rejetés: 10
[Pie Chart] 
```

---

### ✅ Test 2: Top Catégories (🏷️)
1. Sur le même dashboard, cherchez: **"🏷️ Mes top catégories"**
2. **Vérifiez**:
   - ✓ Barres horizontales visibles
   - ✓ Catégories nommées (Tech, Art, etc.)
   - ✓ Barres avec dégradé bleu
   - ✓ Chiffres affichés
   - ✓ Maximum 5 catégories

**Données attendues** (exemple):
```
Tech    ▓▓▓▓▓▓▓▓▓▓ 15
Art     ▓▓▓▓▓▓     10
Science ▓▓▓▓       6
```

---

### ✅ Test 3: Temps Moyen d'Attente (⏱️)
1. Cherchez: **"⏱️ Temps moyen d'attente"**
2. **Vérifiez**:
   - ✓ Grand nombre affiche (ex: 3.5, 5.2, etc.)
   - ✓ Unité "jours" affichée
   - ✓ Fond jaune #fff3cd
   - ✓ Texte: "À partir de vos articles approuvés"
   - ✗ NE DOIT PAS être "-" si vous avez des articles approuvés

**Données attendues**:
```
⏱️ Temps moyen d'attente
    3.5
   jours
À partir de vos articles approuvés
```

**Troubleshoot**: 
- Si affiche "-", créez des articles et approuvez-les
- Vérifiez que `reviewed_at` est rempli dans la BD

---

### ✅ Test 4: Activité Récente (🔔)
1. Cherchez: **"🔔 Activité récente"**
2. **Vérifiez**:
   - ✓ Liste d'articles affichée
   - ✓ Titre en bleu (#0066CC)
   - ✓ Action: "a soumis", "a été approuvé", "a été rejeté"
   - ✓ Date formatée (ex: 30 jan 2026)
   - ✓ Icône horloge 🕐 avant la date
   - ✓ Scroll si plus de 20 items

**Données attendues** (exemple):
```
🔔 Activité récente

  Mon Article Important
  a été approuvé
  🕐 30 jan 2026

  Deuxième Article
  a été soumis
  🕐 28 jan 2026
```

---

### ✅ Test 5: Articles Approuvés (📚)
1. Cherchez: **"📚 Mes articles approuvés"**
2. **Vérifiez**:
   - ✓ Cartes vertes affichées
   - ✓ Titre avec ✅
   - ✓ Catégorie affichée (📁)
   - ✓ Date d'approbation affichée (📅)
   - ✓ Maximum 10 articles
   - ✓ Animation hover (ombre + léger décalage)

**Données attendues** (exemple):
```
📚 Mes articles approuvés

✅ Titre de mon article
   📁 Catégorie: Tech
   📅 Date: 30 jan 2026

✅ Deuxième article  
   📁 Catégorie: Art
   📅 Date: 28 jan 2026
```

---

## 4️⃣ Test des Contrôles

### Test Période

1. En haut à gauche, trouvez: **Période: [30 jours ▼]**
2. Cliquez et changez pour **90 jours**
3. **Vérifiez**:
   - ✓ Tous les graphiques se **mettent à jour**
   - ✓ Les chiffres changent
   - ✓ La date de la période affiche "90 jours" en bas
   - ✓ Les 5 sections affichent les **bonnes données**

**Avant**: Affichage pour 30 jours
**Après**: Affichage pour 90 jours ← **Doit changer**

---

### Test Auto-actualisation

1. En haut à droite, trouvez: **Auto-actualiser: [Désactivé ▼]**
2. Changez pour **30s** (30 secondes)
3. **Vérifiez**:
   - ✓ "Auto-actualisation: Toutes les 30s" en bas
   - ✓ Graphiques se **mettent à jour automatiquement** chaque 30s
   - ✓ Horloge "Dernière mise à jour" change chaque 30s
4. Changez pour **Désactivé** pour arrêter

---

### Test Mode Sombre

1. En haut à droite, cliquez sur **🌙** (bouton lune)
2. **Vérifiez**:
   - ✓ Background s'assombrit
   - ✓ Texte devient plus clair
   - ✓ Tous les graphiques s'**ajustent au thème**
   - ✓ Bouton change en **☀️** (soleil)
3. Cliquez sur **☀️** pour revenir au thème clair

---

## 5️⃣ Tests Avancés

### Test Performance

1. Ouvrez DevTools (F12)
2. Onglet **Network** 
3. Actualisez la page
4. **Vérifiez**:
   - ✓ **Une seule requête** `user-dashboard-data/`
   - ✓ Réponse < 200ms (sinon optimiser)
   - ✓ JSON contient toutes les sections

```json
{
  "dates": [...],
  "counts": [...],
  "total": 50,
  "status": {"En attente": 5, ...},
  "top_categories": [...],
  "approval_times": {"daily_average": 3.5},
  "recent_activities": [...],
  "approved_articles": [...]
}
```

---

### Test Pas de Doublons

1. DevTools → Onglet **Console**
2. Cherchez les erreurs JavaScript
3. **Vérifiez**:
   - ✓ **0 erreurs** relatives aux canvas
   - ✓ Pas de message "Cannot read property 'getContext' of null"
   - ✓ Pas de duplication de graphiques

**Erreur à éviter**:
```javascript
❌ Chart with ID "userStatusChart" already exists
❌ Cannot find element with id "userStatusChart"
```

**Normal** ✅:
```javascript
✓ No errors in console
✓ Chart.js loaded successfully
```

---

### Test Dates Formatées

1. Regardez les dates affichées (section Activité Récente)
2. **Vérifiez** le format français:
   - ✓ "30 jan 2026" (pas "Jan 30, 2026")
   - ✓ "1er fév 2026" (avec accent)
   - ✓ Dates lisibles

---

## 6️⃣ Checklist Complète

```
🎯 RÉPARTITION PAR STATUT
  ☐ Graphique doughnut s'affiche
  ☐ 3 couleurs visibles (jaune, vert, rouge)
  ☐ Chiffres à côté de chaque segment
  ☐ Pas de "Chargement..."

🏷️ TOP CATÉGORIES
  ☐ Barres horizontales affichées
  ☐ Noms des catégories visibles
  ☐ Chiffres à droite
  ☐ Maximum 5 catégories
  ☐ Dégradé bleu dans les barres

⏱️ TEMPS MOYEN
  ☐ Grand nombre affiché (pas "-")
  ☐ Unité "jours" visible
  ☐ Fond jaune
  ☐ Texte explicatif visible

🔔 ACTIVITÉ RÉCENTE
  ☐ Liste d'articles affichée
  ☐ Titre en bleu (#0066CC)
  ☐ Action descriptive
  ☐ Date formatée (format français)
  ☐ Icône 🕐 avant la date
  ☐ Maximum 20 items

📚 ARTICLES APPROUVÉS
  ☐ Cartes vertes affichées
  ☐ Titre avec ✅
  ☐ Catégorie (#📁)
  ☐ Date (#📅)
  ☐ Maximum 10 articles
  ☐ Animation hover OK

CONTRÔLES
  ☐ Changement période → Graphiques se mettent à jour
  ☐ Auto-actualisation fonctionne
  ☐ Mode sombre/clair change les thèmes
  ☐ Horloge se met à jour

PERFORMANCE
  ☐ 1 seule requête API
  ☐ Temps de chargement < 1s
  ☐ 0 erreurs JavaScript
  ☐ 0 doublons de graphiques
```

---

## 7️⃣ Données de Test

Si vous voulez tester sans données réelles, créez des fixtures:

```python
# management/commands/seed_dashboard_data.py

from django.core.management.base import BaseCommand
from articles.models import Submission
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

class Command(BaseCommand):
    def handle(self, *args, **options):
        user = User.objects.first()  # Utilisateur existant
        
        # Créer des soumissions de test
        for i in range(20):
            Submission.objects.create(
                user=user,
                title=f"Article Test {i}",
                status='approved' if i % 2 else 'pending',
                created_at=timezone.now() - timedelta(days=i),
                reviewed_at=timezone.now() - timedelta(days=i-1) if i % 2 else None
            )
        
        self.stdout.write("✓ Données de test créées")
```

Puis exécuter:
```bash
python manage.py seed_dashboard_data
```

---

## 8️⃣ FAQ

**Q: Les graphiques n'affichent rien?**
A: Vérifiez que `Chart.js` est chargé (CDN). Regardez DevTools → Network.

**Q: Le chiffre "Temps moyen" affiche "-"?**
A: Créez des articles approuvés. Vérifiez que `reviewed_at` est rempli en BD.

**Q: Les catégories ne s'affichent pas?**
A: Les soumissions doivent avoir une `category`. Vérifiez que `category__name` existe.

**Q: L'auto-actualisation ne fonctionne pas?**
A: Vérifiez que le serveur répond à `/articles/user-dashboard-data/`. Regardez DevTools.

**Q: Dates en anglais au lieu de français?**
A: Vérifiez que `LANGUAGE_CODE = 'fr-FR'` dans settings.py.

---

## ✅ Validation Finale

Tous les ✅ sont cochés? 

**Bravo! 🎉 Le dashboard est correctement configuré!**

---

**Contacts & Support**:
- Voir `DASHBOARD_CONFIG.md` pour documentation complète
- Voir `DASHBOARD_VISUAL_GUIDE.md` pour guide visuel
- Voir `CHANGELOG.md` pour liste des changements

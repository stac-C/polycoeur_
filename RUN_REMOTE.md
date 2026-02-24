# Configuration pour Accès à Distance

## 🌐 Lancer l'Application en Accès à Distance

Pour permettre à d'autres machines du réseau d'accéder à l'application, utilisez la commande suivante:

### **Option 1: Avec le port par défaut (8000)**

```bash
python manage.py runserver 0.0.0.0:8000
```

### **Option 2: Avec un port personnalisé (exemple 8080)**

```bash
python manage.py runserver 0.0.0.0:8080
```

### **Option 3: Avec Daphne (pour WebSockets)**

```bash
daphne -b 0.0.0.0 -p 8000 polycoeur.asgi:application
```

---

## 📍 Accès à Distance

Une fois le serveur lancé avec `0.0.0.0`, vous pouvez accéder à l'application depuis:

- **Sur la même machine**: http://localhost:8000 ou http://127.0.0.1:8000
- **Depuis une autre machine du réseau**: http://<IP_DE_VOTRE_MACHINE>:8000

### Trouver l'adresse IP de votre machine

**Windows**:
```powershell
ipconfig
```
Cherchez "Adresse IPv4" sous votre adaptateur réseau.

**Linux/Mac**:
```bash
ifconfig
```

### Exemple
Si votre adresse IP est `192.168.1.100`, accédez à:
```
http://192.168.1.100:8000
```

---

## ⚙️ Configuration Django (settings.py)

L'application Django est déjà configurée pour accepter les connexions distantes.

**ALLOWED_HOSTS** dans `polycoeur/settings.py` inclut:
- `localhost` et `127.0.0.1` (accès local)
- Plusieurs adresses IP internes (`192.168.x.x`)
- Le domaine `https://www.polycoeur.org`

Si vous devez ajouter une nouvelle adresse IP, modifiez la ligne:
```python
ALLOWED_HOSTS = ['localhost', '127.0.0.1', 'VOTRE_IP_ICI', ...]
```

---

## 🔒 Sécurité

⚠️ **Important**: 
- L'accès à distance utilise `DEBUG = True` par défaut
- Pour la **production**, changez `DEBUG = False` dans `settings.py`
- Utilisez un pare-feu pour limiter l'accès au port
- Ne pas exposer l'application directement sur Internet sans HTTPS

---

## 📝 Raccourci (Batch Windows)

Créez un fichier `start_remote.bat` à la racine du projet:

```batch
@echo off
echo Demarrage de Polycoeur en acces a distance...
python manage.py runserver 0.0.0.0:8000
pause
```

Puis double-cliquez sur le fichier pour lancer.

---

## 🚀 Raccourci (Script PowerShell)

Créez un fichier `start_remote.ps1`:

```powershell
Write-Host "Demarrage de Polycoeur en acces a distance..."
python manage.py runserver 0.0.0.0:8000
```

Exécutez dans PowerShell:
```powershell
.\start_remote.ps1
```

---

## ✅ Vérification

Pour vérifier que le serveur écoute sur toutes les interfaces:
- Rendez-vous sur http://0.0.0.0:8000 ❌ (ne fonctionnera pas)
- Rendez-vous sur http://localhost:8000 ✅ (fonctionne)
- Rendez-vous sur http://<VOTRE_IP>:8000 ✅ (fonctionne depuis le réseau)

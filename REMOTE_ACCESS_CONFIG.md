# 🌐 Configuration Accès à Distance - Polycoeur

## ✅ Configuration Terminée

Votre application Django **Polycoeur** est maintenant configurée pour être accessible à distance sur le réseau local.

---

## 🚀 Démarrage Rapide

### **Méthode 1: Commande Simple (Windows)**

```bash
python manage.py runserver 0.0.0.0:8000
```

Ou utilisez le script fourni:
```bash
start_remote.bat
```

### **Méthode 2: Avec Support WebSockets (Daphne)**

```bash
daphne -b 0.0.0.0 -p 8000 polycoeur.asgi:application
```

Ou utilisez le script:
```bash
start_remote_asgi.bat
```

### **Méthode 3: Linux/Mac**

```bash
chmod +x start_remote.sh
./start_remote.sh
```

---

## 📍 Accès à l'Application

### Depuis la **Même Machine**
```
http://localhost:8000
http://127.0.0.1:8000
```

### Depuis une **Autre Machine du Réseau**
```
http://<IP_DE_VOTRE_MACHINE>:8000
```

#### Trouver l'IP de Votre Machine

**Windows - CMD:**
```cmd
ipconfig
```
Cherchez "Adresse IPv4" (exemple: `192.168.1.100`)

**Windows - PowerShell:**
```powershell
Get-NetIPAddress -AddressFamily IPv4
```

**Linux/Mac:**
```bash
ifconfig
```

### Exemple d'Accès
Si votre IP est `192.168.1.100`:
- Depuis votre machine: http://localhost:8000
- Depuis une autre machine: http://192.168.1.100:8000

---

## ⚙️ Détails Techniques

### Configuration Django

✅ **ALLOWED_HOSTS** est déjà configuré pour accepter:
- `localhost` et `127.0.0.1` (accès local)
- Plusieurs adresses IP du réseau interne
- `https://www.polycoeur.org` (domaine)

Fichier: `polycoeur/settings.py` (ligne 42)

### Ports Disponibles

| Port | Usage | Commande |
|------|-------|----------|
| **8000** | WSGI (Django par défaut) | `python manage.py runserver 0.0.0.0:8000` |
| **8001** | Alternative | `python manage.py runserver 0.0.0.0:8001` |
| **8000** | ASGI (WebSockets) | `daphne -b 0.0.0.0 -p 8000 polycoeur.asgi:application` |

### Architecture Django

```
polycoeur/
├── settings.py    ← Configuration (DEBUG, ALLOWED_HOSTS, etc.)
├── wsgi.py        ← Application WSGI
├── asgi.py        ← Application ASGI (WebSockets)
└── urls.py        ← Routes
```

---

## 🔒 Points de Sécurité

⚠️ **Pour le Développement**: Configuration actuelle est correcte
- `DEBUG = True` (exceptions détaillées)
- Port 8000 sur réseau local

⚠️ **Pour la Production**:
- Changez `DEBUG = False` dans `settings.py`
- Utilisez un reverse proxy (Nginx/Apache)
- Changez `SECRET_KEY`
- Utilisez HTTPS/SSL
- Limitez les IP dans `ALLOWED_HOSTS`

---

## 📋 Checklist de Configuration

- ✅ Django configuré pour `0.0.0.0` (toutes les interfaces)
- ✅ ALLOWED_HOSTS inclut les adresses locales
- ✅ Scripts de lancement créés
- ✅ Support WebSockets (Daphne) disponible
- ✅ Documentation complète fournie

---

## 🐛 Troubleshooting

### **Erreur: "Connection refused"**
- Vérifiez que le serveur est lancé
- Vérifiez que vous utilisez le bon port (8000 par défaut)
- Essayez `localhost:8000` d'abord

### **Erreur: "DisallowedHost"**
- L'adresse IP n'est pas dans `ALLOWED_HOSTS`
- Modifiez `polycoeur/settings.py` ligne 42
- Ajoutez votre IP: `ALLOWED_HOSTS = [..., '192.168.1.100']`
- Redémarrez le serveur

### **Erreur: "Address already in use"**
- Le port 8000 est déjà utilisé
- Utilisez un autre port: `python manage.py runserver 0.0.0.0:8001`
- Ou arrêtez l'autre processus

### **WebSockets ne fonctionnent pas**
- Daphne n'est pas installé: `pip install daphne`
- Utilisez `start_remote_asgi.bat` au lieu de `start_remote.bat`

---

## 📁 Fichiers Fournis

| Fichier | Description |
|---------|-------------|
| `start_remote.bat` | 🪟 Script Windows - WSGI |
| `start_remote_asgi.bat` | 🪟 Script Windows - ASGI |
| `start_remote.sh` | 🐧 Script Linux/Mac |
| `RUN_REMOTE.md` | 📖 Guide détaillé |
| `REMOTE_ACCESS_CONFIG.md` | 📖 Cette documentation |

---

## 🎯 Prochaines Étapes

1. **Lancez le serveur**:
   ```bash
   python manage.py runserver 0.0.0.0:8000
   ```

2. **Trouvez votre IP**:
   ```bash
   ipconfig  # Windows
   ifconfig  # Linux/Mac
   ```

3. **Accédez à l'app**:
   ```
   http://localhost:8000
   http://<VOTRE_IP>:8000
   ```

4. **Testez les fonctionnalités**:
   - Créez un compte
   - Soumettez un article
   - Consultez le dashboard

---

## 📞 Support

Pour plus d'informations:
- Django docs: https://docs.djangoproject.com/en/5.2/
- Channels docs: https://channels.readthedocs.io/
- Daphne docs: https://github.com/django/daphne

---

**✅ Votre application est prête pour l'accès à distance !**

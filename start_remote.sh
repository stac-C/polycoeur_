#!/bin/bash

# Script pour lancer Polycoeur en acces a distance (Linux/Mac)
# Permet l'acces depuis d'autres machines du reseau

echo ""
echo "===================================="
echo "  Polycoeur - Acces a Distance"
echo "===================================="
echo ""
echo "Le serveur va ecouter sur 0.0.0.0:8000"
echo "Vous pouvez y acceder depuis:"
echo "  - Cette machine: http://localhost:8000"
echo "  - Reseau local: http://<VOTRE_IP>:8000"
echo ""
echo "Pour connaitre votre IP:"
echo "  - Linux: ifconfig"
echo "  - Mac: ifconfig ou networksetup -getinfo AirPort"
echo ""

python manage.py runserver 0.0.0.0:8000

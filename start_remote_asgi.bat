@echo off
REM Script pour lancer Polycoeur avec WebSockets en acces a distance
REM Utilise Daphne (ASGI) pour supporter les WebSockets
REM Necessite: pip install daphne

echo.
echo ====================================
echo   Polycoeur - WebSockets (Daphne)
echo ====================================
echo.
echo Le serveur ASGI va ecouter sur 0.0.0.0:8000
echo avec support des WebSockets
echo.
echo Vous pouvez y acceder depuis:
echo   - Cette machine: http://localhost:8000
echo   - Reseau local: http://^<VOTRE_IP^>:8000
echo.

daphne -b 0.0.0.0 -p 8000 polycoeur.asgi:application

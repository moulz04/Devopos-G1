@echo off
ECHO Installation des dépendances pour WAMP...

:: Vérifier si curl est installé (nécessaire pour les téléchargements)
WHERE curl >nul 2>nul
IF %ERRORLEVEL% NEQ 0 (
    ECHO curl n'est pas installé. Veuillez installer curl pour continuer.
    pause
    exit /b
)

:: Définir le dossier de destination pour les dépendances
SET "DEST_DIR=C:\wamp64\bin\dependencies"
IF NOT EXIST "%DEST_DIR%" (
    MKDIR "%DEST_DIR%"
)

:: Téléchargement de Composer (gestionnaire de dépendances PHP)
ECHO Téléchargement de Composer...
curl -sS https://getcomposer.org/installer -o composer-setup.php
IF %ERRORLEVEL% NEQ 0 (
    ECHO Échec du téléchargement de Composer.
    pause
    exit /b
)

:: Installation de Composer
ECHO Installation de Composer...
php composer-setup.php --install-dir="%DEST_DIR%"
IF %ERRORLEVEL% NEQ 0 (
    ECHO Échec de l'installation de Composer.
    pause
    exit /b
)
DEL composer-setup.php

:: Téléchargement de bibliothèques PHP courantes (exemple : PHPUnit pour les tests)
ECHO Téléchargement de PHPUnit...
curl -L https://phar.phpunit.de/phpunit.phar -o "%DEST_DIR%\phpunit.phar"
IF %ERRORLEVEL% NEQ 0 (
    ECHO Échec du téléchargement de PHPUnit.
    pause
    exit /b
)

:: Ajout de Composer au PATH (optionnel)
ECHO Ajout de Composer au PATH...
SETX PATH "%PATH%;%DEST_DIR%"
IF %ERRORLEVEL% NEQ 0 (
    ECHO Échec de l'ajout de Composer au PATH.
    pause
    exit /b
)

ECHO Installation des dépendances terminée avec succès !
pause
# # -*- coding: utf-8 -*-
# """
# Created on Mon Dec 16 01:54:12 2024

# @author: dell


# from pytube import YouTube

# def telecharger_video(youtube_url):
#      try: 
#          # Créer un objet YouTube
#          yt = YouTube(youtube_url)
     
#          # Sélectionner la meilleure qualité de vidéo disponible
#          stream = yt.streams.get_highest_resolution()
         
#          # Télécharger la vidéo
#          stream.download()
         
#          print("Téléchargement terminé !") 
         
#      except Exception as e:
#          print(f"Erreur lors du téléchargement : {e}")

# # Exemple d'utilisation



import yt_dlp

lien = input("Collez le lien YouTube : ")

ydl_opts = {
    'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
    'outtmpl': '%(title)s.%(ext)s',
    'merge_output_format': 'mp4',
    # Désactiver le merge si ffmpeg n'est pas disponible
    'prefer_free_formats': True,
    'noplaylist': True,  # Pour éviter les playlists
}

try:
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([lien])
    print("Téléchargement terminé avec succès !")
except Exception as e:
    print(f"Erreur : {e}")






















# -- Création de la base de données
# CREATE DATABASE agence_voyage;

# -- Connexion à la base de données
# \c agence_voyage;

# -- Table clients
# CREATE TABLE clients (
#     id SERIAL PRIMARY KEY,
#     prenom VARCHAR(50) NOT NULL,
#     nom VARCHAR(50) NOT NULL,
#     email VARCHAR(100) UNIQUE NOT NULL,
#     telephone VARCHAR(20),
#     adresse TEXT,
#     date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
# );

# -- Table hotels
# CREATE TABLE hotels (
#     id SERIAL PRIMARY KEY,
#     nom VARCHAR(100) NOT NULL,
#     localisation VARCHAR(100),
#     etoiles INTEGER CHECK (etoiles >= 1 AND etoiles <= 5),
#     prix_par_nuit DECIMAL(10,2) NOT NULL,
#     date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
# );

# -- Table vols
# CREATE TABLE vols (
#     id SERIAL PRIMARY KEY,
#     numero_vol VARCHAR(20) NOT NULL,
#     ville_depart VARCHAR(100) NOT NULL,
#     ville_arrivee VARCHAR(100) NOT NULL,
#     heure_depart TIMESTAMP NOT NULL,
#     prix DECIMAL(10,2) NOT NULL,
#     date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
# );

# -- Table forfaits
# CREATE TABLE forfaits (
#     id SERIAL PRIMARY KEY,
#     nom VARCHAR(100) NOT NULL,
#     description TEXT,
#     destination VARCHAR(100) NOT NULL,
#     duree INTEGER NOT NULL,
#     prix DECIMAL(10,2) NOT NULL,
#     date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
# );

# -- Table reservations
# CREATE TABLE reservations (
#     id SERIAL PRIMARY KEY,
#     id_client INTEGER REFERENCES clients(id),
#     id_hotel INTEGER REFERENCES hotels(id),
#     id_vol INTEGER REFERENCES vols(id),
#     id_forfait INTEGER REFERENCES forfaits(id),
#     date_debut DATE NOT NULL,
#     date_fin DATE NOT NULL,
#     prix_total DECIMAL(10,2) NOT NULL,
#     statut VARCHAR(20) CHECK (statut IN ('en_attente', 'confirmee', 'annulee')),
#     date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
# );

# -- Table users
# CREATE TABLE users (
#     id SERIAL PRIMARY KEY,
#     email VARCHAR(100) UNIQUE NOT NULL,
#     password_hash VARCHAR(100) NOT NULL,
#     date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
# );

# -- Insérer un utilisateur de test (mot de passe : password123)
# INSERT INTO users (email, password_hash) VALUES (
#     'admin@example.com',
#     '$2b$12$2b6b8e5f7b9d2c6b8e5f7b9d2c6b8e5f7b9d2c6b8e5f7b9d2c6b8e5f7b9d' -- Hachage de "password123"
# );

# -- Données de test
# INSERT INTO clients (prenom, nom, email) VALUES ('Jean', 'Dupont', 'jean@example.com');
# INSERT INTO hotels (nom, localisation, etoiles, prix_par_nuit) VALUES ('Hôtel Paris', 'Paris', 4, 100.00);
# INSERT INTO vols (numero_vol, ville_depart, ville_arrivee, heure_depart, prix) VALUES ('AF123', 'Paris', 'New York', '2025-06-10 08:00:00', 500.00);
# INSERT INTO forfaits (nom, description, destination, duree, prix) VALUES ('Forfait Tropical', 'Séjour plage', 'Maldives', 7, 200.00);
# INSERT INTO reservations (id_client, id_hotel, id_vol, id_forfait, date_debut, date_fin, prix_total, statut) 
# VALUES (1, 1, 1, 1, '2025-06-10', '2025-06-15', 800.00, 'confirmee');
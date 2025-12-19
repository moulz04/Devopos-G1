# -*- coding: utf-8 -*-
"""
Created on Fri Oct 17 00:03:53 2025

@author: dell
"""

print("saisir les informations")


nom=input("saisir votre nom: ")
prenom=input("saisir votre prenom: ")
adresse =input("saisir votre adresse: ")

age=int(input("votre age est: "))
 

print("affichage des resultats")

print("votre nom est : ",nom);
print("votre prenom est : ",prenom);
print("votre adresse est : ",adresse);
print(f"votre age est : {age}ans");


if(age>18):
    print("cette personne est majeur");
else:
    print("cette persoone est mineur");


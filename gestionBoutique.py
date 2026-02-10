import mysql.connector
from datetime import datetime


# Établir une connexion
connexion = mysql.connector.connect(    
host="localhost",    
user="root", # nom d'utilisateur MySQL    
password="Root@1234", # mot de passe MySQL    
database="Boutique"
)
if connexion.is_connected():
    print("Connected to MySQL database")


def create_categories (nom_categorie):
    """la creation des catégories """
    cursor = connexion.cursor()
    query = """INSERT INTO categories (nom_categorie) VALUES (%s)"""
    cursor.execute(query, (nom_categorie,))
    connexion.commit()
    print(f"Vous avez ajouter la categorie {nom_categorie}")

def read_categories():
    """l'affichage de tous les categories"""
    cursor = connexion.cursor()
    query = "SELECT * FROM categories"
    cursor.execute(query)
    for row in cursor.fetchall():
        print(row)

def create_produit(designation, prix, id_categorie, stock, enrupture ):
    """la creation des produits"""
    cursor = connexion.cursor()
    query = """INSERT INTO produits(designation, prix, id_categorie, stock, enrupture) VALUES (%s, %s, %s, %s, %s)"""
    cursor.execute(query, (designation, float(prix), int(id_categorie), int(stock), bool(enrupture)))
    connexion.commit()
    print(f"Produit {designation} ajouté avec {stock} unités à {prix} FCFA")

    # Mouvement initial (entrée de stock) 
    #Qui s'execute directement lorsqu'il ya un nouveau entrée de produit
    create_mouvements(stock, datetime.now(), "ENTREE", cursor.lastrowid) 
    # cursor.lastrowid == permet de recupérer l'id du produit 
    #datetime.now() nous donne la date et l'heure 


def read_produit():
    """l'affichage de tous les produits"""
    cursor = connexion.cursor()
    query = "SELECT * FROM produits"
    cursor.execute(query)
    for row in cursor.fetchall():
        print(row)

def produit_categories():
    """listes des produit avec leurs cotegories"""
    cursor = connexion.cursor()
    query = """SELECT p.id, p.designation, p.prix, p.stock, c.nom_categorie
               FROM produits p
               JOIN categories c ON p.id_categorie = c.id"""
    cursor.execute(query)
    for row in cursor.fetchall():
        print(row)

def alert_stock():
    """Affiche les produits dont le stock est inférieur à 5"""
    cursor = connexion.cursor()
    query = """SELECT designation, stock 
               FROM produits 
               WHERE stock < 5"""
    cursor.execute(query)
    results = cursor.fetchall()
    if results:
        print(" Produits en alerte (stock < 5) :")
        for row in results:
            print(row)
    else:
        print("Tous les produits ont un stock suffisant.")


def create_mouvements(quantite, date_mouvement, type_mouvement, id_produit):
    cursor = connexion.cursor()
    query = """INSERT INTO mouvements(quantite, date_mouvement, type_mouvement, id_produit) VALUES (%s, %s, %s, %s)"""
    cursor.execute(query, (int(quantite), date_mouvement, type_mouvement, int(id_produit)))
    connexion.commit()
    print(f"Mouvement {type_mouvement} enregistré le {date_mouvement}, quantité {quantite}")


def read_mouvements():
    """l'affichage l'historique des mouvements"""
    cursor = connexion.cursor()
    query = "SELECT * FROM mouvements"
    cursor.execute(query)
    for row in cursor.fetchall():
        print(row)

def update_stock(id_produit, quantite, type_mouvement): 
    """Met à jour le stock et enregistre le mouvement""" 
    cursor = connexion.cursor() 

#.upper == permet de convertire les chaines de carractéres en majuscule
    if type_mouvement.upper() == "ENTREE": 
        query = "UPDATE produits SET stock = stock + %s WHERE id = %s" 
    elif type_mouvement.upper() == "SORTIE": 
        # Sécurité pour éviter stock négatif 
        cursor.execute("SELECT stock FROM produits WHERE id = %s", (id_produit,)) 
        current_stock = cursor.fetchone()[0] # on recupére la first valeur qui correspond à l'id du produit.
        
        if current_stock < int(quantite): 
            print("Erreur : Stock insuffisant pour effectuer la sortie.") 
            return 
        query = "UPDATE produits SET stock = stock - %s WHERE id = %s" 
    else: 
        print("Type de mouvement invalide (ENTREE ou SORTIE)") 
        return 
    cursor.execute(query, (int(quantite), int(id_produit))) 
    connexion.commit() 
    
    # Enregistrement du mouvement 
    create_mouvements(quantite, datetime.now(), type_mouvement.upper(), id_produit) 
    print(f"Stock du produit {id_produit} mis à jour ({type_mouvement} de {quantite})") 



def delete_categories(id):
    """la suppression d'un categorie"""
    cursor = connexion.cursor()
    query = "DELETE FROM categories WHERE id = %s"
    cursor.execute(query, (id,))
    connexion.commit()
    print(f"la categorie Avec ID {id} est Supprimer.")

def delete_produit(id):
    """la suppression d'un produit"""
    cursor = connexion.cursor()
    query = "DELETE FROM produits WHERE id = %s"
    cursor.execute(query, (id))
    connexion.commit()
    print(f"le produit  Avec ID {id} est Supprimer.")

def delete_mouvement(id):
    """la suppression d'un historique de mouvement"""
    cursor = connexion.cursor()
    query = "DELETE FROM mouvements WHERE id_mouvement = %s"
    cursor.execute(query, (id))
    connexion.commit()
    print(f"l'historique du mouvement Avec ID {id} est Supprimer.")

def suppression():
    """creation d'un menu inter-active qui regroupe la fonction DELETE des differentes tables """
    while True:
        print("1. Supprimer une categorie")
        print("2. Supprimer un produit")
        print("3. Supprimer un mouvement")
        print("0. Retour menu")

        choix = input("veuillez faire votre choix: ")

        if choix == "1":
            id_choix = input("Entrez l ID de la categorie à supprimer: ")
            delete_categories(id_choix)
        
        elif choix == "2":
            id_choix = input("Entrez l'ID du produit à supprimer: ")
            delete_produit(id_choix)

        elif choix == "3":
            id_choix = input("Entrez l'ID de l'historique du mouvement à supprimer: ")
            delete_mouvement(id_choix)

        elif choix =="0":
            print("bonne initiative, l'idéale est que vous le gérer directement avec la base de donnée")
            return
        else:
            print("Choix invalide, réessayez.")


def menu():
    """creation du menu principale qui regoupe toute les fonctions créer"""
    while True:
        print("\n==== Menu de suivi de la boutique =====")
        print("1. Ajouter une catégorie")
        print("2. Afficher les catégories")
        print("3. Afficher l'historique des mouvements")
        print("4. Ajouter un produit")
        print("5. Afficher les produits")
        print("6. Afficher les produits avec leur catégorie")
        print("7. Alerte stock (< 5)")
        print("8. Mettre à jour le stock (ENTREE/SORTIE)")
        print("9. Suppression")
        print("0. Quitter")

        choix = input("Veuillez choisir un numéro: ").strip()

        if choix == "1":
            nom_categorie = input("Nom de la catégorie: ").strip()
            create_categories(nom_categorie)

        elif choix == "2":
            read_categories()

        elif choix == "3":
            read_mouvements()

        elif choix == "4":
            designation = input("Entrez le nom du produit: ")
            prix = input("Entrez le prix : ")
            stock = input("Entrez la quantité stockée: ")
            enrupture = input("Produit en rupture ? (True/False): ").lower()
            id_categorie = input("Dans quelle catégorie est ce produit (id numérique): ")
            create_produit(designation, prix, id_categorie, stock, enrupture)

        elif choix == "5":
            read_produit()

        elif choix == "6":
            produit_categories()

        elif choix == "7":
            alert_stock()

        elif choix == "8": 
            id_produit = input("ID du produit: ") 
            quantite = input("Quantité: ") 
            type_mouvement = input("Type de mouvement (ENTREE/SORTIE): ") 
            update_stock(id_produit, quantite, type_mouvement)

        elif choix =="9":
            suppression()

        elif choix == "0":
            print("Au revoir !!!")
            break

        else:
            print("Choix invalide, réessayez.")


menu()



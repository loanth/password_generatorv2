from typing import Optional
from database import db

class GroupePassword:
    """
    Classe représentant la relation entre un groupe et un mot de passe.
    Cette table permet de partager des mots de passe entre les membres d'un groupe.
    """
    
    @staticmethod
    def add_password_to_group(groupe_id: str, password_id: str) -> bool:
        """
        Ajoute un mot de passe à un groupe.
        
        Args:
            groupe_id: L'identifiant du groupe
            password_id: L'identifiant du mot de passe à ajouter
            
        Returns:
            bool: True si l'ajout a réussi, False sinon (par exemple si la relation existe déjà)
        """
        try:
            db.query_insert(
                'INSERT INTO grp_pwd (groupe_id, password_id) VALUES (?, ?)',
                (groupe_id, password_id)
            )
            return True
        except Exception as e:
            print(f"Erreur lors de l'ajout du mot de passe au groupe: {e}")
            return False
    
    @staticmethod
    def remove_password_from_group(groupe_id: str, password_id: str) -> bool:
        """
        Supprime un mot de passe d'un groupe.
        
        Args:
            groupe_id: L'identifiant du groupe
            password_id: L'identifiant du mot de passe à supprimer
            
        Returns:
            bool: True si la suppression a réussi, False sinon
        """
        try:
            db.query_delete(
                'DELETE FROM grp_pwd WHERE groupe_id = ? AND password_id = ?',
                (groupe_id, password_id)
            )
            return True
        except Exception as e:
            print(f"Erreur lors de la suppression du mot de passe du groupe: {e}")
            return False
    
    @staticmethod
    def get_group_passwords(groupe_id: str) -> list:
        """
        Récupère tous les mots de passe d'un groupe.
        
        Args:
            groupe_id: L'identifiant du groupe
            
        Returns:
            list: Liste des identifiants des mots de passe du groupe
        """
        try:
            return db.query_many(
                'SELECT password_id FROM grp_pwd WHERE groupe_id = ?',
                (groupe_id,)
            )
        except Exception as e:
            print(f"Erreur lors de la récupération des mots de passe du groupe: {e}")
            return []
    
    @staticmethod
    def get_password_groups(password_id: str) -> list:
        """
        Récupère tous les groupes auxquels un mot de passe est associé.
        
        Args:
            password_id: L'identifiant du mot de passe
            
        Returns:
            list: Liste des identifiants des groupes associés au mot de passe
        """
        try:
            return db.query_many(
                'SELECT groupe_id FROM grp_pwd WHERE password_id = ?',
                (password_id,)
            )
        except Exception as e:
            print(f"Erreur lors de la récupération des groupes du mot de passe: {e}")
            return []

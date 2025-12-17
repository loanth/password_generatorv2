from typing import List, Optional
from database import db

class UserPassword:
    """
    Classe représentant la relation entre un utilisateur et un mot de passe.
    Cette table permet de stocker les mots de passe personnels d'un utilisateur.
    """
    
    @staticmethod
    def add_password_to_user(user_id: str, password_id: str) -> bool:
        """
        Ajoute un mot de passe à un utilisateur.
        
        Args:
            user_id: L'identifiant de l'utilisateur
            password_id: L'identifiant du mot de passe à ajouter
            
        Returns:
            bool: True si l'ajout a réussi, False sinon (par exemple si la relation existe déjà)
        """
        try:
            db.query_insert(
                'INSERT INTO user_pwd (user_id, password_id) VALUES (?, ?)',
                (user_id, password_id)
            )
            return True
        except Exception as e:
            print(f"Erreur lors de l'ajout du mot de passe à l'utilisateur: {e}")
            return False
    
    @staticmethod
    def remove_password_from_user(user_id: str, password_id: str) -> bool:
        """
        Supprime un mot de passe d'un utilisateur.
        
        Args:
            user_id: L'identifiant de l'utilisateur
            password_id: L'identifiant du mot de passe à supprimer
            
        Returns:
            bool: True si la suppression a réussi, False sinon
        """
        try:
            db.query_delete(
                'DELETE FROM user_pwd WHERE user_id = ? AND password_id = ?',
                (user_id, password_id)
            )
            return True
        except Exception as e:
            print(f"Erreur lors de la suppression du mot de passe de l'utilisateur: {e}")
            return False
    
    @staticmethod
    def get_user_passwords(user_id: str) -> List[str]:
        """
        Récupère tous les mots de passe d'un utilisateur.
        
        Args:
            user_id: L'identifiant de l'utilisateur
            
        Returns:
            List[str]: Liste des identifiants des mots de passe de l'utilisateur
        """
        try:
            results = db.query_many(
                'SELECT password_id FROM user_pwd WHERE user_id = ?',
                (user_id,)
            )
            return [row[0] for row in results] if results else []
        except Exception as e:
            print(f"Erreur lors de la récupération des mots de passe de l'utilisateur: {e}")
            return []
    
    @staticmethod
    def get_password_owner(password_id: str) -> Optional[str]:
        """
        Récupère le propriétaire d'un mot de passe personnel.
        
        Args:
            password_id: L'identifiant du mot de passe
            
        Returns:
            Optional[str]: L'identifiant de l'utilisateur propriétaire, ou None si non trouvé
        """
        try:
            result = db.query_one(
                'SELECT user_id FROM user_pwd WHERE password_id = ?',
                (password_id,)
            )
            return result[0] if result else None
        except Exception as e:
            print(f"Erreur lors de la récupération du propriétaire du mot de passe: {e}")
            return None

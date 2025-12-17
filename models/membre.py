from typing import List, Optional, Dict, Any
from database import db

class Membre:
    """
    Classe représentant l'appartenance d'un utilisateur à un groupe.
    Cette table permet de gérer les membres d'un groupe et leurs droits.
    """
    
    @staticmethod
    def add_member(groupe_id: str, user_id: str) -> bool:
        """
        Ajoute un utilisateur à un groupe.
        
        Args:
            groupe_id: L'identifiant du groupe
            user_id: L'identifiant de l'utilisateur à ajouter
            
        Returns:
            bool: True si l'ajout a réussi, False sinon (par exemple si l'utilisateur est déjà membre)
        """
        try:
            db.query_insert(
                'INSERT INTO membre (groupe_id, user_id) VALUES (?, ?)',
                (groupe_id, user_id)
            )
            return True
        except Exception as e:
            print(f"Erreur lors de l'ajout du membre au groupe: {e}")
            return False
    
    @staticmethod
    def remove_member(groupe_id: str, user_id: str) -> bool:
        """
        Supprime un utilisateur d'un groupe.
        
        Args:
            groupe_id: L'identifiant du groupe
            user_id: L'identifiant de l'utilisateur à supprimer
            
        Returns:
            bool: True si la suppression a réussi, False sinon
        """
        try:
            db.query_delete(
                'DELETE FROM membre WHERE groupe_id = ? AND user_id = ?',
                (groupe_id, user_id)
            )
            return True
        except Exception as e:
            print(f"Erreur lors de la suppression du membre du groupe: {e}")
            return False
    
    @staticmethod
    def get_group_members(groupe_id: str) -> List[Dict[str, Any]]:
        """
        Récupère tous les membres d'un groupe avec leurs informations.
        
        Args:
            groupe_id: L'identifiant du groupe
            
        Returns:
            List[Dict[str, Any]]: Liste des membres avec leurs informations
        """
        try:
            return db.query_many(
                '''
                SELECT u.id, u.nom, u.prenom, u.mail, 
                       (SELECT COUNT(*) FROM groupe WHERE admin_id = u.id AND id = ?) as is_admin
                FROM app_user u
                JOIN membre m ON u.id = m.user_id
                WHERE m.groupe_id = ?
                ''',
                (groupe_id, groupe_id)
            )
        except Exception as e:
            print(f"Erreur lors de la récupération des membres du groupe: {e}")
            return []
    
    @staticmethod
    def get_user_groups(user_id: str) -> List[Dict[str, Any]]:
        """
        Récupère tous les groupes d'un utilisateur avec des informations supplémentaires.
        
        Args:
            user_id: L'identifiant de l'utilisateur
            
        Returns:
            List[Dict[str, Any]]: Liste des groupes avec des informations supplémentaires
        """
        try:
            return db.query_many(
                '''
                SELECT g.id, g.nom, g.admin_id, 
                       (SELECT COUNT(*) FROM membre WHERE groupe_id = g.id) as member_count,
                       (g.admin_id = ?) as is_admin
                FROM groupe g
                JOIN membre m ON g.id = m.groupe_id
                WHERE m.user_id = ?
                ''',
                (user_id, user_id)
            )
        except Exception as e:
            print(f"Erreur lors de la récupération des groupes de l'utilisateur: {e}")
            return []
    
    @staticmethod
    def is_member(groupe_id: str, user_id: str) -> bool:
        """
        Vérifie si un utilisateur est membre d'un groupe.
        
        Args:
            groupe_id: L'identifiant du groupe
            user_id: L'identifiant de l'utilisateur
            
        Returns:
            bool: True si l'utilisateur est membre du groupe, False sinon
        """
        try:
            result = db.query_one(
                'SELECT 1 FROM membre WHERE groupe_id = ? AND user_id = ?',
                (groupe_id, user_id)
            )
            return result is not None
        except Exception as e:
            print(f"Erreur lors de la vérification de l'appartenance au groupe: {e}")
            return False
    
    @staticmethod
    def is_group_admin(groupe_id: str, user_id: str) -> bool:
        """
        Vérifie si un utilisateur est administrateur d'un groupe.
        
        Args:
            groupe_id: L'identifiant du groupe
            user_id: L'identifiant de l'utilisateur
            
        Returns:
            bool: True si l'utilisateur est administrateur du groupe, False sinon
        """
        try:
            result = db.query_one(
                'SELECT 1 FROM groupe WHERE id = ? AND admin_id = ?',
                (groupe_id, user_id)
            )
            return result is not None
        except Exception as e:
            print(f"Erreur lors de la vérification des droits d'administration: {e}")
            return False

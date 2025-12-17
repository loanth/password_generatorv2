import secrets
import string
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from database import Model, db
from .user_pwd import UserPassword
from .grp_pwd import GroupePassword

class Password(Model):
    def __init__(self, id: str, intitule: str, valeur_chiffree: str, created_by: str, created_at: str):
        super().__init__()
        self.id = id
        self.intitule = intitule
        self.valeur_chiffree = valeur_chiffree
        self.created_by = created_by
        self.created_at = created_at
    
    @staticmethod
    def generate(length: int = 16) -> str:
        """Génère un mot de passe aléatoire"""
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
        return ''.join(secrets.choice(alphabet) for _ in range(length))

    @classmethod
    def create(cls, intitule: str, valeur: str, created_by: str, groupe_id: str = None) -> 'Password':
        """
        Crée un nouveau mot de passe
        
        Args:
            intitule: L'intitulé du mot de passe
            valeur: La valeur du mot de passe (déjà chiffrée si nécessaire)
            created_by: L'ID de l'utilisateur qui crée le mot de passe
            groupe_id: (Optionnel) L'ID du groupe auquel associer le mot de passe
            
        Returns:
            Password: L'instance du mot de passe créé
        """
        password_id = str(uuid.uuid4())
        created_at = datetime.now().isoformat()

        # Création du mot de passe
        super().query_insert(
            'INSERT INTO password (id, intitule, valeur_chiffree, created_by, created_at) VALUES (?, ?, ?, ?, ?)',
            (password_id, intitule, valeur, created_by, created_at)
        )

        if groupe_id:
            # Ajout du mot de passe au groupe
            GroupePassword.add_password_to_group(groupe_id, password_id)
        else:
            # Ajout du mot de passe à l'utilisateur qui l'a créé
            UserPassword.add_password_to_user(created_by, password_id)

        return cls(password_id, intitule, valeur, created_by, created_at)

    def delete(self, deleted_by: str) -> bool:
        """
        Supprime le mot de passe
        
        Args:
            deleted_by: L'ID de l'utilisateur qui supprime le mot de passe
            
        Returns:
            bool: True si la suppression a réussi, False sinon
        """
        # Vérifier que la personne qui supprime est le créateur
        if self.created_by != deleted_by:
            return False

        # Supprimer les entrées de partage
        UserPassword.remove_password_from_user(self.created_by, self.id)
        
        # Supprimer les associations avec les groupes
        groups = GroupePassword.get_password_groups(self.id)
        for group in groups:
            GroupePassword.remove_password_from_group(group[0], self.id)

        # Supprimer le mot de passe
        super().query_delete('DELETE FROM password WHERE id = ?', (self.id,))
        return True

    def share_with_user(self, user_id: str, shared_by: str) -> bool:
        """
        Partage le mot de passe avec un autre utilisateur
        
        Args:
            user_id: L'ID de l'utilisateur avec qui partager le mot de passe
            shared_by: L'ID de l'utilisateur qui partage le mot de passe
            
        Returns:
            bool: True si le partage a réussi, False sinon
        """
        # Vérifier que la personne qui partage a accès au mot de passe
        has_access = UserPassword.get_password_owner(self.id) == shared_by or \
                    any(GroupePassword.get_password_groups(self.id))
        
        if not has_access:
            return False

        # Vérifier si l'utilisateur a déjà accès
        if user_id in [up[0] for up in UserPassword.get_password_owners(self.id)]:
            return True

        # Partager le mot de passe
        return UserPassword.add_password_to_user(user_id, self.id)

    @classmethod
    def get_by_id(cls, password_id: str) -> Optional['Password']:
        """Récupère un mot de passe par son ID"""
        row = super().query_one(
            'SELECT id, intitule, valeur_chiffree, created_by, created_at FROM password WHERE id = ?',
            (password_id,)
        )
        if row:
            return cls(*row)
        return None

    @classmethod
    def get_by_user(cls, user_id: str) -> List['Password']:
        """
        Récupère tous les mots de passe d'un utilisateur
        
        Args:
            user_id: L'ID de l'utilisateur
            
        Returns:
            List[Password]: Liste des mots de passe de l'utilisateur
        """
        # Récupérer les mots de passe personnels
        personal_passwords = [
            cls.get_by_id(pid) 
            for pid in UserPassword.get_user_passwords(user_id)
        ]
        
        # Récupérer les mots de passe des groupes
        from .membre import Membre
        from .groupe import Groupe
        
        group_passwords = []
        user_groups = Membre.get_user_groups(user_id)
        for group in user_groups:
            group_id = group[0]
            passwords = GroupePassword.get_group_passwords(group_id)
            for pid in [p[0] for p in passwords]:
                password = cls.get_by_id(pid)
                if password and password not in personal_passwords + group_passwords:
                    group_passwords.append(password)
        
        return personal_passwords + group_passwords

    def to_dict(self) -> Dict[str, Any]:
        """Convertit le mot de passe en dictionnaire"""
        return {
            'id': self.id,
            'intitule': self.intitule,
            'valeur': self.valeur_chiffree,
            'created_by': self.created_by,
            'created_at': self.created_at
        }

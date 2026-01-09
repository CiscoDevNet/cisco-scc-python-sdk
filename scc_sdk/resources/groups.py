"""
Groups resource handler
"""

from typing import List, Dict, Any, Optional
from .base import BaseResource


class GroupsResource(BaseResource):
    """
    Handler for group-related API endpoints.
    
    Example:
        >>> client = Client(access_token="token")
        >>> groups = client.groups.list(org_id="org-uuid")
        >>> group = client.groups.get(org_id="org-uuid", group_id="group-uuid")
        >>> new_group = client.groups.create(org_id="org-uuid", name="Team", description="Desc")
    """
    
    def list(self, org_id: str) -> Dict[str, Any]:
        """
        List all groups for an organization.
        
        Args:
            org_id: The organization UUID
        
        Returns:
            Dictionary containing list of groups
        """
        return self.client.get(f"organizations/{org_id}/groups")
    
    def get(self, org_id: str, group_id: str) -> Dict[str, Any]:
        """
        Get a specific group by ID.
        
        Args:
            org_id: The organization UUID
            group_id: The group UUID
        
        Returns:
            Group dictionary
        """
        return self.client.get(f"organizations/{org_id}/groups/{group_id}")
    
    def create(
        self,
        org_id: str,
        name: str,
        description: Optional[str] = None,
        applies_to: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a new group.
        
        Args:
            org_id: The organization UUID
            name: Group name
            description: Group description
            applies_to: Specifies to whom the group applies (ALL_MANAGED, SOME_MANAGED, NONE)
        
        Returns:
            Created group dictionary
        """
        data = {"name": name}
        
        if description:
            data["description"] = description
        if applies_to:
            data["appliesTo"] = applies_to
        
        return self.client.post(f"organizations/{org_id}/groups", json=data)
    
    def update(
        self,
        org_id: str,
        group_id: str,
        name: Optional[str] = None,
        description: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Update an existing group.
        
        Args:
            org_id: The organization UUID
            group_id: The group UUID
            name: New group name
            description: New group description
        
        Returns:
            Updated group dictionary
        """
        data = {}
        
        if name:
            data["name"] = name
        if description:
            data["description"] = description
        
        return self.client.put(f"organizations/{org_id}/groups/{group_id}", json=data)
    
    def delete(self, org_id: str, group_id: str) -> bool:
        """
        Delete a group.
        
        Args:
            org_id: The organization UUID
            group_id: The group UUID
        
        Returns:
            True if deletion was successful
        """
        self.client.delete(f"organizations/{org_id}/groups/{group_id}")
        return True
    
    def remove_shared_group(self, org_id: str, group_id: str) -> bool:
        """
        Remove a shared group from a managed organization.
        
        Args:
            org_id: The managed organization UUID
            group_id: The shared group UUID
        
        Returns:
            True if removal was successful
        """
        self.client.delete(f"organizations/{org_id}/groups/{group_id}/link")
        return True

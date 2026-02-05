# Copyright (c) 2026 Cisco Systems, Inc. and its affiliates
# SPDX-License-Identifier: Apache-2.0

"""
Admin Groups API usage examples
"""

from scc_sdk import Client, SCCError


def main():
    """Demonstrate Admin Groups API usage."""
    
    # Initialize client with access token
    access_token = "your_access_token_here"
    org_id = "your_org_id_here"
    
    client = Client(access_token=access_token)
    
    try:
        print("=" * 70)
        print("Admin Groups API Examples")
        print("=" * 70)
        
        # Example 1: List all admin groups for an organization
        print(f"\n1. Listing admin groups for organization {org_id}...")
        result = client.groups.list(org_id=org_id)
        groups = result.get("groups", [])
        print(f"   Found {len(groups)} groups")
        for group in groups[:5]:
            print(f"   - {group.get('name')} (ID: {group.get('id')}, Type: {group.get('type')})")
        
        # Example 2: Get a specific admin group
        if groups:
            group_id = groups[0].get("id")
            print(f"\n2. Getting admin group details for {group_id}...")
            group = client.groups.get(org_id=org_id, group_id=group_id)
            print(f"   Name: {group.get('name')}")
            print(f"   Description: {group.get('description')}")
            print(f"   Type: {group.get('type')}")
            print(f"   Created: {group.get('created')}")
            print(f"   Applies To: {group.get('appliesTo')}")
        
        # Example 3: Create a new admin group (commented out)
        # print("\n3. Creating a new admin group...")
        # new_group = client.groups.create(
        #     org_id=org_id,
        #     name="Engineering Team",
        #     description="Engineering department group",
        #     applies_to="all"
        # )
        # print(f"   Created: {new_group.get('name')} (ID: {new_group.get('id')})")
        
        # Example 4: Update an admin group (commented out)
        # print("\n4. Updating admin group...")
        # updated_group = client.groups.update(
        #     org_id=org_id,
        #     group_id=new_group["id"],
        #     name="Updated Engineering Team",
        #     description="Updated description for engineering team"
        # )
        # print(f"   Updated: {updated_group.get('name')}")
        
        # Example 5: Patch admin group (add/remove users and managed orgs) (commented out)
        # print("\n5. Patching admin group...")
        # result = client.groups.patch(
        #     org_id=org_id,
        #     group_id=new_group["id"],
        #     users=[
        #         {"operation": "add", "id": "user@example.com"},
        #         {"operation": "remove", "id": "olduser@example.com"}
        #     ],
        #     managed_orgs=[
        #         {"operation": "add", "id": "managed-org-id"}
        #     ]
        # )
        # print(f"   Patch results: {result}")
        
        # Example 6: Get managed organizations for a shared group
        if groups:
            group_id = groups[0].get("id")
            print(f"\n6. Getting managed organizations for group {group_id}...")
            try:
                managed_orgs = client.groups.get_managed_organizations(
                    org_id=org_id,
                    group_id=group_id
                )
                orgs = managed_orgs.get("organizations", [])
                print(f"   Found {len(orgs)} managed organizations")
                for org in orgs[:5]:
                    print(f"   - {org.get('name')} (ID: {org.get('id')})")
            except SCCError as e:
                print(f"   Note: {e} (This is expected for non-shared groups)")
        
        # Example 7: Get assigned roles for a group
        if groups:
            group_id = groups[0].get("id")
            print(f"\n7. Getting assigned roles for group {group_id}...")
            roles = client.groups.get_assigned_roles(org_id=org_id, group_id=group_id)
            role_list = roles.get("roles", [])
            print(f"   Found {len(role_list)} assigned roles")
            for role in role_list[:5]:
                print(f"   - {role.get('roleDisplayName')} ({role.get('productName')})")
        
        # Example 8: Get users in a group
        if groups:
            group_id = groups[0].get("id")
            print(f"\n8. Getting users in group {group_id}...")
            users = client.groups.get_users(org_id=org_id, group_id=group_id)
            user_list = users.get("users", [])
            print(f"   Found {len(user_list)} users")
            for user in user_list[:5]:
                print(f"   - {user.get('fullName')} ({user.get('email')})")
        
        # Example 9: Delete an admin group (commented out)
        # print("\n9. Deleting admin group...")
        # success = client.groups.delete(org_id=org_id, group_id=new_group["id"])
        # print(f"   Deleted: {success}")
        
    except SCCError as e:
        print(f"\nError: {e}")
    
    finally:
        client.close()
        print("\n" + "=" * 70)


if __name__ == "__main__":
    main()

"""
Groups API usage examples
"""

from scc_sdk import Client, SCCError


def main():
    """Demonstrate Groups API usage."""
    
    # Initialize client with access token
    access_token = "your_access_token_here"
    org_id = "your_org_id_here"
    
    client = Client(access_token=access_token)
    
    try:
        print("=" * 70)
        print("Groups API Examples")
        print("=" * 70)
        
        # Example 1: List all groups for an organization
        print(f"\n1. Listing groups for organization {org_id}...")
        result = client.groups.list(org_id=org_id)
        groups = result.get("groups", [])
        print(f"   Found {len(groups)} groups")
        for group in groups[:5]:
            print(f"   - {group.get('name')} (ID: {group.get('id')}, Type: {group.get('type')})")
        
        # Example 2: Get a specific group
        if groups:
            group_id = groups[0].get("id")
            print(f"\n2. Getting group details for {group_id}...")
            group = client.groups.get(org_id=org_id, group_id=group_id)
            print(f"   Name: {group.get('name')}")
            print(f"   Description: {group.get('description')}")
            print(f"   Type: {group.get('type')}")
            print(f"   Created: {group.get('created')}")
            print(f"   Is Shared: {group.get('isSharedGroup')}")
            print(f"   Applies To: {group.get('appliesTo')}")
        
        # Example 3: Create a new group (commented out)
        # print("\n3. Creating a new group...")
        # new_group = client.groups.create(
        #     org_id=org_id,
        #     name="Engineering Team",
        #     description="Engineering department group",
        #     applies_to="SOME_MANAGED"
        # )
        # print(f"   Created: {new_group.get('name')} (ID: {new_group.get('id')})")
        
        # Example 4: Update a group (commented out)
        # print("\n4. Updating group...")
        # updated_group = client.groups.update(
        #     org_id=org_id,
        #     group_id=new_group["id"],
        #     name="Updated Engineering Team",
        #     description="Updated description for engineering team"
        # )
        # print(f"   Updated: {updated_group.get('name')}")
        
        # Example 5: Delete a group (commented out)
        # print("\n5. Deleting group...")
        # success = client.groups.delete(org_id=org_id, group_id=new_group["id"])
        # print(f"   Deleted: {success}")
        
        # Example 6: Remove shared group from managed org (commented out)
        # print("\n6. Removing shared group from managed organization...")
        # success = client.groups.remove_shared_group(
        #     org_id=org_id,
        #     group_id=group_id
        # )
        # print(f"   Removed: {success}")
        
    except SCCError as e:
        print(f"\nError: {e}")
    
    finally:
        client.close()
        print("\n" + "=" * 70)


if __name__ == "__main__":
    main()

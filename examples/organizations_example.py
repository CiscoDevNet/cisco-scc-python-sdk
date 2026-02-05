# Copyright (c) 2026 Cisco Systems, Inc. and its affiliates
# SPDX-License-Identifier: Apache-2.0

"""
Organizations API usage examples
"""

from scc_sdk import Client, SCCError


def main():
    """Demonstrate Organizations API usage."""
    
    # Initialize client with access token
    access_token = "access_token"
    client = Client(access_token=access_token)
    
    try:
        print("=" * 70)
        print("Organizations API Examples")
        print("=" * 70)
        
        # Example 1: List all organizations
        print("\n1. Listing all organizations...")
        result = client.organizations.list(max=10)
        organizations = result.get("organizations", [])
        print(f"   Found {len(organizations)} organizations")
        for org in organizations[:3]:
            print(f"   - {org.get('name')} (ID: {org.get('id')}, Type: {org.get('type')})")
        
        # Example 2: Filter organizations by type
        print("\n2. Listing STANDALONE organizations...")
        result = client.organizations.list(type="STANDALONE", max=5)
        standalone_orgs = result.get("organizations", [])
        print(f"   Found {len(standalone_orgs)} standalone organizations")
        
        # Example 3: Get a specific organization
        if organizations:
            org_id = organizations[0].get("id")
            print(f"\n3. Getting organization details for {org_id}...")
            org = client.organizations.get(org_id=org_id)
            print(f"   Name: {org.get('name')}")
            print(f"   Type: {org.get('type')}")
            print(f"   Region: {org.get('regionCode')} - {org.get('regionDescription')}")
            print(f"   Created: {org.get('created')}")
        
        # Example 4: Create a new organization (commented out)
        # print("\n4. Creating a new organization...")
        # new_org = client.organizations.create(
        #     name="Test Organization",
        #     region_code="NAM",
        #     type="STANDALONE"
        # )
        # print(f"   Created: {new_org.get('name')} (ID: {new_org.get('id')})")
        
        # Example 5: Update organization name (commented out)
        # print("\n5. Updating organization name...")
        # updated_org = client.organizations.update(
        #     org_id=new_org["id"],
        #     name="Updated Test Organization"
        # )
        # print(f"   Updated: {updated_org.get('name')}")
        
        # Example 6: Search organizations by name
        print("\n6. Searching organizations by name...")
        result = client.organizations.list(name="Cisco", max=5)
        search_results = result.get("organizations", [])
        print(f"   Found {len(search_results)} organizations matching 'Cisco'")
        
        # Example 7: List with pagination
        print("\n7. Pagination example...")
        result = client.organizations.list(max=2, sort_by="name", order="ASC")
        print(f"   Retrieved {len(result.get('organizations', []))} organizations")
        if "cursor" in result:
            print(f"   Next page cursor: {result['cursor']}")
        
    except SCCError as e:
        print(f"\nError: {e}")
    
    finally:
        client.close()
        print("\n" + "=" * 70)


if __name__ == "__main__":
    main()

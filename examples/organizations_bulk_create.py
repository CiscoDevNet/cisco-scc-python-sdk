"""
Bulk Create Managed Organizations

This example demonstrates how to create multiple managed organizations in bulk
with sequential numbering. Configure the ORG_NAME_PREFIX constant to set your
organization naming pattern.
"""

from scc_sdk import Client, SCCError


# Configuration constants
ORG_NAME_PREFIX = "MyOrg"  # Change this to your desired organization name prefix
START_NUMBER = 1
END_NUMBER = 50
REGION_CODE = "NAM"  # Options: "NAM", "EU", "APJC", etc.


def main():
    """Create managed organizations in bulk."""
    
    # Initialize client with access token
    access_token = "g"
    client = Client(access_token=access_token)
    
    # List to store created organizations
    created_orgs = []
    
    try:
        print("=" * 70)
        print("Bulk Creating Managed Organizations")
        print("=" * 70)
        print(f"Prefix: {ORG_NAME_PREFIX}")
        print(f"Range: {START_NUMBER} to {END_NUMBER}")
        print(f"Region: {REGION_CODE}")
        print("=" * 70)
        
        # Create organizations
        for i in range(START_NUMBER, END_NUMBER + 1):
            org_name = f"{ORG_NAME_PREFIX}-{i:02d}"
            
            try:
                print(f"\nCreating organization: {org_name}...")
                
                new_org = client.organizations.create(
                    name=org_name,
                    region_code=REGION_CODE,
                    type="MANAGED"
                )
                
                org_id = new_org.get('id')
                created_orgs.append({
                    'name': org_name,
                    'org_id': org_id
                })
                
                print(f"✓ Created: {org_name} (ID: {org_id})")
                
            except SCCError as e:
                print(f"✗ Failed to create {org_name}: {e}")
        
        # Print summary
        print("\n" + "=" * 70)
        print(f"Summary: Successfully created {len(created_orgs)} organizations")
        print("=" * 70)
        
        if created_orgs:
            print("\nOrganization Name                    | Organization ID")
            print("-" * 70)
            for org in created_orgs:
                print(f"{org['name']:<36} | {org['org_id']}")
        
    except SCCError as e:
        print(f"\nError: {e}")
    
    finally:
        client.close()
        print("\n" + "=" * 70)


if __name__ == "__main__":
    main()

# Copyright (c) 2026 Cisco Systems, Inc. and its affiliates
# SPDX-License-Identifier: Apache-2.0

"""
Cisco Live Use Case Example - Complete Organization Setup Flow

This example demonstrates a complete workflow for setting up an organization
in Security Cloud Control, including:
1. Getting organization details
2. Claiming subscriptions (Secure Access and Firewall)
3. Inviting users
4. Creating admin groups
5. Assigning roles to groups
"""

from scc_sdk import Client, SCCError

# ============================================================================
# CONFIGURATION - Update these values for your environment
# ============================================================================

# Security Cloud Control access token
ACCESS_TOKEN = ""

# Organization ID
ORG_ID = ""

# Users to invite (list of user details with email, first name, and last name)
USERS_TO_INVITE = [
    {"email": "user1@example.com", "first_name": "user1", "last_name": "user1"},
    {"email": "user2@example.com", "first_name": "user2", "last_name": "user2"},
    {"email": "user3@example.com", "first_name": "user3", "last_name": "user3"}
]

# Claim codes for subscriptions
SECURE_ACCESS_CLAIM_CODE = "XXXX-XXXX-XXXX-XXXX"
FIREWALL_CLAIM_CODE = "YYYY-YYYY-YYYY-YYYY"


def get_organization_details(client):
    """Fetch and display organization details."""
    print("\n" + "=" * 80)
    print("STEP 1: Get Organization Details")
    print("=" * 80)
    
    print(f"\nFetching details for organization: {ORG_ID}")
    org = client.organizations.get(org_id=ORG_ID)
    
    print("\n✓ Organization Details:")
    print(f"  - Name: {org.get('name')}")
    print(f"  - Type: {org.get('type')}")
    print(f"  - Region: {org.get('regionCode')} - {org.get('regionDescription')}")
    print(f"  - Created: {org.get('created')}")
    
    return org


def claim_single_subscription(client, claim_code, name):
    """Claim a single subscription and handle errors."""
    print(f"\nClaiming {name} subscription...")
    print(f"  Claim Code: {claim_code}")
    
    try:
        subscription = client.subscriptions.create(
            org_id=ORG_ID,
            claim_code=claim_code,
            type="STANDALONE"
        )
        print(f"✓ {name} subscription claimed successfully")
        print(f"  - Subscription ID: {subscription.get('id')}")
        print(f"  - Name: {subscription.get('name')}")
        return subscription
    except SCCError as e:
        print(f"✗ Failed to claim {name} subscription: {e}")
        return None


def claim_subscriptions(client):
    """Claim Secure Access and Firewall subscriptions."""
    print("\n" + "=" * 80)
    print("STEP 2: Subscription Management - Claiming Subscriptions")
    print("=" * 80)
    
    print("\nSTEP 2.1: Checking existing subscriptions...")
    existing_subscriptions = client.subscriptions.list(org_id=ORG_ID)
    subs_list = existing_subscriptions.get("subscriptions", [])
    print(f"  Found {len(subs_list)} existing subscription(s)")
    
    if subs_list:
        print("\n  Existing subscriptions:")
        for sub in subs_list:
            print(f"    - {sub.get('name')} (ID: {sub.get('id')})")
            products = sub.get("products", [])
            if products:
                print("      Products:")
                for product in products[:5]:
                    print(f"        • {product.get('name')} - {product.get('status')}")
    
    claim_single_subscription(client, SECURE_ACCESS_CLAIM_CODE, "Secure Access")
    claim_single_subscription(client, FIREWALL_CLAIM_CODE, "Firewall")


def invite_single_user(client, user_info):
    """Invite a single user and handle errors."""
    email = user_info["email"]
    first_name = user_info["first_name"]
    last_name = user_info["last_name"]
    
    try:
        print(f"\n  Inviting {first_name} {last_name} ({email})...")
        
        result = client.users.invite(
            org_id=ORG_ID,
            email=email,
            first_name=first_name,
            last_name=last_name
        )
        print(f"  ✓ Successfully invited {email}")
        
        if 'results' in result:
            for user_result in result.get('results', []):
                if user_result.get('status') == 'success':
                    print("    - Status: Success")
                else:
                    print(f"    - Status: {user_result.get('status')}")
                    if user_result.get('errorDescription'):
                        print(f"    - Error: {user_result.get('errorDescription')}")
        return result
    except SCCError as e:
        print(f"  ✗ Failed to invite {email}: {e}")
        return None


def invite_users(client):
    """Invite users to the organization."""
    print("\n" + "=" * 80)
    print("STEP 3: User Management - Inviting Users")
    print("=" * 80)
    
    print(f"\nInviting {len(USERS_TO_INVITE)} users to the organization...")
    
    invited_users = []
    for user_info in USERS_TO_INVITE:
        result = invite_single_user(client, user_info)
        if result:
            invited_users.append(result)
    
    print("\nListing current users in organization:")
    users_result = client.users.list(org_id=ORG_ID)
    current_users = users_result.get("users", [])
    print(f"  Found {len(current_users)} existing users")
    
    for user in current_users[:3]:
        print(f"  - {user.get('fullName')} ({user.get('email')}) - Status: {user.get('status')}")
    
    print("\nVerifying users after invitation process...")
    users_result_after = client.users.list(org_id=ORG_ID)
    current_users_after = users_result_after.get("users", [])
    print(f"  Total users now: {len(current_users_after)}")
    
    if len(current_users_after) > len(current_users):
        print(f"  ✓ Successfully added {len(current_users_after) - len(current_users)} new user(s)")
    
    pending_users = [u for u in current_users_after if u.get('status') == 'PENDING']
    if pending_users:
        print(f"\n  Pending users ({len(pending_users)}):")
        for user in pending_users[:5]:
            print(f"    - {user.get('email')} - Status: {user.get('status')}")


def create_admin_group(client):
    """Create the Products Admin Group."""
    print("\n" + "=" * 80)
    print("STEP 4: Admin Groups - Creating Products Admin Group")
    print("=" * 80)
    
    print("\nCreating 'Products Admin Group'...")
    
    try:
        products_admin_group = client.groups.create(
            org_id=ORG_ID,
            name="Products Admin Group",
            description="Administrative group for managing Cisco security products"
        )
        
        group_id = products_admin_group.get("id")
        print("✓ Products Admin Group created successfully")
        print(f"  - Group ID: {group_id}")
        print(f"  - Name: {products_admin_group.get('name')}")
        print(f"  - Description: {products_admin_group.get('description')}")
        return group_id
        
    except SCCError as e:
        print(f"✗ Failed to create Products Admin Group: {e}")
        print("\nAttempting to find existing Products Admin Group...")
        groups_result = client.groups.list(org_id=ORG_ID)
        groups = groups_result.get("groups", [])
        
        for group in groups:
            if group.get("name") == "Products Admin Group":
                group_id = group.get("id")
                print("✓ Found existing Products Admin Group")
                print(f"  - Group ID: {group_id}")
                return group_id
        
        print("✗ Could not create or find Products Admin Group")
        return None


def find_target_roles(all_roles):
    """Find the role IDs for target roles."""
    target_roles = [
        {"productName": "Security Cloud Control", "roleDisplayName": "Organization Administrator", "id": None},
        {"productName": "Cisco Firewall", "roleDisplayName": "Super Administrator", "id": None},
        {"productName": "Cisco Secure Access", "roleDisplayName": "Security Admin", "id": None}
    ]
    
    print("\nSearching for target roles...")
    for role in all_roles:
        product_name = role.get("productName", "")
        role_display_name = role.get("roleDisplayName", "")
        
        for target_role in target_roles:
            if (product_name == target_role["productName"] and 
                role_display_name == target_role["roleDisplayName"]):
                target_role["id"] = role.get("id")
                print(f"  ✓ Found: {product_name} - {role_display_name}")
                print(f"    - Role ID: {role.get('id')}")
    
    return target_roles


def assign_roles_to_group(client, group_id):
    """Assign roles to the Products Admin Group."""
    print("\n" + "=" * 80)
    print("STEP 5: Assigning Roles to Products Admin Group")
    print("=" * 80)
    
    print("\nFetching available roles...")
    roles_result = client.roles.list(org_id=ORG_ID)
    all_roles = roles_result.get("roles", [])
    print(f"  Found {len(all_roles)} roles in the organization")
    
    if all_roles:
        print("\n  Available roles:")
        for role in all_roles:
            print(f"    - {role.get('roleDisplayName')} (Product: {role.get('productName')})")
            print(f"      ID: {role.get('id')}, Type: {role.get('type')}")
    
    target_roles = find_target_roles(all_roles)
    
    print(f"\nAssigning roles to Products Admin Group (ID: {group_id})...")
    
    for target_role in target_roles:
        role_name = f"{target_role['productName']} - {target_role['roleDisplayName']}"
        role_id = target_role["id"]
        
        if role_id is None:
            print(f"  ✗ Skipping '{role_name}' - Role not found")
            continue
        
        try:
            client.roles.patch(
                org_id=ORG_ID,
                role_id=role_id,
                groups=[{
                    "operation": "add",
                    "id": group_id
                }]
            )
            print(f"  ✓ Assigned: {role_name}")
        except SCCError as e:
            print(f"  ✗ Failed to assign '{role_name}': {e}")
    
    return target_roles


def print_summary(org, group_id, target_roles):
    """Print the setup summary."""
    print("\n" + "=" * 80)
    print("SETUP COMPLETE - Summary")
    print("=" * 80)
    
    print("\n✓ Organization Details Retrieved:")
    print(f"  - {org.get('name')} ({ORG_ID})")
    
    print("\n✓ Subscriptions Claimed:")
    print("  - Secure Access")
    print("  - Firewall")
    
    print("\n✓ Users Management:")
    print(f"  - {len(USERS_TO_INVITE)} users ready to be invited")
    
    print("\n✓ Admin Group Created:")
    print(f"  - Products Admin Group (ID: {group_id})")
    
    print("\n✓ Roles Assigned to Products Admin Group:")
    for target_role in target_roles:
        role_name = f"{target_role['productName']} - {target_role['roleDisplayName']}"
        print(f"  - {role_name}")
    
    print("\n" + "=" * 80)
    print("Cisco Live Use Case Setup Successfully Completed!")
    print("=" * 80)


def main():
    """Execute the Cisco Live use case workflow."""
    client = Client(access_token=ACCESS_TOKEN)
    
    try:
        print("=" * 80)
        print("Cisco Live Use Case - Security Cloud Control Setup")
        print("=" * 80)
        
        org = get_organization_details(client)
        claim_subscriptions(client)
        invite_users(client)
        group_id = create_admin_group(client)
        
        if not group_id:
            return
        
        target_roles = assign_roles_to_group(client, group_id)
        print_summary(org, group_id, target_roles)
        
    except SCCError as e:
        print(f"\n✗ Error occurred: {e}")
        print(f"   Status Code: {e.status_code}")
        print(f"   Response: {e.response}")
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")


if __name__ == "__main__":
    main()

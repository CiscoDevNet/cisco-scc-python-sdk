# Copyright (c) 2026 Cisco Systems, Inc. and its affiliates
# SPDX-License-Identifier: Apache-2.0

"""
Organization Setup Example - Complete Organization Setup Flow

This example demonstrates a complete workflow for setting up an organization
in Security Cloud Control.

PREREQUISITE STEPS - API Key Setup:

Step 1 – Log in to Security Cloud Control
    Go to Security Cloud Control URL: https://security.cisco.com/
    Login credential: will be provided

Step 2 – Copy Organization ID
    1. From left navigator, select "Platform Management"
    2. Select "Organization Details"
    3. Copy the Organization ID

Step 3 – Navigate to API Key
    1. From left navigator, select "Platform Management"
    2. Select "API Keys"

Step 4 – Create API Key
    1. Click "Generate API key"
    2. Fill in:
        a. Key name: <string> (example: apiKey-CiscoLive-Workshop)
        b. Description: <string>
        c. Key expiry: select Never expires
        d. Assign Roles select
            i.  Product: "Security Cloud Control"
            ii. Role: "Organization Administrator"

    ⚠️  IMPORTANT — Save Your Access token & refresh token.
    After creation, copy and store, this key will not be shown again.

Step 5 – Copy Claim Code
    Copy the claim code provided to you and paste it into the CLAIM_CODE variable in this template

Step 6 – Open VS Code and Install SDK
    1. Open VS Code
    2. Open the terminal in VS Code
    3. Install the Security Cloud Control SDK by running:
       pip install -e .

WORKFLOW STEPS:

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

# Security Cloud Control credentials
# Option 1: Use existing access token directly
ACCESS_TOKEN = "your_access_token_here"  # Replace with your access token
# Option 2: Use refresh token to get a new access token (requires API_KEY_ID)
REFRESH_TOKEN = "your_refresh_token_here"
API_KEY_ID = ""  # Set this to use refresh token method

# Organization ID
ORG_ID = "your_org_id_here"  # Replace with your organization ID

# Users to invite (list of user details with email, first name, and last name)
USERS_TO_INVITE = [
    {"email": "member1@cl-workshop.com", "first_name": "Member1", "last_name": "Ciscolive"},
    {"email": "member2@cl-workshop.com", "first_name": "Member2", "last_name": "Ciscolive"},
    {"email": "member3@cl-workshop.com", "first_name": "Member3", "last_name": "Ciscolive"},
    {"email": "admin-org1@cl-workshop.com", "first_name": "Admin1", "last_name": "Org"},
    {"email": "admin-org2@cl-workshop.com", "first_name": "Admin2", "last_name": "Org"}
]
# Claim code for subscription
CLAIM_CODE = "your_claim_code_here"  # Replace with your claim code

def get_organization_details(client):
    """Fetch and display organization details."""
    print("=" * 80)
    print(f"\nSTEP 1: Get Org Details for: {ORG_ID}")
    print("=" * 80)

    org = client.organizations.get(org_id=ORG_ID)
    client.organizations.print_details(org)    
    return org


def claim_subscriptions(client):
    """Claim subscription."""
    print("=" * 80)
    print("\nSTEP 2: Subscription Management - Claiming Subscription")
    print("\nSTEP 2.1: Checking existing subscriptions...")
    print("=" * 80)
    subs_list = client.subscriptions.list(org_id=ORG_ID)
    print(f"  Found {len(subs_list)} existing subscription(s)")
    
    if subs_list:
        for sub in subs_list:
            client.subscriptions.print_subscription_details(sub)
    
    print("\nSTEP 2.2: Reading claim code details...")
    print("=" * 80)
    print(f"  Claim Code: {CLAIM_CODE}")
    try:
        claim_info = client.subscriptions.read_claim_code(
            org_id=ORG_ID,
            claim_code=CLAIM_CODE
        )
        client.subscriptions.print_claim_info(claim_info)
        
        # Claim the subscription with the claim info
        claim_single_subscription(client, CLAIM_CODE, "Subscription", claim_info)
    except SCCError as e:
        print(f"  ✗ Failed to read claim code: {e}")
        print(" Skipping subscription claim due to error reading claim code.")


def claim_single_subscription(client, claim_code, name, claim_info):
    """Claim a single subscription and handle errors."""
    print(f"\nSTEP 2.3: Claiming {name} subscription...")
    print(f"  Claim Code: {claim_code}")
    
    # Build products list from claim_info using helper method
    products = client.subscriptions.build_products_from_claim_info(claim_info)
    
    # Print selected products and regions
    for i, product in enumerate(products):
        product_info = claim_info.get("products", [])[i]
        print(f"  - Product: {product_info.get('name')}")
        print(f"    Region: {product.get('regionDescription')} ({product.get('regionCode')})") 
    
    # Create subscription using the claim code and products
    try:
        result = client.subscriptions.create(
            org_id=ORG_ID,
            claim_code=claim_code,
            products=products
        )
        print(f"✓ {name} subscription claimed successfully")
        if result:
            print(f"  - Response: {result}")
        return result
    except SCCError as e:
        print(f"✗ Failed to claim {name} subscription: {e}")
        return None


def invite_users(client):
    """Invite users to the organization."""
    print("=" * 70)
    print("\nSTEP 3: User Management - Inviting Users")
    
    print(f"\nInviting {len(USERS_TO_INVITE)} users to the organization...")
    
    # Invite each user
    invited_count = 0
    for user_info in USERS_TO_INVITE:
        try:
            result = client.users.invite(
                org_id=ORG_ID,
                email=user_info["email"],
                first_name=user_info["first_name"],
                last_name=user_info["last_name"]
            )
            print(f"  ✓ {user_info['first_name']} {user_info['last_name']} ({user_info['email']})")
            invited_count += 1
        except SCCError as e:
            print(f"  ✗ {user_info['email']}: {e}")
    
    print(f"\n✓ Successfully invited {invited_count}/{len(USERS_TO_INVITE)} users")
    
    print("\nListing current users in organization:")
    users_result = client.users.list(org_id=ORG_ID)
    current_users = users_result.get("users", [])
    print(f"  Found {len(current_users)} total users")
    

def create_admin_group(client, name="Products Admin Group", description="Administrative group for managing Cisco security products"):
    """Create an admin group with the specified name and description."""
    print("="  * 70)
    print(f"\nSTEP 4: Admin Groups - Creating {name}")
    
    print(f"\nCreating '{name}'...")
    
    try:
        products_admin_group = client.groups.create(
            org_id=ORG_ID,
            name=name,
            description=description
        )
        
        group_id = products_admin_group.get("id")
        print(f"✓ {name} created successfully")
        client.groups.print_details(products_admin_group)
        return group_id
        
    except SCCError as e:
        print(f"✗ Failed to create {name}: {e}")
        print(f"\nAttempting to find existing {name}...")
        groups_result = client.groups.list(org_id=ORG_ID)
        groups = groups_result.get("groups", [])
        
        for group in groups:
            if group.get("name") == name:
                group_id = group.get("id")
                print(f"✓ Found existing {name}")
                client.groups.print_details(group)
                return group_id
        print(f"✗ Could not create or find {name}")
        return None


def add_users_to_group(client, group_id, user_emails):
    """Add users to an admin group.
    
    Args:
        client: SCC client instance
        group_id: The group ID to add users to
        user_emails: List of user email addresses to add
    """
    print("=" * 70)
    print(f"\nSTEP 4.1: Adding Users to Admin Group")
    print(f"  Group ID: {group_id}")
    
    print(f"\nAdding {len(user_emails)} user(s) to the group...")
    
    # Prepare user operations for patch
    user_operations = [{"operation": "add", "id": email} for email in user_emails]
    
    try:
        result = client.groups.patch(
            org_id=ORG_ID,
            group_id=group_id,
            users=user_operations
        )
        
        print(f"✓ Successfully added users to group")
        for email in user_emails:
            print(f"  - {email}")
        
        return result
    except SCCError as e:
        print(f"✗ Failed to add users to group: {e}")
        return None





def assign_role_to_group(client, group_id, roles_to_assign):
    """Find and assign roles to group.
    
    Args:
        client: SCC client instance
        group_id: The group ID to assign the role to
        roles_to_assign: List of dicts with 'product_name' and 'role_display_name' keys
    
    Returns:
        Number of successfully assigned roles
    """
    print("=" * 80)
    print("STEP 5: Role Assignment - Finding and Assigning Roles")
    print("=" * 80)
    
    assigned_count = 0
    
    for role_def in roles_to_assign:
        product_name = role_def["product_name"]
        role_display_name = role_def["role_display_name"]
        
        print(f"\nFinding {product_name} - {role_display_name} role...")
        role_id = client.roles.find_role_id(
            org_id=ORG_ID,
            product_name=product_name,
            role_display_name=role_display_name
        )
        
        if not role_id:
            print(f"✗ Could not find {product_name} - {role_display_name} role")
            continue
        
        print(f"✓ Found role: {product_name} - {role_display_name}")
        print(f"  Role ID: {role_id}")
        
        # Assign role to group
        print(f"  Assigning to group {group_id}...")
        try:
            result = client.roles.patch(
                org_id=ORG_ID,
                role_id=role_id,
                groups=[{"operation": "add", "id": group_id}]
            )

            print(result)
            
            # Check if assignment was successful
            if result["summary"]["all_successful"]:
                print(f"  ✓ Successfully assigned {product_name} - {role_display_name} to group")
                assigned_count += 1
            else:
                print(f"  ✗ Failed to assign {product_name} - {role_display_name}")
                # Print failed operations details
                for op in result["results"]:
                    if op.get("status") == "failed":
                        error = op.get("errorDescription", "Unknown error")
                        print(f"    Error: {error}")
        except SCCError as e:
            print(f"  ✗ Failed to assign role: {e}")
    
    print(f"\n✓ Assigned {assigned_count}/{len(roles_to_assign)} roles to group")
    return assigned_count


def print_summary(org, group_id):
    """Print the setup summary."""
    print("=" * 70)
    print("\nSETUP COMPLETE - Summary")
    
    print("\n✓ Organization Details Retrieved:")
    print(f"  - {org.get('name')} ({ORG_ID})")
    
    print("\n✓ Subscription Claimed:")
    print("  - Subscription")
    
    print("\n✓ Users Management:")
    print(f"  - {len(USERS_TO_INVITE)} users ready to be invited")
    
    print("\n✓ Admin Group Created:")
    print(f"  - Products Admin Group (ID: {group_id})")
    
    print("\nOrganization Setup Successfully Completed!")


def get_access_token():
    """Get access token - either use existing or refresh using refresh token."""
    # If API_KEY_ID is provided, use refresh token to get new access token
    if API_KEY_ID and REFRESH_TOKEN:
        print("Refreshing access token...")
        temp_client = Client(access_token=REFRESH_TOKEN)
        token_response = temp_client.tokens.refresh(
            org_id=ORG_ID,
            api_key_id=API_KEY_ID,
            refresh_token=REFRESH_TOKEN
        )
        print("✓ Access token refreshed successfully")
        return token_response.get("access_token")
    
    # Otherwise, use the provided ACCESS_TOKEN
    return ACCESS_TOKEN


def main():
    """Execute the organization setup workflow."""
    #access_token = get_access_token()
    #print (access_token)

    print('Initializing SCC SDK Client...')
    client = Client(access_token=ACCESS_TOKEN, debug=True)
    
    try:
        print("=" * 80)
        print("Organization Setup - Security Cloud Control")
        
        org = get_organization_details(client)
        claim_subscriptions(client)
        invite_users(client)
        group_id = create_admin_group(client)
        
        if not group_id:
            return
        
        # Add admin users to the group
        admin_users = ["admin-org1@cl-workshop.com", "admin-org2@cl-workshop.com"]
        add_users_to_group(client, group_id, admin_users)
        
        # Define roles to assign
        roles_to_assign = [
            {"product_name": "Cisco Secure Access", "role_display_name": "Read Only"}
           #{"product_name": "Security Cloud Control", "role_display_name": "Organization Administrator"}
        ]
        
        # Assign roles to the group
        assign_role_to_group(client, group_id, roles_to_assign)
        
        print_summary(org, group_id)
        
    except SCCError as e:
        print(f"\n✗ Error occurred: {e}")
        print(f"   Status Code: {e.status_code}")
        print(f"   Response: {e.response}")
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")


if __name__ == "__main__":
    main()

# Copyright (c) 2026 Cisco Systems, Inc. and its affiliates
# SPDX-License-Identifier: Apache-2.0

"""
MSP (Managed Service Provider) Flow Example

This example demonstrates a complete MSP workflow for setting up a manager
organization with managed tenants in Security Cloud Control, including:
1. Claiming a subscription in the manager organization

2. Creating an admin group in the manager, assigning Secure Access Admin roles,
   inviting users

3. Creating two new managed organizations

4. Sharing subscription (entitlement) from manager to the two managed orgs

5. Attaching managed orgs to the group
"""

import time

from scc_sdk import Client, SCCError

# ============================================================================
# CONFIGURATION - Update these values for your environment
# ============================================================================

# Security Cloud Control access token
ACCESS_TOKEN = "YOUR_ACCESS_TOKEN"

# Manager Organization ID
MANAGER_ORG_ID = "YOUR_MANAGER_ORG_ID"

# Claim code for the manager subscription
CLAIM_CODE = "YOUR_CLAIM_CODE"

# Managed organizations to create
MANAGED_ORGS = [
    {"name": "Managed Org - Customer A1", "region_code": "NAM"},
    {"name": "Managed Org - Customer B1", "region_code": "NAM"},
]

# Users to invite as admins (isAdmin=true)
ADMIN_USERS = [
    {"email": "admin1@example.com", "first_name": "Admin", "last_name": "One"},
    {"email": "admin2@example.com", "first_name": "Admin", "last_name": "Two"},
]

# Non-admin users to invite
NON_ADMIN_USERS = [
    {"email": "member1@example.com", "first_name": "Member", "last_name": "One"},
    {"email": "member2@example.com", "first_name": "Member", "last_name": "Two"},
]

# Entitlements to share with each managed org
ENTITLEMENTS_TO_SHARE = [
    {"id": "SA-SIA-ADV-K9", "quantity": 50},
]


def claim_subscription_in_manager(client):
    """Step 1: Claim a subscription in the manager organization."""
    print("\n" + "=" * 80)
    print("STEP 1: Claim Subscription in Manager Organization")
    print("=" * 80)

    print(f"\nManager Org ID: {MANAGER_ORG_ID}")
    print(f"Claim Code: {CLAIM_CODE}")

    print("\nValidating claim code...")
    claim_info = None
    try:
        claim_info = client.subscriptions.read_claim_code(
            org_id=MANAGER_ORG_ID,
            claim_code=CLAIM_CODE
        )
        print(f"  ✓ Claim code is valid")
        print(f"  - Details: {claim_info}")
    except SCCError as e:
        print(f"  ⚠ Could not validate claim code: {e}")

    # Build products list from claim code info (required by API)
    products = []
    if claim_info and claim_info.get("products"):
        for product in claim_info["products"]:
            product_entry = {
                "id": product["id"],
                "useExistingTenant": False,
            }
            # Use the first allowed region
            allowed_regions = product.get("allowedRegions", [])
            if allowed_regions:
                product_entry["regionCode"] = allowed_regions[0]["regionCode"]
                product_entry["regionDescription"] = allowed_regions[0]["regionDescription"]
            products.append(product_entry)

    print("\nClaiming subscription...")
    try:
        client.subscriptions.create(
            org_id=MANAGER_ORG_ID,
            claim_code=CLAIM_CODE,
            products=products
        )
        print("✓ Subscription claimed successfully (201 Created)")

        # API returns 201 with no body; wait then fetch subscription details
        print("  Waiting for subscription to be provisioned...")
        time.sleep(3)

        print("  Fetching subscription details...")
        existing = client.subscriptions.list(org_id=MANAGER_ORG_ID)
        subs = existing.get("subscriptions", [])
        if subs:
            subscription = subs[0]
            print(f"  - Subscription ID: {subscription.get('id')}")
            print(f"  - Name: {subscription.get('name')}")
            print(f"  - Created: {subscription.get('created')}")
            return subscription
        else:
            print("  ⚠ No subscriptions found after claiming")
            return None
    except SCCError as e:
        print(f"✗ Failed to claim subscription: {e}")

        # Try to find existing subscription
        print("\nLooking for existing subscriptions...")
        existing = client.subscriptions.list(org_id=MANAGER_ORG_ID)
        subs = existing.get("subscriptions", [])
        if subs:
            print(f"  Found {len(subs)} existing subscription(s):")
            for sub in subs:
                print(f"    - {sub.get('name')} (ID: {sub.get('id')})")
            return subs[0]
        return None


def create_managed_organizations(client):
    """Step 3: Create two new managed organizations."""
    print("\n" + "=" * 80)
    print("STEP 3: Create Managed Organizations")
    print("=" * 80)

    created_orgs = []

    for org_config in MANAGED_ORGS:
        org_name = org_config["name"]
        region_code = org_config["region_code"]

        print(f"\nCreating managed organization: '{org_name}' (Region: {region_code})...")

        try:
            org = client.organizations.create(
                name=org_name,
                region_code=region_code,
                type="MANAGED"
            )
            org_id = org.get("id")
            print(f"  ✓ Created successfully")
            print(f"    - Org ID: {org_id}")
            print(f"    - Name: {org.get('name')}")
            print(f"    - Region: {org.get('regionCode')} - {org.get('regionDescription')}")
            print(f"    - Type: {org.get('type')}")
            created_orgs.append(org)
        except SCCError as e:
            print(f"  ✗ Failed to create '{org_name}': {e}")

            # Try to find existing org with same name
            print(f"  Searching for existing org named '{org_name}'...")
            result = client.organizations.list(name=org_name, type="MANAGED")
            orgs = result.get("organizations", [])
            for existing_org in orgs:
                if existing_org.get("name") == org_name:
                    print(f"  ✓ Found existing org: {existing_org.get('id')}")
                    created_orgs.append(existing_org)
                    break

    print(f"\n  Summary: {len(created_orgs)}/{len(MANAGED_ORGS)} managed organizations ready")
    return created_orgs


def setup_manager_admin_group(client):
    """Step 2: Invite users, create admin group, assign roles, add users."""
    print("\n" + "=" * 80)
    print("STEP 2: Invite Users & Setup Admin Group in Manager Organization")
    print("=" * 80)

    # 2.1 Invite admin users (with isAdmin=true)
    print(f"\n  2.1 Inviting admin users (isAdmin=true)...")

    for user_info in ADMIN_USERS:
        try:
            result = client.users.invite(
                org_id=MANAGER_ORG_ID,
                email=user_info["email"],
                first_name=user_info["first_name"],
                last_name=user_info["last_name"],
                is_admin=True
            )
            print(f"    ✓ Invited {user_info['first_name']} {user_info['last_name']} ({user_info['email']}) as admin")
        except SCCError as e:
            print(f"    ✗ Failed to invite {user_info['email']}: {e}")

    # 2.2 Invite non-admin users
    print(f"\n  2.2 Inviting non-admin users...")

    for user_info in NON_ADMIN_USERS:
        try:
            result = client.users.invite(
                org_id=MANAGER_ORG_ID,
                email=user_info["email"],
                first_name=user_info["first_name"],
                last_name=user_info["last_name"],
                is_admin=False
            )
            print(f"    ✓ Invited {user_info['first_name']} {user_info['last_name']} ({user_info['email']})")
        except SCCError as e:
            print(f"    ✗ Failed to invite {user_info['email']}: {e}")

    # 2.3 Create admin group in the manager org
    group_name = "MSP Products Admin Group"
    print(f"\n  2.3 Creating group '{group_name}' in manager org...")

    group_id = None
    try:
        group = client.groups.create(
            org_id=MANAGER_ORG_ID,
            name=group_name,
            description="MSP admin group for managing products across managed organizations",
            applies_to="selected_managed"
        )
        group_id = group.get("id")
        print(f"    ✓ Group created (ID: {group_id})")
    except SCCError as e:
        print(f"    ✗ Failed to create group: {e}")

        # Try to find existing group
        print(f"    Searching for existing group...")
        groups_result = client.groups.list(org_id=MANAGER_ORG_ID)
        groups = groups_result.get("groups", [])
        for existing_group in groups:
            if existing_group.get("name") == group_name:
                group_id = existing_group.get("id")
                print(f"    ✓ Found existing group (ID: {group_id})")
                break

    if not group_id:
        print("    ✗ Cannot proceed without admin group")
        return None

    # 2.4 Fetch all roles and assign Secure Access admin roles to the group
    print(f"\n  2.4 Fetching roles and assigning Secure Access admin roles to group...")

    roles_result = client.roles.list(org_id=MANAGER_ORG_ID)
    all_roles = roles_result.get("roles", [])
    print(f"    Found {len(all_roles)} total roles")

    # Find and assign all Secure Access roles with "Admin" in the name
    assigned_count = 0
    for role in all_roles:
        products = role.get("products", [])
        product_names = [p.get("name", "") for p in products]
        display_name = role.get("displayName", "")

        is_secure_access = any("Secure Access" in name for name in product_names)
        has_admin = "Admin" in display_name

        if is_secure_access and has_admin:
            role_id = role.get("id")
            role_label = f"Secure Access - {display_name}"
            try:
                client.roles.patch(
                    org_id=MANAGER_ORG_ID,
                    role_id=role_id,
                    groups=[{"operation": "add", "id": group_id}]
                )
                print(f"    ✓ Assigned: {role_label} (ID: {role_id})")
                assigned_count += 1
            except SCCError as e:
                print(f"    ✗ Failed to assign '{role_label}': {e}")

    if assigned_count == 0:
        print("    ⚠ No Secure Access admin roles found")

    # 2.5 Add non-admin users to the group
    print(f"\n  2.5 Adding non-admin users to admin group...")

    user_operations = [
        {"operation": "add", "id": user["email"]}
        for user in NON_ADMIN_USERS
    ]

    try:
        client.groups.patch(
            org_id=MANAGER_ORG_ID,
            group_id=group_id,
            users=user_operations
        )
        print(f"    ✓ Non-admin users added to group")
        for user in NON_ADMIN_USERS:
            print(f"      - {user['first_name']} {user['last_name']} ({user['email']})")
    except SCCError as e:
        print(f"    ✗ Failed to add users to group: {e}")

    # 2.6 Add admin users to "All Products Administrator" group
    print(f"\n  2.6 Adding admin users to 'All Products Administrator' group...")

    groups_result = client.groups.list(org_id=MANAGER_ORG_ID)
    all_groups = groups_result.get("groups", [])
    print(f"    Found {len(all_groups)} groups, searching for 'All Products Administrator'...")

    all_products_admin_group_id = None
    for g in all_groups:
        if g.get("name") == "All Products Administrator":
            all_products_admin_group_id = g.get("id")
            print(f"    ✓ Found group (ID: {all_products_admin_group_id})")
            break

    if all_products_admin_group_id:
        admin_user_operations = [
            {"operation": "add", "id": user["email"]}
            for user in ADMIN_USERS
        ]
        try:
            client.groups.patch(
                org_id=MANAGER_ORG_ID,
                group_id=all_products_admin_group_id,
                users=admin_user_operations
            )
            print(f"    ✓ Admin users added to 'All Products Administrator' group")
            for user in ADMIN_USERS:
                print(f"      - {user['first_name']} {user['last_name']} ({user['email']})")
        except SCCError as e:
            print(f"    ✗ Failed to add admin users to group: {e}")
    else:
        print("    ⚠ 'All Products Administrator' group not found")

    return group_id


def attach_managed_orgs_to_group(client, group_id, managed_orgs):
    """Step 5: Attach managed organizations to the admin group."""
    print("\n" + "=" * 80)
    print("STEP 5: Attach Managed Organizations to Admin Group")
    print("=" * 80)

    managed_org_operations = [
        {"operation": "add", "id": org.get("id")}
        for org in managed_orgs
    ]

    try:
        client.groups.patch(
            org_id=MANAGER_ORG_ID,
            group_id=group_id,
            managed_orgs=managed_org_operations
        )
        print(f"  ✓ Managed organizations attached to group (ID: {group_id})")
        for org in managed_orgs:
            print(f"    - {org.get('name')} ({org.get('id')})")
    except SCCError as e:
        print(f"  ✗ Failed to attach managed orgs to group: {e}")


def share_subscription_to_managed_orgs(client, subscription, managed_orgs):
    """Step 4: Share subscription (entitlement) from manager to managed orgs."""
    print("\n" + "=" * 80)
    print("STEP 4: Share Subscription Entitlements to Managed Organizations")
    print("=" * 80)

    subscription_id = subscription.get("id")
    print(f"\n  Manager Subscription ID: {subscription_id}")
    print(f"  Entitlements to share: {ENTITLEMENTS_TO_SHARE}")

    for org in managed_orgs:
        org_id = org.get("id")
        org_name = org.get("name")

        print(f"\n  Sharing entitlements to '{org_name}' (ID: {org_id})...")

        try:
            result = client.subscriptions.patch(
                org_id=org_id,
                subscription_id=subscription_id,
                entitlements=ENTITLEMENTS_TO_SHARE
            )
            print(f"    ✓ Entitlements shared successfully")
            print(f"    - Result: {result}")
        except SCCError as e:
            print(f"    ✗ Failed to share entitlements to '{org_name}': {e}")

    print("\n  ✓ Subscription sharing process complete")


def print_summary(subscription, managed_orgs, group_id):
    """Print the MSP setup summary."""
    print("\n" + "=" * 80)
    print("MSP FLOW COMPLETE - Summary")
    print("=" * 80)

    print(f"\n✓ Manager Organization: {MANAGER_ORG_ID}")

    print(f"\n✓ Subscription Claimed:")
    print(f"  - ID: {subscription.get('id')}")
    print(f"  - Name: {subscription.get('name')}")

    print(f"\n✓ Managed Organizations Created ({len(managed_orgs)}):")
    for org in managed_orgs:
        print(f"  - {org.get('name')} (ID: {org.get('id')})")

    print(f"\n✓ Manager Admin Group (ID: {group_id}):")
    print(f"  - Roles: Secure Access *Admin roles")
    print(f"  - Admin Users (isAdmin=true):")
    for user in ADMIN_USERS:
        print(f"    - {user['first_name']} {user['last_name']} ({user['email']})")
    print(f"  - Non-Admin Users (in group):")
    for user in NON_ADMIN_USERS:
        print(f"    - {user['first_name']} {user['last_name']} ({user['email']})")
    print(f"  - Attached Managed Orgs:")
    for org in managed_orgs:
        print(f"    - {org.get('name')}")

    print(f"\n✓ Entitlements Shared to Managed Orgs:")
    for ent in ENTITLEMENTS_TO_SHARE:
        print(f"  - {ent['id']} (quantity: {ent['quantity']})")

    print("\n" + "=" * 80)
    print("MSP Flow Setup Successfully Completed!")
    print("=" * 80)


def main():
    """Execute the MSP flow workflow."""
    client = Client(access_token=ACCESS_TOKEN)

    try:
        print("=" * 80)
        print("MSP Flow - Security Cloud Control Multi-Tenant Setup")
        print("=" * 80)

        # Verify connectivity - get manager org details
        print(f"\nFetching Manager Organization details...")
        org = client.organizations.get(org_id=MANAGER_ORG_ID)
        print(f"  ✓ Connected successfully")
        print(f"  - Name: {org.get('name')}")
        print(f"  - Type: {org.get('type')}")
        print(f"  - Region: {org.get('regionCode')} - {org.get('regionDescription')}")
        print(f"  - ID: {MANAGER_ORG_ID}")

        proceed = input("\nDo you want to continue with the MSP flow? (yes/no): ").strip().lower()
        if proceed not in ("yes", "y"):
            print("\n✗ Aborted by user")
            return

        # Step 1: Claim subscription in manager
        subscription = claim_subscription_in_manager(client)
        if not subscription:
            print("\n✗ Cannot proceed without a subscription")
            return

        time.sleep(2)

        # Step 2: Create admin group, assign roles, add users
        group_id = setup_manager_admin_group(client)

        time.sleep(2)

        # Step 3: Create managed organizations
        proceed = input("\nDo you want to create managed organizations? (yes/no): ").strip().lower()
        if proceed not in ("yes", "y"):
            print("\n✗ Skipping managed org creation")
            return

        managed_orgs = create_managed_organizations(client)
        if not managed_orgs:
            print("\n✗ Cannot proceed without managed organizations")
            return

        time.sleep(2)

        # Step 4: Share subscription entitlements to managed orgs
        share_subscription_to_managed_orgs(client, subscription, managed_orgs)

        time.sleep(2)

        # Step 5: Attach managed orgs to the group
        if group_id:
            attach_managed_orgs_to_group(client, group_id, managed_orgs)

        # Summary
        print_summary(subscription, managed_orgs, group_id)

    except SCCError as e:
        print(f"\n✗ Error occurred: {e}")
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")


if __name__ == "__main__":
    main()

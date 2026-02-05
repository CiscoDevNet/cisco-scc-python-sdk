# Copyright (c) 2026 Cisco Systems, Inc. and its affiliates
# SPDX-License-Identifier: Apache-2.0

"""
Example usage of Roles resource API
"""

from scc_sdk import Client

# Initialize the client
client = Client(access_token="your_access_token_here")

# Example organization ID
org_id = "550e8400-e29b-41d4-a716-446655440000"

# List all roles
print("Listing all roles...")
roles = client.roles.list(org_id=org_id)
print(f"Found {len(roles.get('roles', []))} roles")

# List roles by type
print("\nListing custom roles...")
custom_roles = client.roles.list(org_id=org_id, type="CUSTOM")
print(f"Found {len(custom_roles.get('roles', []))} custom roles")

print("\nListing bundled roles...")
bundled_roles = client.roles.list(org_id=org_id, type="BUNDLED")
print(f"Found {len(bundled_roles.get('roles', []))} bundled roles")

print("\nListing static roles...")
static_roles = client.roles.list(org_id=org_id, type="STATIC")
print(f"Found {len(static_roles.get('roles', []))} static roles")

# Get a specific role
print("\nGetting role details...")
role_id = "01a8c996-4297-426e-8e23-9034b267a423"
role = client.roles.get(org_id=org_id, role_id=role_id)
print(f"Role: {role.get('roleDisplayName')}")
print(f"Product: {role.get('productName')}")
print(f"Type: {role.get('type')}")
print(f"Description: {role.get('roleDescription')}")

# Add users to a role
print("\nAdding users to role...")
result = client.roles.patch(
    org_id=org_id,
    role_id=role_id,
    users=[
        {"operation": "add", "id": "01a8c996-4297-426e-8e23-9034b267a423"},
        {"operation": "add", "id": "02b9d007-5308-537f-9f34-a145c378b534"}
    ]
)
print("User assignment results:")
for user_result in result.get('results', []):
    if user_result.get('type') == 'user':
        print(f"  - User {user_result.get('id')}: {user_result.get('status')}")

# Add groups to a role
print("\nAdding groups to role...")
result = client.roles.patch(
    org_id=org_id,
    role_id=role_id,
    groups=[
        {"operation": "add", "id": "03c1e007-5408-648g-af45-b256d489c645"}
    ]
)
print("Group assignment results:")
for group_result in result.get('results', []):
    if group_result.get('type') == 'group':
        print(f"  - Group {group_result.get('id')}: {group_result.get('status')}")

# Add both users and groups to a role
print("\nAdding users and groups to role...")
result = client.roles.patch(
    org_id=org_id,
    role_id=role_id,
    users=[
        {"operation": "add", "id": "01a8c996-4297-426e-8e23-9034b267a423"}
    ],
    groups=[
        {"operation": "add", "id": "03c1e007-5408-648g-af45-b256d489c645"}
    ]
)
print("Assignment results:")
for item_result in result.get('results', []):
    print(f"  - {item_result.get('type')} {item_result.get('id')}: {item_result.get('status')}")

# Remove users from a role
print("\nRemoving users from role...")
result = client.roles.patch(
    org_id=org_id,
    role_id=role_id,
    users=[
        {"operation": "remove", "id": "02b9d007-5308-537f-9f34-a145c378b534"}
    ]
)
print("User removal results:")
for user_result in result.get('results', []):
    if user_result.get('type') == 'user':
        print(f"  - User {user_result.get('id')}: {user_result.get('status')}")
        if user_result.get('errorDescription'):
            print(f"    Error: {user_result.get('errorDescription')}")

# Remove groups from a role
print("\nRemoving groups from role...")
result = client.roles.patch(
    org_id=org_id,
    role_id=role_id,
    groups=[
        {"operation": "remove", "id": "04d2f118-6519-759h-bg56-c367e59ad756"}
    ]
)
print("Group removal results:")
for group_result in result.get('results', []):
    if group_result.get('type') == 'group':
        print(f"  - Group {group_result.get('id')}: {group_result.get('status')}")
        if group_result.get('errorDescription'):
            print(f"    Error: {group_result.get('errorDescription')}")

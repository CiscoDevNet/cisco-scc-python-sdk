# Copyright (c) 2026 Cisco Systems, Inc. and its affiliates
# SPDX-License-Identifier: Apache-2.0

"""
Example usage of Users resource API
"""

from scc_sdk import Client

# Initialize the client
client = Client(access_token="your_access_token_here")

# Example organization ID
org_id = "550e8400-e29b-41d4-a716-446655440000"

# List all users
print("Listing all users...")
users = client.users.list(org_id=org_id)
print(f"Found {len(users.get('users', []))} users")

# List users by status
print("\nListing active users...")
active_users = client.users.list(org_id=org_id, status="ACTIVE")
print(f"Found {len(active_users.get('users', []))} active users")

# List users by group
print("\nListing users in a specific group...")
group_id = "e980e881-b61f-11f0-a9b4-06fbd2118f4e"
group_users = client.users.list(org_id=org_id, group_id=group_id)
print(f"Found {len(group_users.get('users', []))} users in group")

# Get a specific user
print("\nGetting user details...")
user_id = "00u2k67hy1xf3mRxG0h8"
user = client.users.get(org_id=org_id, user_id=user_id)
print(f"User: {user.get('fullName')} ({user.get('email')})")

# Update a user
print("\nUpdating user...")
updated_user = client.users.update(
    org_id=org_id,
    user_id=user_id,
    first_name="John",
    last_name="Doe"
)
print(f"Updated user: {updated_user.get('fullName')}")

# Disable a user
print("\nDisabling user...")
result = client.users.patch(
    org_id=org_id,
    user_id=user_id,
    operation="disable"
)
print(f"Disable operation result: {result}")

# Enable a user
print("\nEnabling user...")
result = client.users.patch(
    org_id=org_id,
    user_id=user_id,
    operation="enable"
)
print(f"Enable operation result: {result}")

# Resend email invite
print("\nResending email invite...")
result = client.users.patch(
    org_id=org_id,
    user_id=user_id,
    operation="resend_email_invite"
)
print(f"Resend invite result: {result}")

# Reset password
print("\nResetting password...")
result = client.users.patch(
    org_id=org_id,
    user_id=user_id,
    operation="reset_password"
)
print(f"Reset password result: {result}")

# Reset MFA
print("\nResetting MFA...")
result = client.users.patch(
    org_id=org_id,
    user_id=user_id,
    operation="reset_mfa"
)
print(f"Reset MFA result: {result}")

# Get user's groups
print("\nGetting user's groups...")
user_groups = client.users.get_groups(org_id=org_id, user_id=user_id)
print(f"User belongs to {len(user_groups.get('groups', []))} groups:")
for group in user_groups.get('groups', []):
    print(f"  - {group.get('name')} ({group.get('type')})")

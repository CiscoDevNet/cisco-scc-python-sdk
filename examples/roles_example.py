# Copyright (c) 2026 Cisco Systems, Inc. and its affiliates
# SPDX-License-Identifier: Apache-2.0

"""
Example usage of Roles resource API
"""

from scc_sdk import Client, SCCError


def main():
    """Demonstrate Roles API usage."""
    client = Client(access_token="your_access_token_here")
    org_id = "550e8400-e29b-41d4-a716-446655440000"

    try:
        print("Listing all roles...")
        roles = client.roles.list(org_id=org_id)
        print(f"Found {len(roles.get('roles', []))} roles")

        print("\nListing custom roles...")
        custom_roles = client.roles.list(org_id=org_id, type="CUSTOM")
        print(f"Found {len(custom_roles.get('roles', []))} custom roles")

        print("\nListing static roles...")
        static_roles = client.roles.list(org_id=org_id, type="STATIC")
        print(f"Found {len(static_roles.get('roles', []))} static roles")

        print("\nListing roles assigned to a user...")
        user_roles = client.roles.list(org_id=org_id, user="00u2k67hy1xf3mRxG0h8")
        print(f"Found {len(user_roles.get('roles', []))} roles for the user")

        role_id = "01a8c996-4297-426e-8e23-9034b267a423"
        print("\nGetting role details...")
        role = client.roles.get(org_id=org_id, role_id=role_id)
        print(f"Role: {role.get('displayName')}")
        print(f"Type: {role.get('type')}")
        print(f"Description: {role.get('description')}")
        for product in role.get("products", []):
            print(f"Product: {product.get('name')}")

        print("\nAdding users to role...")
        result = client.roles.patch(
            org_id=org_id,
            role_id=role_id,
            users=[
                {"operation": "add", "id": "abc@xyz.com"},
                {"operation": "add", "id": "jane.doe@example.com"}
            ]
        )
        print("User assignment results:")
        for user_result in result.get("results", []):
            if user_result.get("type") == "user":
                print(f"  - User {user_result.get('id')}: {user_result.get('status')}")

        print("\nAdding groups to role...")
        result = client.roles.patch(
            org_id=org_id,
            role_id=role_id,
            groups=[{"operation": "add", "id": "03c1e007-5408-648g-af45-b256d489c645"}]
        )
        print("Group assignment results:")
        for group_result in result.get("results", []):
            if group_result.get("type") == "group":
                print(f"  - Group {group_result.get('id')}: {group_result.get('status')}")

        print("\nRemoving users from role...")
        result = client.roles.patch(
            org_id=org_id,
            role_id=role_id,
            users=[{"operation": "remove", "id": "jane.doe@example.com"}]
        )
        print("User removal results:")
        for user_result in result.get("results", []):
            if user_result.get("type") == "user":
                print(f"  - User {user_result.get('id')}: {user_result.get('status')}")
                if user_result.get("errorDescription"):
                    print(f"    Error: {user_result.get('errorDescription')}")

    except SCCError as exc:
        print(f"Error: {exc}")
    finally:
        client.close()


if __name__ == "__main__":
    main()

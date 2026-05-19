# Copyright (c) 2026 Cisco Systems, Inc. and its affiliates
# SPDX-License-Identifier: Apache-2.0

"""List all roles in a manager organization."""

from scc_sdk import Client, SCCError

ACCESS_TOKEN = "YOUR_ACCESS_TOKEN"
MANAGER_ORG_ID = "YOUR_ORG_ID"


def main():
    client = Client(access_token=ACCESS_TOKEN)

    try:
        roles_result = client.roles.list(org_id=MANAGER_ORG_ID)
        all_roles = roles_result.get("roles", [])
        print(f"Found {len(all_roles)} roles in org {MANAGER_ORG_ID}:\n")

        for role in all_roles:
            products = role.get("products", [])
            product_names = ", ".join(p.get("name", "") for p in products)
            print(f"  - {product_names} | {role.get('displayName')}")
            print(f"    ID: {role.get('id')}, Type: {role.get('type')}")
    except SCCError as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()

# Copyright (c) 2026 Cisco Systems, Inc. and its affiliates
# SPDX-License-Identifier: Apache-2.0

"""
Subscriptions API usage examples
"""

from scc_sdk import Client, SCCError


def main():
    """Demonstrate Subscriptions API usage."""
    
    # Initialize client with access token
    access_token = "your_access_token_here"
    org_id = "your_org_id_here"
    
    client = Client(access_token=access_token)
    
    try:
        print("=" * 70)
        print("Subscriptions API Examples")
        print("=" * 70)
        
        # Example 1: List all subscriptions for an organization
        print(f"\n1. Listing subscriptions for organization {org_id}...")
        result = client.subscriptions.list(org_id=org_id)
        subscriptions = result.get("subscriptions", [])
        print(f"   Found {len(subscriptions)} subscriptions")
        for sub in subscriptions:
            print(f"   - {sub.get('name')} (ID: {sub.get('id')})")
            products = sub.get("products", [])
            for product in products[:2]:
                print(f"     • {product.get('name')} - {product.get('status')}")
        
        # Example 2: Get a specific subscription
        if subscriptions:
            subscription_id = subscriptions[0].get("id")
            print(f"\n2. Getting subscription details for {subscription_id}...")
            subscription = client.subscriptions.get(
                org_id=org_id,
                subscription_id=subscription_id
            )
            print(f"   Name: {subscription.get('name')}")
            print(f"   Created: {subscription.get('created')}")
            print(f"   Products: {len(subscription.get('products', []))}")
        
        # Example 3: Read claim code details
        print("\n3. Reading claim code details...")
        claim_code = "XXXX-XXXX-XXXX-XXXX"  # Replace with actual claim code
        try:
            claim_info = client.subscriptions.read_claim_code(
                org_id=org_id,
                claim_code=claim_code
            )
            print(f"   Subscription Name: {claim_info.get('name')}")
            print(f"   Products: {len(claim_info.get('products', []))}")
        except SCCError as e:
            print(f"   Error reading claim code: {e}")
        
        # Example 4: Create a subscription (commented out)
        # print("\n4. Creating a subscription...")
        # new_subscription = client.subscriptions.create(
        #     org_id=org_id,
        #     claim_code="PHJZ-DWMF-ZBYH-FYMB",
        #     products=[
        #         {
        #             "id": "da7d78a9-2db0-4fbc-a4bd-0565cd05a349",
        #             "useExistingTenant": False,
        #             "regionCode": "NAM",
        #             "regionDescription": "North America"
        #         }
        #     ]
        # )
        # print(f"   Created: {new_subscription.get('name')}")
        
        # Example 5: Update subscription (activate product) - commented out
        # print("\n5. Activating a product in subscription...")
        # updated_sub = client.subscriptions.update(
        #     org_id=org_id,
        #     subscription_id=subscription_id,
        #     product_id="product-uuid",
        #     status=True,
        #     region_code="NAM",
        #     initial_admin="admin@example.com"
        # )
        # print(f"   Updated subscription: {updated_sub.get('name')}")
        
        # Example 6: Patch subscription entitlements (commented out)
        # print("\n6. Updating subscription entitlements...")
        # patched_sub = client.subscriptions.patch(
        #     org_id=org_id,
        #     subscription_id=subscription_id,
        #     entitlements=[
        #         {"id": "E3S-AIDEF-ADV", "quantity": 10},
        #         {"id": "CPT-SEC-ADV", "quantity": 50}
        #     ],
        #     use_existing_tenants_for_products=[
        #         "8a9f43fa-f8f5-4aac-8d0b-380cf6656255"
        #     ]
        # )
        # print(f"   Patched subscription: {patched_sub.get('name')}")
        
    except SCCError as e:
        print(f"\nError: {e}")
    
    finally:
        client.close()
        print("\n" + "=" * 70)


if __name__ == "__main__":
    main()

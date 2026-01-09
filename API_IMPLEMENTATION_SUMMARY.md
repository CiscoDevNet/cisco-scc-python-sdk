# SCC Python SDK - API Implementation Summary

## Overview
This document summarizes the implementation of missing APIs from the Cisco Security Cloud Control (SCC) OpenAPI Specification.

## Changes Made

### 1. New Resource Files Created

#### `/scc_sdk/resources/users.py`
Implements all Users endpoints from the OAS:
- **GET** `/organizations/{orgId}/users` - List users with optional filters (group_id, status)
- **GET** `/organizations/{orgId}/users/{userId}` - Get user details
- **PUT** `/organizations/{orgId}/users/{userId}` - Update user (firstName, lastName)
- **PATCH** `/organizations/{orgId}/users` - Perform user operations (enable, disable, resend_email_invite, reset_password, reset_mfa)
- **GET** `/organizations/{orgId}/users/{userId}/groups` - List user's groups

#### `/scc_sdk/resources/roles.py`
Implements all Roles endpoints from the OAS:
- **GET** `/organizations/{orgId}/roles` - List roles with optional type filter
- **GET** `/organizations/{orgId}/roles/{roleId}` - Get role details
- **PATCH** `/organizations/{orgId}/roles/{roleId}` - Update role assignments (add/remove users and groups)

### 2. Updated Existing Resource Files

#### `/scc_sdk/resources/groups.py`
- **Changed endpoint path** from `/organizations/{orgId}/groups` to `/organizations/{orgId}/adminGroups` to match OAS
- **Updated** `applies_to` parameter values to match OAS (all, manager, selected_managed instead of ALL_MANAGED, SOME_MANAGED, NONE)
- **Added new methods:**
  - `patch()` - Add/remove users and managed organizations from groups
  - `get_managed_organizations()` - Get managed organizations for shared groups
  - `get_assigned_roles()` - Get roles assigned to a group
  - `get_users()` - Get users in a group
- **Removed** `remove_shared_group()` method (not in OAS)

#### `/scc_sdk/resources/subscriptions.py`
- **Fixed** `patch()` method parameter from `skus` to `entitlements` to match OAS
- **Updated** parameter structure to use `entitlements` array with `id` and `quantity` fields

### 3. Client Registration

#### `/scc_sdk/client.py`
- Added imports for `UsersResource` and `RolesResource`
- Registered new resources in the client:
  - `self.users = UsersResource(self)`
  - `self.roles = RolesResource(self)`

#### `/scc_sdk/resources/__init__.py`
- Added exports for `UsersResource` and `RolesResource`

### 4. Example Files

Created comprehensive example files demonstrating usage:
- `/examples/users_example.py` - Complete Users API examples
- `/examples/roles_example.py` - Complete Roles API examples
- Updated `/examples/groups_example.py` - Reflects new Admin Groups endpoints

## API Coverage Summary

### ✅ Organizations
- List, Get, Create, Update - All implemented

### ✅ Subscriptions
- List, Get, Create, Update, Patch, Read Claim Code - All implemented

### ✅ Admin Groups
- List, Get, Create, Update, Delete, Patch - All implemented
- Get Managed Organizations, Get Assigned Roles, Get Users - All implemented

### ✅ Users (NEW)
- List, Get, Update, Patch - All implemented
- Get User Groups - Implemented

### ✅ Roles (NEW)
- List, Get, Patch - All implemented

### ✅ Refresh Token
- Create Token - Already implemented in `/scc_sdk/resources/tokens.py`

## Usage Examples

### Users Resource
```python
from scc_sdk import Client

client = Client(access_token="your_token")

# List all users
users = client.users.list(org_id="org-uuid")

# List active users only
active_users = client.users.list(org_id="org-uuid", status="ACTIVE")

# Get user details
user = client.users.get(org_id="org-uuid", user_id="user-uuid")

# Update user
updated_user = client.users.update(
    org_id="org-uuid",
    user_id="user-uuid",
    first_name="John",
    last_name="Doe"
)

# Disable user
result = client.users.patch(
    org_id="org-uuid",
    user_id="user-uuid",
    operation="disable"
)

# Get user's groups
groups = client.users.get_groups(org_id="org-uuid", user_id="user-uuid")
```

### Roles Resource
```python
# List all roles
roles = client.roles.list(org_id="org-uuid")

# List custom roles only
custom_roles = client.roles.list(org_id="org-uuid", type="CUSTOM")

# Get role details
role = client.roles.get(org_id="org-uuid", role_id="role-uuid")

# Add users and groups to role
result = client.roles.patch(
    org_id="org-uuid",
    role_id="role-uuid",
    users=[{"operation": "add", "id": "user-uuid"}],
    groups=[{"operation": "add", "id": "group-uuid"}]
)

# Remove users from role
result = client.roles.patch(
    org_id="org-uuid",
    role_id="role-uuid",
    users=[{"operation": "remove", "id": "user-uuid"}]
)
```

### Admin Groups Resource (Updated)
```python
# Patch group membership
result = client.groups.patch(
    org_id="org-uuid",
    group_id="group-uuid",
    users=[
        {"operation": "add", "id": "user@example.com"},
        {"operation": "remove", "id": "olduser@example.com"}
    ],
    managed_orgs=[
        {"operation": "add", "id": "managed-org-id"}
    ]
)

# Get managed organizations for shared group
managed_orgs = client.groups.get_managed_organizations(
    org_id="org-uuid",
    group_id="group-uuid"
)

# Get assigned roles for group
roles = client.groups.get_assigned_roles(
    org_id="org-uuid",
    group_id="group-uuid"
)

# Get users in group
users = client.groups.get_users(
    org_id="org-uuid",
    group_id="group-uuid"
)
```

### Subscriptions Resource (Updated)
```python
# Patch subscription with entitlements
result = client.subscriptions.patch(
    org_id="org-uuid",
    subscription_id="sub-uuid",
    entitlements=[
        {"id": "E3S-AIDEF-ADV", "quantity": 10}
    ],
    use_existing_tenants=["tenant-uuid"]
)
```

## Breaking Changes

### Admin Groups
- **Endpoint path changed**: `/organizations/{orgId}/groups` → `/organizations/{orgId}/adminGroups`
- **Parameter value change**: `applies_to` now uses lowercase values (all, manager, selected_managed)
- **Method removed**: `remove_shared_group()` - not present in OAS

### Subscriptions
- **Parameter name changed**: `skus` → `entitlements` in `patch()` method
- **Structure changed**: Entitlements now use `id` instead of `name` and include `quantity`

## Testing Recommendations

1. Test all new Users endpoints with various status filters
2. Test all new Roles endpoints with different role types (CUSTOM, BUNDLED, STATIC)
3. Test updated Admin Groups endpoints, especially the new `patch()` method
4. Test updated Subscriptions `patch()` method with the new entitlements structure
5. Verify backward compatibility issues with Groups endpoints due to path change

## Dependencies

No new dependencies were added. All implementations use the existing:
- `requests` for HTTP operations
- Built-in `typing` for type hints

## Files Modified/Created

**Created:**
- `scc_sdk/resources/users.py`
- `scc_sdk/resources/roles.py`
- `examples/users_example.py`
- `examples/roles_example.py`

**Modified:**
- `scc_sdk/resources/groups.py`
- `scc_sdk/resources/subscriptions.py`
- `scc_sdk/client.py`
- `scc_sdk/resources/__init__.py`
- `examples/groups_example.py`

## Compliance

All implementations follow:
- The exact OAS endpoint paths and parameter names
- Consistent coding style with existing SDK code
- Type hints for all parameters and return values
- Comprehensive docstrings with examples
- Error handling using existing exception classes

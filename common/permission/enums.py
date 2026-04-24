from django.conf import settings
from enum import Enum
from django.db.models import QuerySet
from django.contrib.auth.models import Permission


class BasePermissionEnum(Enum):
    @property
    def codename(self):
        return self.value.split(".")[1]



class AccountPermissions(BasePermissionEnum):
    MANAGE_USERS = "account.manage_users"
    MANAGE_STAFF = "account.manage_staff"
    IMPERSONATE_USER = "account.impersonate_user"


class AppPermission(BasePermissionEnum):
    MANAGE_APPS = "app.manage_apps"
    MANAGE_OBSERVABILITY = "app.manage_observability"

PERMISSIONS_ENUMS = [
    AccountPermissions,
    AppPermission,
 
]


def get_permissions_codename():
    permissions_values = [
        enum.codename
        for permission_enum in PERMISSIONS_ENUMS
        for enum in permission_enum
    ]
    return permissions_values 

def split_permission_codename(permissions):
    return [permission.split(".")[1] for permission in permissions]

def get_permissions_from_codenames(
    permission_codenames: list[str],
    database_connection_name: str = settings.DATABASE_CONNECTION_DEFAULT_NAME,
) -> QuerySet:
    return (
        Permission.objects.using(database_connection_name)
        .filter(codename__in=permission_codenames)
        .prefetch_related("content_type")
        .order_by("codename")
    )


def get_permissions(
    permissions=None,
    database_connection_name: str = settings.DATABASE_CONNECTION_DEFAULT_NAME,
):
    if permissions is None:
        codenames = get_permissions_codename()
    else:
        codenames = split_permission_codename(permissions)
    return get_permissions_from_codenames(codenames, database_connection_name)


class AccountPermissions(BasePermissionEnum):
    MANAGE_USERS = "account.manage_users"
    MANAGE_STAFF = "account.manage_staff"
    IMPERSONATE_USER = "account.impersonate_user"
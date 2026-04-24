from .models import Address,User
from django.db import transaction
from django.core.exceptions import ValidationError

#---------------------------------
# Address services
#-------------------------------

@transaction.atomic
def create_address(*, user, data):
    address = Address(user=user, **data)
    address.full_clean()
    address.save()
    return address


@transaction.atomic
def update_address(*, instance: Address, data) -> Address:
    for attr, value in data.items():
        setattr(instance, attr, value)

    instance.full_clean()
    instance.save()

    return instance


@transaction.atomic
def delete_address(*, instance: Address):
    instance.delete()



#---------------------------------
# User services
#-------------------------------

@transaction.atomic
def create_user(*, email, password, **extra_fields):
    user = User(
        email=email.lower(),
        **extra_fields
    )

    user.set_password(password)
    user.full_clean()   
    user.save()

    return user


@transaction.atomic
def update_user(*, user: User, data: dict) -> User:
    for attr, value in data.items():
        setattr(user, attr, value)

    user.full_clean()
    user.save()

    return user


@transaction.atomic
def set_default_addresses(*, user: User, shipping=None, billing=None):
    if shipping:
        user.default_shipping_address = shipping

    if billing:
        user.default_billing_address = billing

    user.full_clean()
    user.save()
    return user
from .models import Address, User


# ==================== Address selectors ====================

def get_user_addresses(*, user):
    return Address.objects.filter(user=user)


def get_user_address_by_id(*, user, address_id):
    return Address.objects.filter(user=user, id=address_id).first()



# ==================== User selectors ====================


def get_user(*, user_id: int):
    return User.objects.filter(id=user_id).first()


def get_users():
    return User.objects.all()


def get_user_by_email(*, email: str):
    return User.objects.filter(email=email).first()
from rest_framework import serializers
from  .models import Address, User


from rest_framework_simplejwt.tokens import RefreshToken, TokenError
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

# ==================== Address Serializers ====================

class AddressSerializer(serializers.ModelSerializer):
    """Serializer for Address model"""
    class Meta:
        model = Address
        fields = [
            'id', 'first_name', 'last_name', 'street_address_1', 
            'street_address_2', 'city', 'postal_code', 'country', 
            'phone', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate_phone(self, value):
        if value and not value.startswith("+"):
            raise serializers.ValidationError("Phone must include country code")
        return value

    def validate(self, data):
        """Validate address data"""
        if not data.get('street_address_1'):
            raise serializers.ValidationError({"street_address_1": "Street address is required"})
        if not data.get('city'):
            raise serializers.ValidationError({"city": "City is required"})
        if not data.get('country'):
            raise serializers.ValidationError({"country": "Country is required"})
        return data
    
    def create(self, validated_data):
        """Create address with user association if available"""
        user = self.context.get('request').user if self.context.get('request') else None
        if user and user.is_authenticated:
            validated_data['user'] = user
        return super().create(validated_data)







# ==================== User Serializers ====================

class AddressBriefSerializer(serializers.ModelSerializer):
    """Brief address serializer for nested display"""
    class Meta:
        model = Address
        fields = [
            'id', 'street_address_1', 'city', 'country', 
            'postal_code', 'phone'
        ]
class UserDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for single user (full data)"""
    full_name = serializers.SerializerMethodField()
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    default_shipping_address = AddressBriefSerializer(read_only=True)
    default_billing_address = AddressBriefSerializer(read_only=True)
    addresses = AddressBriefSerializer(many=True, read_only=True, source='address_set')

    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'last_name', 'full_name',
            'role', 'role_display', 'is_active', 'is_staff', 'is_superuser',
            'default_shipping_address', 'default_billing_address', 'addresses',
            'avatar',  'number_of_orders',
            'phone_number'
        ]
        read_only_fields = [
            'id',  'number_of_orders'
        ]
    
    def get_full_name(self, obj):
        return obj.get_full_name()
    

# class UserMeSerializer(UserDetailSerializer):
#     """Serializer for /me endpoint - includes sensitive data"""
#     effective_permissions = serializers.SerializerMethodField()
#     device_sessions_count = serializers.SerializerMethodField()
    
#     class Meta(UserDetailSerializer.Meta):
#         fields = UserDetailSerializer.Meta.fields + [
#             'effective_permissions', 'device_sessions_count',
#             'jwt_token_key', 'last_password_reset_request'
#         ]
    
#     def get_effective_permissions(self, obj):
#         if obj.is_superuser:
#             return ['*']
#         return list(obj.effective_permissions.values_list('codename', flat=True))
    
#     def get_device_sessions_count(self, obj):
#         return obj.device_sessions.filter(is_active=True).count()


class UserCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new users"""
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['id', 'email', 
                  'password', 'first_name', 'last_name',
                  'phone_number','role'
                  ]
        read_only_fields = ['id']

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("User with this email already exists.")
        return value.lower()

    



class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "role",
            "avatar",
            "default_shipping_address",
            "default_billing_address",
        ]
        read_only_fields = ["id"]

    def validate_email(self, value):
        if "@" not in value:
            raise serializers.ValidationError("Invalid email format")
        return value
    

# ==================== JWT Authentication Serializers ====================

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Custom JWT token serializer with additional claims"""

    def validate(self, attrs):
        data = super().validate(attrs)
        
        # Add custom claims
        data['user_id'] = str(self.user.id)
        data['email'] = self.user.email
        data['role'] = self.user.role
        data['full_name'] = self.user.get_full_name()
        data['is_staff'] = self.user.is_staff
        data['permissions'] = self.get_user_permissions()
        
        # Update last login
        # self.user.last_login = timezone.now()
        # self.user.save(update_fields=['last_login'])
        
        return data
    
    def get_user_permissions(self):
        """Get user permissions for JWT claim"""
        if self.user.is_superuser:
            return ['*']
        return list(self.user.effective_permissions.values_list('codename', flat=True))
    
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        
        # Add custom claims
        token['email'] = user.email
        token['role'] = user.role
        token['user_id'] = str(user.id)
        token['full_name'] = user.get_full_name()
 
        return token
    
class LogoutSerializer(serializers.Serializer):
        refresh = serializers.CharField()

        def validate(self, attrs):
            self.token = attrs["refresh"]
            return attrs

        def save(self, **kwargs):
            try:
                token = RefreshToken(self.token)
                token.blacklist()
            except Exception:
                raise serializers.ValidationError("Invalid or expired token")
from rest_framework import viewsets, permissions,mixins,status
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework.response import Response
from rest_framework.exceptions import NotFound
from rest_framework.decorators import action
from rest_framework.views import APIView

# Local imports

from .models import Address
from .serializers import AddressSerializer, CustomTokenObtainPairSerializer, LogoutSerializer, UserSerializer
from .models import User
from .services import create_address, create_user, update_address, delete_address, update_user
from .selectors import get_user_addresses, get_user_address_by_id

from .serializers import (
    UserCreateSerializer,
    UserDetailSerializer,
   
)

#==================== Address ViewSet ====================

class AddressViewSet(viewsets.ModelViewSet):
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return get_user_addresses(user=self.request.user)

    def perform_create(self, serializer):
        address = create_address(
            user=self.request.user,
            data=serializer.validated_data
        )
        serializer.instance = address 
 

    def perform_update(self, serializer):
        instance = self.get_object()
        address = update_address(
            instance=instance,
            data=serializer.validated_data
        )
        serializer.instance = address

    def perform_destroy(self, instance):
        delete_address(instance=instance)

    def get_object(self):
        obj = get_user_address_by_id(
            user=self.request.user,
            address_id=self.kwargs["pk"]
        )
        if not obj:
            raise NotFound("Address not found")
        return obj
    

#==================== User ViewSet ====================


class UserViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
): 
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # user can only see themselves (safe design)
        return User.objects.filter(id=self.request.user.id)
    
    def get_serializer_class(self):
        if self.action == "create":
            return UserCreateSerializer
        elif self.action == "me":
            return UserDetailSerializer
        elif self.action in ["retrieve", "list"]:
            return UserSerializer
      
        return UserDetailSerializer
    
    def get_permissions(self):
        permission_map = {
            "create": [permissions.AllowAny],
            "me": [permissions.IsAuthenticated],
            "update": [permissions.IsAuthenticated],
            "partial_update": [permissions.IsAuthenticated],
            "retrieve": [permissions.IsAuthenticated],
            "list": [permissions.IsAuthenticated],
        }
        return [perm() for perm in permission_map.get(self.action, [permissions.IsAuthenticated])]
    
    def perform_create(self, serializer):
        user = create_user(**serializer.validated_data)
        serializer.instance = user


    def perform_update(self, serializer):
        user = update_user(
            user=self.get_object(),
            data=serializer.validated_data
        )
        serializer.instance = user

    @action(detail=False, methods=["get"])
    def me(self, request):
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)


#==================== Auth Views ====================

class LoginView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

class RefreshView(TokenRefreshView):
    pass
class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {"detail": "Successfully logged out"},
            status=status.HTTP_204_NO_CONTENT
        )
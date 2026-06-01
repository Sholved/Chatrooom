from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed     
from django.contrib.auth.models import User
from .utils.jwt import verify_jwt_token


class JWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return None
        if not auth_header.startswith("Bearer "):
            raise AuthenticationFailed("Invalid token header")
        try:
            token = auth_header.split(" ",1)[1]
        except IndexError:
            raise AuthenticationFailed("Invalid Authorization header format")
        user_id = verify_jwt_token(token)
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            raise AuthenticationFailed("User not found")
        return (user, token)
    
import jwt
from django.conf import settings
from rest_framework.exceptions import AuthenticationFailed

def verify_jwt_token(token: str):
    try:
        payload = jwt.decode(token,
                             settings.SECRET_KEY,
                             algorithms=["HS256"],
                             options={"reequire": ["exp", "user_id"]})
    except jwt.ExpiredSignatureError:
        raise AuthenticationFailed("Token has expired")
    except jwt.InvalidTokenError:
        raise AuthenticationFailed("Invalid token")
    user_id = payload.get("user_id")
    if not user_id:
        raise AuthenticationFailed("Invalid token")
    return user_id
from urllib.parse import parse_qs
from channels.middleware import BaseMiddleware
from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser
from django.contrib.auth import get_user_model
from .utils.jwt import verify_jwt_token

class JWTAuthMiddleware(BaseMiddleware):
    async def __call__(self, scope, receive, send):
        query_string = scope['query_string'].decode()
        query_params = parse_qs(query_string)
        token = query_params.get('token')
        if not token:
            scope['user'] = AnonymousUser()
            return await super().__call__(scope, receive, send)
        token = token[0]
        try:
            user_id = verify_jwt_token(token)
            user = await self.get_user(user_id)
        except Exception:
            user = AnonymousUser()
        scope['user'] = user
        return await super().__call__(scope, receive, send)
    
    @database_sync_to_async
    def get_user(self,user_id):
        User = get_user_model()
        try:
            return User.objects.get(id=user_id)
        except User.DoesNotExist:
            return AnonymousUser()    
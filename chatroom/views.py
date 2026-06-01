from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .models import Room, Message, Reaction
from .serializers import RegisterSerializer, RoomSerializer, MessageSerializer 



class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    
    
class RoomListCreateView(generics.ListCreateAPIView):
    queryset = Room.objects.all()
    serializer_class= RoomSerializer
    permission_classes = [IsAuthenticated]
    
class RoomMessagesView(generics.ListAPIView):
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        room_id = self.kwargs['room_id']
        return Message.objects.filter(room_id=room_id).order_by('createdat')
    
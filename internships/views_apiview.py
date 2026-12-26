"""Explicit APIView version for the Lab 06 comparison with generic views."""
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import InternshipRequest
from .serializers import LegacyRequestSerializer, legacy_profile


class InternshipRequestListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        requests = InternshipRequest.objects.all()
        if not request.user.is_staff:
            requests = requests.filter(student__user=request.user)
        serializer = LegacyRequestSerializer(requests, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = LegacyRequestSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(student=legacy_profile(request.user))
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

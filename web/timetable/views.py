from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Cours
from .permissions import IsTeacherOrAdmin
from .serializers import CoursSerializer


class TimetableView(APIView):
    """GET ?filiere=GI&niveau=L1 — emploi du temps de la semaine."""

    permission_classes = [IsTeacherOrAdmin]

    def get(self, request):
        filiere = request.query_params.get("filiere")
        niveau = request.query_params.get("niveau", "")
        qs = Cours.objects.select_related("filiere", "enseignant")
        if filiere:
            qs = qs.filter(filiere__code__iexact=filiere)
        if niveau:
            qs = qs.filter(niveau__iexact=niveau)
        # Par défaut : l'emploi du temps de l'étudiant connecté
        if not filiere and request.user.filiere:
            qs = qs.filter(filiere=request.user.filiere, niveau=request.user.niveau)
        return Response(CoursSerializer(qs, many=True).data)

    def post(self, request):
        serializer = CoursSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class CoursDetailView(APIView):
    permission_classes = [IsTeacherOrAdmin]

    def get(self, request, pk):
        return Response(CoursSerializer(Cours.objects.get(pk=pk)).data)

    def patch(self, request, pk):
        cours = Cours.objects.get(pk=pk)
        serializer = CoursSerializer(cours, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        Cours.objects.get(pk=pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

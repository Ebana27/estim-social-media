from django.contrib.auth import get_user_model
from rest_framework import serializers

from accounts.models import Filiere
from accounts.serializers import FiliereSerializer, UserSerializer

from .models import Cours

User = get_user_model()


class CoursSerializer(serializers.ModelSerializer):
    filiere = FiliereSerializer(read_only=True)
    filiere_id = serializers.PrimaryKeyRelatedField(
        source="filiere", queryset=Filiere.objects.all(), write_only=True,
    )
    enseignant = UserSerializer(read_only=True)
    enseignant_id = serializers.PrimaryKeyRelatedField(
        source="enseignant", queryset=User.objects.all(),
        write_only=True, required=False, allow_null=True,
    )

    class Meta:
        model = Cours
        fields = ["id", "filiere", "filiere_id", "niveau", "matiere",
                  "enseignant", "enseignant_id", "jour", "heure_debut", "heure_fin", "salle"]
        read_only_fields = ["id", "filiere", "enseignant"]

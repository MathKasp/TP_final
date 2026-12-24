from django.db import models  # noqa: F401
from django.conf import settings  # noqa: F401

# Partie A : les modèles Idee et Vote

class Idee(models.Model):
    titre = models.CharField(max_length=120)
    description = models.TextField()
    auteur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="idees"
    )
    creee_le = models.DateTimeField(auto_now_add=True)
    
    # STATUT_CHOICES = [
    #     ("proposee", "Proposée"),
    #     ("retenue", "Retenue"),
    #     ("ecartee", "Écartée"),
    # ]
    class Statut(models.TextChoices):
        PROPOSEE = "proposee", "Proposée"
        RETENUE = "retenue", "Retenue"
        ECARTEE = "ecartee", "Écartée"
        
    statut = models.CharField(
        choices=Statut.choices, default=Statut.PROPOSEE,
    )
    
    class Meta:
        permissions = [
            ("moderer_idee", "Peut modérer les idées"),
        ]
        
    def __str__(self):
        return self.titre
        
class Vote(models.Model):
    idee = models.ForeignKey(Idee, on_delete=models.CASCADE, related_name="votes")
    votant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="votes")
    
    class Meta:
        unique_together = ("idee", "votant")

    
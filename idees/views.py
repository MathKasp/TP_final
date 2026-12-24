import logging
from django.shortcuts import render, redirect
from django.db.models import Count
from django.http import Http404
from django import forms
from django.core.exceptions import ValidationError
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST

from .models import Idee

logger = logging.getLogger("idees")

class IdeeForm(forms.ModelForm):
    class Meta:
        model = Idee
        fields = ("titre", "description")

    def clean_titre(self):
        titre = self.cleaned_data["titre"].strip()
        if len(titre) < 5:
            raise ValidationError("Le titre doit faire au moins 5 caractères.")
        return titre

def liste(request):
    idees = (
        Idee.objects.exclude(statut=Idee.Statut.ECARTEE)
        .select_related("auteur")
        .annotate(nombre_votes=Count("votes"))
        .order_by("-nombre_votes", "-creee_le")
    )
    return render(request, "idees/liste.html", {"idees": idees})

def detail(request, pk):
    try:
        idee = Idee.objects.select_related("auteur").annotate(
            nombre_votes=Count("votes")
        ).get(pk=pk)
    except Idee.DoesNotExist as erreur:
        raise Http404("Cette idée n'existe pas.") from erreur
    return render(request, "idees/detail.html", {"idee": idee}) 

@login_required
def proposer(request):
    form = IdeeForm(request.POST)
    if form.is_valid():
        idee = form.save(commit=False)
        idee.auteur = request.user
        idee.save()
        messages.success(request, "Votre idée a bien été proposée.")
        return redirect("idees:detail", pk=idee.pk)
    return render(request, "idees/formulaire.html", {"form": form})

@login_required
@require_POST
def voter(request, pk):
    try:
        idee = Idee.objects.get(pk=pk)
    except Idee.DoesNotExist as erreur:
        raise Http404("Cette idée n'existe pas.") from erreur

    if idee.auteur == request.user:
        return render(request, "idees/detail.html", {"idee": idee}, status=403)

    if idee.votes.filter(votant=request.user).exists():
        messages.error(request, "Vous avez déjà voté pour cette idée.")
        return redirect("idees:detail", pk=idee.pk)

    idee.votes.create(votant=request.user)
    messages.success(request, "Votre vote a bien été pris en compte.")
    return redirect("idees:detail", pk=idee.pk)

def statut(request, pk):
    try:
        idee = Idee.objects.get(pk=pk)
    except Idee.DoesNotExist as erreur:
        raise Http404("Cette idée n'existe pas.") from erreur

    if not request.user.has_perm("idees.moderer_idee"):
        return render(request, "idees/detail.html", {"idee": idee}, status=403)

    if request.method == "POST":
        statut = request.POST.get("statut")
        
        if statut not in (Idee.Statut.RETENUE, Idee.Statut.ECARTEE): # Idee.Statut.PROPOSEE
            return render(request, "idees/moderation.html", {"idee": idee, "error": "Statut invalide."}, status=400)
        
        idee.statut = statut
        idee.save()
        messages.success(request, "Le statut de l'idée a été mis à jour.")
        logger.info( "Le modérateur %s a changé le statut de l'idée %s en %s.", request.user.get_username(), idee.pk, statut,)
        return redirect("idees:detail", pk=idee.pk)
    
    return render(request, "idees/moderation.html", {"idee": idee}, status = 405)

def moderation(request):
    if not request.user.has_perm("idees.moderer_idee"):
        return render(request, "idees/liste.html", {"error": "Vous n'avez pas la permission de modérer les idées."}, status=403)

    idees = (
        Idee.objects.filter(statut__in=[Idee.Statut.PROPOSEE])
        .select_related("auteur")
    )
    return render(request, "idees/moderation.html", {"idees": idees})
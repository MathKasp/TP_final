from django.shortcuts import render, redirect
from django.db.models import Count
from django.http import Http404
from django import forms
from django.core.exceptions import ValidationError
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import Idee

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
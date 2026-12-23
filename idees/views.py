from django.shortcuts import error, render
from django.db.models import Count
from django.http import Http404

from .models import Idee

def liste(request):
    idees = (
        Idee.objects.exclude(statut=Idee.Statut.ecartee)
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
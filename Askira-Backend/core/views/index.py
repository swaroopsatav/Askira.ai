from django.http import HttpResponse

def index(request):
    """
    Simple index view for the core app.
    """
    return HttpResponse("Welcome to the Askira API")

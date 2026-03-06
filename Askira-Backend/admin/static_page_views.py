from django.shortcuts import render, get_object_or_404
from django.http import Http404
from .models import StaticPage

def static_page_view(request, slug):
    """
    View to render a static page based on its slug.
    If the page is not published, it will only be visible to staff users.
    """
    page = get_object_or_404(StaticPage, slug=slug)
    
    # Check if the page is published or if the user is staff
    if not page.is_published and not request.user.is_staff:
        raise Http404("Page not found")
    
    context = {
        'page': page,
        'title': page.title,
        'content': page.content,
    }
    
    return render(request, 'admin/static_page.html', context)

def static_page_list(request):
    """
    View to list all published static pages.
    Staff users can see all pages, including unpublished ones.
    """
    if request.user.is_staff:
        pages = StaticPage.objects.all()
    else:
        pages = StaticPage.objects.filter(is_published=True)
    
    context = {
        'pages': pages,
    }
    
    return render(request, 'admin/static_page_list.html', context)
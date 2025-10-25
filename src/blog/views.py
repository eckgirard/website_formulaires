
from datetime import datetime
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.views import View
from django.views.generic import TemplateView, ListView, DetailView, CreateView

from website.forms import SignupForm
from blog.forms import BlogPostForm
from blog.models import BlogPost


class HomeView(TemplateView):
    template_name = "index.html"
    title = "Default"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = self.title
        return context

class BlogIndexView(ListView):
    # model = BlogPost
    queryset = BlogPost.objects.filter(published=False)
    template_name = "blog/index.html"
    context_object_name = "posts"

class BlogPostDetailView(DetailView):
    model = BlogPost
    template_name = "blog/DetailView.html"
    context_object_name = "post"

class BlogPostCreateView(CreateView):
    model = BlogPost
    template_name = "blog/create_post.html"
    # fields = ["title", "date", "published", "author", "category", "description"]
    form_class = BlogPostForm
    success_url = reverse_lazy("blog-index")


    def form_valid(self, form):
        if self.request.user.is_authenticated:
            form.instance.author = self.request.user

        form.instance.published = True

        return super().form_valid(form)


def home(request):
    return render(request,"index.html", {"title": "MON SUPER SITE"})


def signup(request):
    if request.method== "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            print(form.cleaned_data)
            return HttpResponse("Merci de vous être inscrit au site.")
    else:
        form = SignupForm()

    return render(request, "accounts/signup.html", {"form": form})

def blog_posts(request):
    posts = BlogPost.objects.all()
    return render(request, "blog/index.html", context={"posts": posts})

def blog_post(request):
    if request.method == "POST":
        form = BlogPostForm(request.POST)
        if form.is_valid():
            # blog_post = form.save(commit=False)
            # blog_post.published = True
            # blog_post.save()
        # Pour sauvegarder directement sans passer par le "commit"
            form.save()
        return HttpResponseRedirect(request.path)

    else:
        init_values ={}
        if request.user.is_authenticated:    # Pour vérifier si un utilisateur est connecté au site
            init_values["author"] = request.user
        init_values["date"] = datetime.today()
        form = BlogPostForm(initial=init_values)

    return render(request, "blog/post.html", {"form":form})

def blog_post_create(request):
    if  request.method == "POST":
        form = BlogPostForm(request.POST)
        if form.is_valid():
            form.instance.published = True
            if request.user.is_authenticated:
                form.instance.author = request.user
            form.instance.published = True
            form.save()
            return redirect("blog-index")  # adapte au nom de ta route

    else:
        init_values = {"date": datetime.today()}
        if request.user.is_authenticated:
            init_values["author"] = request.user
        form = BlogPostForm(initial=init_values)

    return render(request, "blog/post.html", {"form": form})

def blog_post_detail(request, slug):
    post = get_object_or_404(BlogPost, slug=slug, published=False)
    return render(request, "blog/detail.html", {"post": post})


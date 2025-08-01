from django.shortcuts import render,get_object_or_404,redirect
from . import models
from . import forms
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.decorators import login_required
# Create your views here.
def post_list(request):
    categoryQ = request.GET.get('category', None)
    tagQ = request.GET.get('tag', None)

    if categoryQ:
        posts = models.Post.objects.filter(category__name=categoryQ)
    elif tagQ:
        posts = models.Post.objects.filter(tag__name=tagQ)
    else:
        posts = models.Post.objects.all()
    categories = models.Category.objects.all()
    tags = models.Tag.objects.all()
    return render(request, 'blog/post_list.html', {'posts' : posts, 'categories' : categories,'tags' : tags})

def post_details(request, id):
    post = get_object_or_404(models.Post, id=id)

    categories = models.Category.objects.all()
    tags = models.Tag.objects.all()
    return render(request, 'blog/post_details.html', {'post' : post, 'categories' : categories,'tags' : tags})

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('post_list')
    else:
        form = UserCreationForm()

    return render(request, 'registration/signup.html', {'form' : form})

@login_required
def post_create(request):
    if request.method == 'POST':
        form = forms.PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect('post_list')
    else:
        form = forms.PostForm()
    
    return render(request, 'blog/post_create.html', {'form' : form})

@login_required
def post_update(request,id):
    post = get_object_or_404(models.Post, id=id)
    if request.user != post.author:
        messages.error(request, "You don't have permission to edit the post.")
        return redirect('post_details', id=post.id)
    elif request.method == 'POST':
        form = forms.PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "Your post edited.")
            return redirect('post_list')
    else:
        form = forms.PostForm(instance=post)
    
    return render(request, 'blog/post_create.html', {'form' : form})


@login_required
def post_delete(request,id):
    post = get_object_or_404(models.Post, id=id)
    if request.user != post.author:
        messages.error(request, "You don't have permission to delete the post.")
        return redirect('post_details', id=post.id)
    post.delete()
    messages.success(request, "Your post deleted.")
    return redirect('post_list')

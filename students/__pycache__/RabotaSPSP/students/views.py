import random
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from .models import Student, Group, Club, Profile
from .forms import StudentForm, RegisterForm, ProfileForm


def hello(request):
    return HttpResponse("""
    <html>
    <head>
    <style>
      * { margin:0; padding:0; box-sizing:border-box; }
      body {
        min-height:100vh; display:flex; align-items:center; justify-content:center;
        background: #020817; overflow:hidden; font-family: 'Segoe UI', sans-serif;
      }
      .stars {
        position:fixed; inset:0;
        background: radial-gradient(ellipse at 20% 50%, rgba(120,80,255,0.15) 0%, transparent 60%),
                    radial-gradient(ellipse at 80% 20%, rgba(0,200,255,0.1) 0%, transparent 50%),
                    #020817;
      }
      .star {
        position:absolute; border-radius:50%;
        background:white; animation: twinkle 3s infinite;
      }
      @keyframes twinkle {
        0%,100% { opacity:0.2; transform:scale(1); }
        50% { opacity:1; transform:scale(1.3); }
      }
      .content { position:relative; text-align:center; padding:2rem; }
      h1 {
        font-size:3rem; font-weight:900; color:white;
        background: linear-gradient(90deg, #60a5fa, #a78bfa, #34d399);
        -webkit-background-clip:text; -webkit-text-fill-color:transparent;
        margin-bottom:1.5rem; line-height:1.2;
      }
      a {
        display:inline-block; padding:.75rem 2rem;
        background: linear-gradient(135deg, #3b82f6, #8b5cf6);
        color:white; text-decoration:none; border-radius:50px;
        font-weight:600; transition:transform .2s, box-shadow .2s;
        box-shadow: 0 0 30px rgba(139,92,246,0.4);
      }
      a:hover { transform:translateY(-3px); box-shadow:0 0 50px rgba(139,92,246,0.6); }
    </style>
    </head>
    <body>
      <div class="stars" id="stars"></div>
      <div class="content">
        <h1>Добро пожаловать<br>на сайт колледжа!</h1>
        <a href="/students/">Перейти к студентам →</a>
      </div>
      <script>
        const s = document.getElementById('stars');
        for (let i = 0; i < 120; i++) {
          const star = document.createElement('div');
          const size = Math.random() * 3 + 1;
          star.className = 'star';
          star.style.cssText = `width:${size}px;height:${size}px;top:${Math.random()*100}%;
            left:${Math.random()*100}%;animation-delay:${Math.random()*4}s;
            animation-duration:${2+Math.random()*3}s`;
          s.appendChild(star);
        }
      </script>
    </body></html>
    """)


def get_or_create_profile(user):
    profile, _ = Profile.objects.get_or_create(user=user)
    return profile


@login_required
def student_list(request):
    students = Student.objects.select_related("group").prefetch_related("clubs").all()
    return render(request, "students/index.html", {"students": students})


@login_required
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    return render(request, "students/detail.html", {"student": student})


@login_required
def add_student(request):
    if request.method == "POST":
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("student_list")
    else:
        form = StudentForm()
    return render(request, "students/add_student.html", {"form": form, "title": "Добавить студента"})


@login_required
def edit_student(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == "POST":
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            return redirect("student_list")
    else:
        form = StudentForm(instance=student)
    return render(request, "students/add_student.html", {"form": form, "title": "Редактировать студента", "edit": True})


@login_required
def delete_student(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == "POST":
        student.delete()
        return redirect("student_list")
    return render(request, "students/confirm_delete.html", {"student": student})


@login_required
def group_list(request):
    groups = Group.objects.prefetch_related("students").all()
    return render(request, "students/groups.html", {"groups": groups})


@login_required
def club_list(request):
    clubs = Club.objects.prefetch_related("students").all()
    return render(request, "students/clubs.html", {"clubs": clubs})


@login_required
def profile_edit(request):
    profile = get_or_create_profile(request.user)

    # Generate new CAPTCHA question if not in session
    if 'captcha_a' not in request.session:
        a = random.randint(1, 20)
        b = random.randint(1, 20)
        request.session['captcha_a'] = a
        request.session['captcha_b'] = b

    captcha_a = request.session['captcha_a']
    captcha_b = request.session['captcha_b']
    captcha_question = f"{captcha_a} + {captcha_b}"

    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES)
        if form.is_valid():
            # Verify CAPTCHA
            answer = form.cleaned_data.get('captcha_answer')
            correct = captcha_a + captcha_b
            if answer != correct:
                # Regenerate captcha
                a = random.randint(1, 20)
                b = random.randint(1, 20)
                request.session['captcha_a'] = a
                request.session['captcha_b'] = b
                return JsonResponse({'success': False, 'error': 'captcha', 'message': 'Неверный ответ на капчу! Попробуйте снова.'})

            # Save changes
            user = request.user
            new_username = form.cleaned_data.get('username')
            if new_username and new_username != user.username:
                if User.objects.filter(username=new_username).exclude(pk=user.pk).exists():
                    return JsonResponse({'success': False, 'error': 'username', 'message': 'Это имя пользователя уже занято!'})
                user.username = new_username

            user.email = form.cleaned_data.get('email', '') or ''
            new_password = form.cleaned_data.get('new_password')
            if new_password:
                user.set_password(new_password)
            user.save()

            profile.display_name = form.cleaned_data.get('display_name', '')
            if 'avatar' in request.FILES:
                profile.avatar = request.FILES['avatar']
            profile.save()

            # Regenerate captcha for next time
            del request.session['captcha_a']
            del request.session['captcha_b']

            avatar_url = profile.get_avatar_url() or ''
            return JsonResponse({
                'success': True,
                'message': 'Профиль успешно обновлён!',
                'username': user.username,
                'display_name': profile.display_name or user.username,
                'avatar_url': avatar_url,
            })
        else:
            errors = []
            for field, errs in form.errors.items():
                errors.append(errs[0])
            return JsonResponse({'success': False, 'error': 'form', 'message': ' '.join(errors)})

    # GET — return captcha question as JSON
    return JsonResponse({'captcha_question': captcha_question})


@login_required
def get_captcha(request):
    a = random.randint(1, 20)
    b = random.randint(1, 20)
    request.session['captcha_a'] = a
    request.session['captcha_b'] = b
    return JsonResponse({'question': f"{a} + {b} = ?"})


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            User.objects.create_user(
                username=form.cleaned_data["username"],
                email=form.cleaned_data["email"],
                password=form.cleaned_data["password"]
            )
            return redirect("login")
    else:
        form = RegisterForm()
    return render(request, "students/register.html", {"form": form})

from django.shortcuts import render, redirect, get_object_or_404
from .forms import ProfileForm, EducationForm, ExperienceForm, SkillForm
from .models import Profile, Education, Experience, Skill, Other
from django.contrib.auth.decorators import login_required
from django.template.loader import render_to_string
from weasyprint import HTML
from django.http import HttpResponse
from datetime import datetime
from docx import Document
from django.contrib.auth.models import User
from docx.shared import Pt, Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

# OPTIONAL: custom verification check
def user_verified(user):
    return user.is_authenticated and user.is_active  # modify if you have is_verified field

@login_required
def dashboard(request):
    profile = Profile.objects.filter(user=request.user).first()
    education = Education.objects.filter(user=request.user)
    experience = Experience.objects.filter(user=request.user)
    skills = Skill.objects.filter(user=request.user)
    others = Other.objects.filter(user=request.user)

    # Example: dynamic title
    other_title = "Additional Information"

    return render(request, 'dashboard.html', {
        'profile': profile,
        'education': education,
        'experience': experience,
        'skills': skills,
        'others': others,
        'other_title': other_title,
    })

# ---------------- PROFILE ---------------- #

@login_required
def create_profile(request):
    profile = Profile.objects.filter(user=request.user).first()

    if profile:
        return redirect('resume:edit_profile')

    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES)  # ✅ FIXED
        if form.is_valid():
            obj = form.save(commit=False)
            obj.user = request.user
            obj.save()
            return redirect('resume:dashboard')
        else:
            print(form.errors)  # 🔍 DEBUG
    else:
        form = ProfileForm()

    return render(request, 'form.html', {'form': form})


@login_required
def edit_profile(request):
    profile = Profile.objects.filter(user=request.user).first()

    if not profile:
        return redirect('resume:create_profile')

    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)  # ✅ FIXED
        if form.is_valid():
            form.save()
            return redirect('resume:dashboard')
    else:
        form = ProfileForm(instance=profile)

    return render(request, 'form.html', {'form': form})


# ---------------- EDUCATION ---------------- #

@login_required
def add_education(request):
    if request.method == "POST":
        form = EducationForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.user = request.user
            obj.save()
            return redirect('resume:dashboard')
    else:
        form = EducationForm()

    return render(request, 'form.html', {'form': form})


@login_required
def edit_education(request, id):
    edu = get_object_or_404(Education, id=id, user=request.user)

    if request.method == "POST":
        form = EducationForm(request.POST, instance=edu)
        if form.is_valid():
            form.save()
            return redirect('resume:dashboard')
    else:
        form = EducationForm(instance=edu)

    return render(request, 'form.html', {'form': form})


@login_required
def delete_education(request, id):
    edu = get_object_or_404(Education, id=id, user=request.user)
    edu.delete()
    return redirect('resume:dashboard')


# ---------------- EXPERIENCE ---------------- #

@login_required
def add_experience(request):
    if request.method == "POST":
        form = ExperienceForm(request.POST, request.FILES)  # ✅ FIXED
        if form.is_valid():
            obj = form.save(commit=False)
            obj.user = request.user
            obj.save()
            return redirect('resume:dashboard')
        else:
            print(form.errors)  # 🔍 DEBUG (very important)
    else:
        form = ExperienceForm()

    return render(request, 'form.html', {'form': form})

@login_required
def edit_experience(request, id):
    exp = get_object_or_404(Experience, id=id, user=request.user)

    if request.method == "POST":
        form = ExperienceForm(request.POST, instance=exp)
        if form.is_valid():
            form.save()
            return redirect('resume:dashboard')
    else:
        form = ExperienceForm(instance=exp)

    return render(request, 'form.html', {'form': form})


@login_required
def delete_experience(request, id):
    exp = get_object_or_404(Experience, id=id, user=request.user)
    exp.delete()
    return redirect('resume:dashboard')


# ---------------- SKILL ---------------- #

@login_required
def add_skill(request):
    if request.method == "POST":
        form = SkillForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.user = request.user
            obj.save()
            return redirect('resume:dashboard')
    else:
        form = SkillForm()

    return render(request, 'form.html', {'form': form})


@login_required
def edit_skill(request, id):
    sk = Skill.objects.get(id=id, user=request.user)  # ✅ FIXED

    if request.method == "POST":
        form = SkillForm(request.POST, instance=sk)
        if form.is_valid():
            form.save()
            return redirect('resume:dashboard')
    else:
        form = SkillForm(instance=sk)

    return render(request, 'form.html', {'form': form})


@login_required
def delete_skill(request, id):
    sk = get_object_or_404(Skill, id=id, user=request.user)
    sk.delete()
    return redirect('resume:dashboard')

from .models import Other
from .forms import OtherForm

@login_required
def add_other(request):
    if request.method == "POST":
        form = OtherForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.user = request.user
            obj.save()
            return redirect('resume:dashboard')
    else:
        form = OtherForm()

    return render(request, 'form.html', {'form': form})


from django.shortcuts import get_object_or_404

@login_required
def edit_other(request, id):
    obj = get_object_or_404(Other, id=id, user=request.user)

    if request.method == "POST":
        form = OtherForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            return redirect('resume:dashboard')
    else:
        form = OtherForm(instance=obj)

    return render(request, 'form.html', {'form': form})


@login_required
def delete_other(request, id):
    obj = get_object_or_404(Other, id=id, user=request.user)
    obj.delete()
    return redirect('resume:dashboard')

@login_required
def download_europass_final_spacing(request):
    profile = Profile.objects.filter(user=request.user).first()
    education_list = Education.objects.filter(user=request.user)
    experience_list = Experience.objects.filter(user=request.user)
    others = Other.objects.filter(user=request.user)

    doc = Document()

    # ---------------- NAME ---------------- #
    username = request.user.get_full_name() or request.user.username
    heading = doc.add_paragraph(username)
    heading.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    heading.runs[0].bold = True
    heading.runs[0].font.size = Pt(20)

    def add_section_header(title):
        doc.add_paragraph('\n')
        p = doc.add_paragraph(title)
        p.runs[0].bold = True
        p.runs[0].font.size = Pt(14)

    def add_table_row(table, label, value):
        row = table.add_row().cells
        row[0].text = label
        row[0].paragraphs[0].runs[0].bold = True
        row[1].text = value

    # ---------------- PERSONAL INFORMATION ---------------- #
    if profile:
        add_section_header("PERSONAL INFORMATION")
        info_table = doc.add_table(rows=0, cols=2)
        info_table.style = 'Table Grid'
        info_table.autofit = True
        info_table.columns[0].width = Inches(1.8)
        info_table.columns[1].width = Inches(4)

        add_table_row(info_table, "Address", profile.address)
        add_table_row(info_table, "Phone", profile.phone)
        add_table_row(info_table, "Email", profile.email)
        add_table_row(info_table, "Website", profile.website)
        add_table_row(info_table, "LinkedIn", profile.linkedin)
        add_table_row(info_table, "GitHub", profile.github)
        add_table_row(info_table, "Profile Summary", profile.summary)
        doc.add_paragraph('')  # spacing after table

    # ---------------- WORK EXPERIENCE ---------------- #
    add_section_header("WORK EXPERIENCE")
    for exp in experience_list:
        table = doc.add_table(rows=0, cols=2)
        table.style = 'Table Grid'
        table.autofit = True
        table.columns[0].width = Inches(1.8)
        table.columns[1].width = Inches(4)

        add_table_row(table, "Position", exp.position or '')
        add_table_row(table, "Employer", exp.company or '')
        start = exp.start_date.strftime('%m/%Y') if exp.start_date else ''
        end = exp.end_date.strftime('%m/%Y') if exp.end_date else 'Present'
        add_table_row(table, "Period", f"{start} – {end}")
        if exp.description:
            add_table_row(table, "Description", exp.description)
        doc.add_paragraph('')  # spacing between experiences

    if not experience_list.exists():
        doc.add_paragraph("No work experience added.")

    # ---------------- EDUCATION ---------------- #
    add_section_header("EDUCATION AND TRAINING")
    for edu in education_list:
        table = doc.add_table(rows=0, cols=2)
        table.style = 'Table Grid'
        table.autofit = True
        table.columns[0].width = Inches(1.8)
        table.columns[1].width = Inches(4)

        add_table_row(table, "Degree / Qualification", edu.degree or '')
        add_table_row(table, "Institution", edu.institution or '')
        start = f"{edu.start_year}/01" if edu.start_year else ''
        end = f"{edu.end_year}/12" if edu.end_year else 'Present'
        add_table_row(table, "Period", f"{start} – {end}")
        if getattr(edu, 'description', None):
            add_table_row(table, "Description", edu.description)
        doc.add_paragraph('')  # spacing between education entries

    # ---------------- SKILLS BY CATEGORY ---------------- #
    add_section_header("PERSONAL SKILLS")
    skill_categories = {
        "Communication skills": getattr(profile, 'communication_skills', ''),
        "Organisational / managerial skills": getattr(profile, 'managerial_skills', ''),
        "Job-related skills": getattr(profile, 'job_skills', ''),
        "Digital skills": getattr(profile, 'digital_skills', ''),
        "Other skills": getattr(profile, 'other_skills', ''),
    }

    for category, skills in skill_categories.items():
        if skills:
            cat_para = doc.add_paragraph(category)
            cat_para.runs[0].bold = True
            for skill in skills.split(','):
                doc.add_paragraph(f"• {skill.strip()}", style='List Number')
            doc.add_paragraph('')  # spacing between skill categories

    # ---------------- LANGUAGES ---------------- #
    add_section_header("LANGUAGES")
    if getattr(profile, 'mother_tongue', None) or getattr(profile, 'other_languages', None):
        lang_table = doc.add_table(rows=0, cols=2)
        lang_table.style = 'Table Grid'
        lang_table.autofit = True
        lang_table.columns[0].width = Inches(1.8)
        lang_table.columns[1].width = Inches(4)

        if getattr(profile, 'mother_tongue', None):
            add_table_row(lang_table, "Mother Tongue", profile.mother_tongue)

        if getattr(profile, 'other_languages', None):
            for lang in profile.other_languages.split(','):
                add_table_row(lang_table, "Language", lang.strip())
        doc.add_paragraph('')
    else:
        doc.add_paragraph("No language information added.")

    # ---------------- DRIVING LICENCE / CERTIFICATIONS ---------------- #
    add_section_header("DRIVING LICENCE / CERTIFICATIONS")
    if getattr(profile, 'driving_licence', None):
        doc.add_paragraph(profile.driving_licence)
    if getattr(profile, 'certifications', None):
        for cert in profile.certifications.split(','):
            doc.add_paragraph(f"• {cert.strip()}", style='List Bullet')
    else:
        doc.add_paragraph("No additional certifications added.")
    doc.add_paragraph('')  # spacing

    # ---------------- ADDITIONAL INFORMATION ---------------- #
    if others.exists():
        add_section_header("ADDITIONAL INFORMATION")
        for other in others:
            doc.add_paragraph(f"{other.title}: {other.name}")
            if other.description:
                doc.add_paragraph(other.description)
            doc.add_paragraph('')  # spacing between additional info

    # ---------------- FILE GENERATION ---------------- #
    username_clean = username.replace(' ', '_').lower()
    today = datetime.today().strftime("%d_%m_%Y")
    filename = f"{username_clean}_europass_ready_cv_{today}.docx"

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    )
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    doc.save(response)
    return response

@login_required
def download_europass_pdf(request):
    profile = Profile.objects.filter(user=request.user).first()
    education_list = Education.objects.filter(user=request.user)
    experience_list = Experience.objects.filter(user=request.user)
    others = Other.objects.filter(user=request.user)

    # ------------------ Skills ------------------
    skill_categories_raw = {
        "Communication skills": getattr(profile, 'communication_skills', ''),
        "Organisational / managerial skills": getattr(profile, 'managerial_skills', ''),
        "Job-related skills": getattr(profile, 'job_skills', ''),
        "Digital skills": getattr(profile, 'digital_skills', ''),
        "Other skills": getattr(profile, 'other_skills', ''),
    }

    skill_categories = {}
    for category, skills in skill_categories_raw.items():
        skill_list = [s.strip() for s in skills.split(',') if s.strip()]
        if skill_list:
            skill_categories[category] = skill_list

    # ------------------ Languages ------------------
    if profile:
        profile.other_languages_list = [
            l.strip() for l in getattr(profile, 'other_languages', '').split(',') if l.strip()
        ]
        profile.certifications_list = [
            c.strip() for c in getattr(profile, 'certifications', '').split(',') if c.strip()
        ]

    # ------------------ Render HTML ------------------
    html_string = render(request, 'dashboard_europass_pdf.html', {
        'username': request.user.get_full_name() or request.user.username,
        'profile': profile,
        'education_list': education_list,
        'experience_list': experience_list,
        'others': others,
        'skill_categories': skill_categories,
    }).content.decode('utf-8')

    # ------------------ Generate PDF ------------------
    pdf_file = HTML(string=html_string, base_url=request.build_absolute_uri('/')).write_pdf(stylesheets=[])

    # ------------------ Filename ------------------
    username_clean = (request.user.get_full_name() or request.user.username).replace(' ', '_').lower()
    filename = f"{username_clean}_europass_cv.pdf"

    response = HttpResponse(pdf_file, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response

@login_required
def download_pdf(request):
    profile = Profile.objects.filter(user=request.user).first()
    education = Education.objects.filter(user=request.user)
    experience = Experience.objects.filter(user=request.user)
    skills = Skill.objects.filter(user=request.user)
    others = Other.objects.filter(user=request.user)

    html_string = render_to_string('dashboard_pdf.html', {
        'profile': profile,
        'education': education,
        'experience': experience,
        'skills': skills,
        'others': others,
    })

    pdf = HTML(string=html_string, base_url=request.build_absolute_uri('/')).write_pdf()
    username = request.user.get_full_name() or request.user.username
    username = username.replace(' ', '_').lower()
    today = datetime.today().strftime("%d_%m_%Y")
    filename = f"{username}_cv_{today}.pdf"

    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response

@login_required
def download_docx(request):
    profile = Profile.objects.filter(user=request.user).first()
    education = Education.objects.filter(user=request.user)
    experience = Experience.objects.filter(user=request.user)
    skills = Skill.objects.filter(user=request.user)
    others = Other.objects.filter(user=request.user)

    doc = Document()

    # USER NAME
    username = request.user.get_full_name() or request.user.username
    doc.add_heading(username, 0)

    # PROFILE SECTION
    if profile:
        doc.add_heading('Profile', level=1)

        if profile.headline:
            doc.add_paragraph(f"Headline: {profile.headline}")

        if profile.address:
            doc.add_paragraph(f"Address: {profile.address}")

        if profile.phone:
            doc.add_paragraph(f"Phone: {profile.phone}")

        if profile.email:
            doc.add_paragraph(f"Email: {profile.email}")

        if profile.website:
            doc.add_paragraph(f"Website: {profile.website}")

        if profile.linkedin:
            doc.add_paragraph(f"LinkedIn: {profile.linkedin}")

        if profile.github:
            doc.add_paragraph(f"GitHub: {profile.github}")

        if profile.summary:
            doc.add_paragraph("\nSummary:")
            doc.add_paragraph(profile.summary)

    # EDUCATION
    doc.add_heading('Education', level=1)
    if education.exists():
        for edu in education:
            doc.add_paragraph(f"{edu.degree} - {edu.institution}")
            doc.add_paragraph(f"{edu.start_year} - {edu.end_year}")
    else:
        doc.add_paragraph("No education added.")

    # EXPERIENCE
    doc.add_heading('Experience', level=1)
    if experience.exists():
        for exp in experience:
            doc.add_paragraph(f"{exp.position} at {exp.company}")
    else:
        doc.add_paragraph("No experience added.")

    # SKILLS
    doc.add_heading('Skills', level=1)
    if skills.exists():
        for skill in skills:
            doc.add_paragraph(f"• {skill.name}")
    else:
        doc.add_paragraph("No skills added.")

    # OTHER SECTIONS
    for other in others:
        doc.add_heading(other.title, level=1)
        doc.add_paragraph(f"{other.name} - {other.description}")

    # FILE NAME
    username_clean = username.replace(' ', '_').lower()
    today = datetime.today().strftime("%d_%m_%Y")
    filename = f"{username_clean}_cv_{today}.docx"

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    )
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    doc.save(response)
    return response

@login_required
def profile_view(request, user_id):
    user_obj = get_object_or_404(User, id=user_id)

    profile = Profile.objects.filter(user=user_obj).first()
    education = Education.objects.filter(user=user_obj)
    experience = Experience.objects.filter(user=user_obj)
    skills = Skill.objects.filter(user=user_obj)
    others = Other.objects.filter(user=user_obj)

    return render(request, 'profile.html', {
        'profile_user': user_obj,
        'profile': profile,
        'education': education,
        'experience': experience,
        'skills': skills,
        'others': others,
    })

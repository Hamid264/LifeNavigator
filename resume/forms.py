from django import forms
from .models import Profile, Education, Experience, Skill, Other

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = [
            'phone',
            'address',
            'summary',
            'image',
            'headline',
            'email',
            'website',
            'linkedin',
            'github'
        ]


class EducationForm(forms.ModelForm):
    class Meta:
        model = Education
        fields = '__all__'
        exclude = ['user']


class ExperienceForm(forms.ModelForm):
    class Meta:
        model = Experience
        fields = '__all__'
        exclude = ['user']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }


class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = '__all__'
        exclude = ['user']

class OtherForm(forms.ModelForm):
    class Meta:
        model = Other
        fields = ['title', 'name', 'description']
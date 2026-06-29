from django import forms
from django.contrib.auth.models import User
from .models import Project, Task
 
 
class ProjectForm(forms.ModelForm):
    members = forms.ModelMultipleChoiceField(
        queryset=User.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        help_text='Select team members for this project'
    )
 
    class Meta:
        model = Project
        fields = ['name', 'description', 'members']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }
 
 
class TaskForm(forms.ModelForm):
    due_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'})
    )
 
    class Meta:
        model = Task
        fields = ['title', 'description', 'assigned_to', 'status', 'priority', 'due_date']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }
 
    def __init__(self, project=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if project:
            # Only show project members in assigned_to dropdown
            members = list(project.members.all())
            members.append(project.created_by)
            self.fields['assigned_to'].queryset = User.objects.filter(
                id__in=[m.id for m in members]
            )
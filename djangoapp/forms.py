from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Student, Document, FoodCategory, FoodItem, Feedback
from .models import Document
from .models import FoodCategory
from .models import FoodItem

class SignupForm(UserCreationForm):
    email = forms.EmailField()
    student_id = forms.CharField(
        max_length=20,
        label="College Student ID"
    )
    class Meta:
        model = User
        fields = ['username','email','student_id','password1','password2']


    
    def clean_student_id(self):
        student_id = self.cleaned_data['student_id']

        if Student.objects.filter(student_id=student_id).exists():
            raise forms.ValidationError("This Student ID is already registered.")

        return student_id


class DocumentForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ['title','uploaded_file']

    def clean_uploaded_file(self):
        uploaded_file = self.cleaned_data.get('uploaded_file')

        if uploaded_file:
            allowed_extensions = ['.pdf','.docx','.txt']
            extension = uploaded_file.name.lower().rsplit('.',1)

            if len(extension) != 2 or '.' + extension[-1] not in allowed_extensions:
                raise forms.ValidationError('Only PDF, DOCX and TXT files are alloewd.')

            if uploaded_file.size > 2 * 1024 * 1024:
                raise forms.ValidationError('File Size must not exceed 2 MB.')

        return uploaded_file



class FoodCategoryForm(forms.ModelForm):

    class Meta:
        model = FoodCategory
        fields = ['name', 'description']

        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Enter category name'
            }),
            'description': forms.Textarea(attrs={
                'placeholder': 'Enter category description',
                'rows': 3
            }),
        }


class FoodItemForm(forms.ModelForm):

    class Meta:
        model = FoodItem

        fields = [
            'category',
            'name',
            'price',
            'description',
            'is_available'
        ]

        widgets = {
            'category': forms.Select(),
            'name': forms.TextInput(attrs={
                'placeholder': 'Enter food name'
            }),
            'price': forms.NumberInput(attrs={
                'placeholder': 'Enter price',
                'step': '0.01',
                'min': '0.01'
            }),
            'description': forms.Textarea(attrs={
                'placeholder': 'Enter food description',
                'rows': 3
            }),
            'is_available': forms.CheckboxInput()
        }

    def clean_price(self):
        price = self.cleaned_data['price']

        if price <= 0:
            raise forms.ValidationError(
                "Price must be greater than zero."
            )

        return price




class FeedbackForm(forms.ModelForm):

    class Meta:
        model = Feedback
        fields = ['rating', 'comments']

        widgets = {
            'rating': forms.Select(
                choices=[
                    (1, '1 - Poor'),
                    (2, '2 - Fair'),
                    (3, '3 - Good'),
                    (4, '4 - Very Good'),
                    (5, '5 - Excellent'),
                ]
            ),
            'comments': forms.Textarea(attrs={
                'placeholder': 'Share your experience...',
                'rows': 4
            }),
        }
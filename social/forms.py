from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError
from .models import Post, Profile


class SignUpForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. alex_chen',
            'class': 'form-input',
            'autocomplete': 'username',
        }),
        help_text="Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only."
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': 'you@example.com',
            'class': 'form-input',
            'autocomplete': 'email',
        }),
        help_text="Required. We will never share your email."
    )
    password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Create a strong password',
            'class': 'form-input',
            'autocomplete': 'new-password',
        }),
        help_text="Minimum 8 characters with letters and numbers."
    )
    confirm_password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Repeat your password',
            'class': 'form-input',
            'autocomplete': 'new-password',
        })
    )

    def clean_username(self):
        username = self.cleaned_data.get('username', '').strip()
        if not username:
            raise ValidationError("Username is required.")
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError("This username is already taken. Please choose another.")
        # Disallow 'edit' as username to prevent collision with /profile/edit/
        if username.lower() in ['edit', 'admin', 'login', 'logout', 'signup', 'create', 'feed', 'explore']:
            raise ValidationError("This username is reserved. Please pick a different one.")
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if not email:
            raise ValidationError("Email address is required.")
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("An account with this email address already exists.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        username = cleaned_data.get('username')
        email = cleaned_data.get('email')

        if password and confirm_password:
            if password != confirm_password:
                self.add_error('confirm_password', "Passwords do not match.")
            else:
                try:
                    temp_user = User(username=username, email=email)
                    validate_password(password, user=temp_user)
                except ValidationError as error:
                    self.add_error('password', error)

        return cleaned_data

    def save(self):
        username = self.cleaned_data['username']
        email = self.cleaned_data['email']
        password = self.cleaned_data['password']
        user = User.objects.create_user(username=username, email=email, password=password)
        return user


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'placeholder': 'Username',
            'class': 'form-input',
            'autocomplete': 'username',
            'autofocus': True,
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Password',
            'class': 'form-input',
            'autocomplete': 'current-password',
        })
    )


class PostForm(forms.ModelForm):
    caption = forms.CharField(
        required=True,
        widget=forms.Textarea(attrs={
            'rows': 4,
            'placeholder': "Share a story, insight, or announcement...",
            'class': 'form-textarea',
        })
    )
    image = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-file-input',
            'accept': 'image/*',
            'id': 'post-image-input',
        })
    )

    class Meta:
        model = Post
        fields = ['caption', 'image']

    def clean_caption(self):
        caption = self.cleaned_data.get('caption', '').strip()
        if not caption:
            raise ValidationError("Post caption cannot be empty.")
        return caption

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image:
            # 10MB limit
            max_size = 10 * 1024 * 1024
            if image.size > max_size:
                raise ValidationError("Image file size must be less than 10MB.")
        return image


class ProfileForm(forms.ModelForm):
    bio = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'rows': 3,
            'placeholder': 'Write a brief bio about yourself...',
            'class': 'form-textarea',
        })
    )
    profile_image = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-file-input',
            'accept': 'image/*',
            'id': 'profile-image-input',
        })
    )

    class Meta:
        model = Profile
        fields = ['bio', 'profile_image']

    def clean_profile_image(self):
        image = self.cleaned_data.get('profile_image')
        if image and hasattr(image, 'size'):
            max_size = 5 * 1024 * 1024  # 5MB for avatar
            if image.size > max_size:
                raise ValidationError("Profile image size must be less than 5MB.")
        return image

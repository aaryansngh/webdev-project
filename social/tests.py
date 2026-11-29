import io
import shutil
from PIL import Image

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.conf import settings
from .models import Post, Profile


def create_test_image():
    """Generate a small valid in-memory image for upload testing."""
    file = io.BytesIO()
    image = Image.new('RGB', (100, 100), color=(73, 109, 137))
    image.save(file, 'jpeg')
    file.seek(0)
    return SimpleUploadedFile(
        'test_upload.jpg',
        file.read(),
        content_type='image/jpeg'
    )


class ConnectlyCompleteWorkflowTests(TestCase):
    def setUp(self):
        self.client = Client()
        # Create primary test user
        self.user = User.objects.create_user(
            username='sarah_connor',
            email='sarah@example.com',
            password='Password123!'
        )
        # Create second test user for cross-user interaction tests
        self.user2 = User.objects.create_user(
            username='john_doe',
            email='john@example.com',
            password='Password456!'
        )

    def tearDown(self):
        # Clean up any test media uploaded during tests
        test_media = settings.MEDIA_ROOT / 'posts' / 'test_upload.jpg'
        if test_media.exists():
            test_media.unlink()

    # 1. Homepage opens without login
    def test_01_homepage_opens_without_login(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Your world. Your people. Your space.')
        self.assertTemplateUsed(response, 'social/home.html')
        self.assertTemplateUsed(response, 'social/base.html')

    # 2. Explore opens without login
    def test_02_explore_opens_without_login(self):
        response = self.client.get(reverse('explore'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Explore the Community')
        self.assertTemplateUsed(response, 'social/explore.html')

    # 3. User can register
    def test_03_user_can_register(self):
        signup_data = {
            'username': 'alex_smith',
            'email': 'alex.smith@example.com',
            'password': 'SecurePassword789!',
            'confirm_password': 'SecurePassword789!'
        }
        response = self.client.post(reverse('signup'), signup_data)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('feed'))

        # Verify user exists
        new_user = User.objects.filter(username='alex_smith').first()
        self.assertIsNotNone(new_user)
        self.assertEqual(new_user.email, 'alex.smith@example.com')

        # Verify signal automatically created Profile
        self.assertTrue(hasattr(new_user, 'profile'))
        self.assertIsNotNone(new_user.profile)

    # 4. User can log in
    def test_04_user_can_login(self):
        login_data = {
            'username': 'sarah_connor',
            'password': 'Password123!'
        }
        response = self.client.post(reverse('login'), login_data)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('feed'))
        # Check session has user
        self.assertEqual(int(self.client.session['_auth_user_id']), self.user.id)

    # 5. User can create a text-only post
    def test_05_user_can_create_text_only_post(self):
        self.client.login(username='sarah_connor', password='Password123!')
        post_data = {
            'caption': 'Excited to build Connectly stage 2 social application!'
        }
        response = self.client.post(reverse('create_post'), post_data)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('feed'))

        post = Post.objects.filter(user=self.user, caption=post_data['caption']).first()
        self.assertIsNotNone(post)
        self.assertFalse(bool(post.image))

    # 6. User can upload an image post
    def test_06_user_can_upload_image_post(self):
        self.client.login(username='sarah_connor', password='Password123!')
        uploaded_image = create_test_image()
        post_data = {
            'caption': 'Check out this campus sunrise photograph!',
            'image': uploaded_image
        }
        response = self.client.post(reverse('create_post'), post_data)
        self.assertEqual(response.status_code, 302)

        post = Post.objects.filter(user=self.user, caption=post_data['caption']).first()
        self.assertIsNotNone(post)
        self.assertTrue(bool(post.image))

    # 7. Posts appear in the feed
    def test_07_posts_appear_in_feed(self):
        post = Post.objects.create(
            user=self.user2,
            caption='Unique broadcast message appearing on social feed!'
        )
        self.client.login(username='sarah_connor', password='Password123!')
        response = self.client.get(reverse('feed'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Unique broadcast message appearing on social feed!')
        self.assertContains(response, '@john_doe')

    # 8. Users can like posts
    def test_08_users_can_like_posts(self):
        post = Post.objects.create(user=self.user2, caption='Great post to like!')
        self.client.login(username='sarah_connor', password='Password123!')

        response = self.client.post(reverse('like_post', kwargs={'post_id': post.id}))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(post.likes.count(), 1)
        self.assertTrue(post.likes.filter(id=self.user.id).exists())

    # 9. Users can unlike posts
    def test_09_users_can_unlike_posts(self):
        post = Post.objects.create(user=self.user2, caption='Post to unlike!')
        post.likes.add(self.user)
        self.assertEqual(post.likes.count(), 1)

        self.client.login(username='sarah_connor', password='Password123!')
        response = self.client.post(reverse('like_post', kwargs={'post_id': post.id}))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(post.likes.count(), 0)

    # 10. Like counts update correctly (including JSON AJAX response)
    def test_10_like_counts_update_correctly(self):
        post = Post.objects.create(user=self.user, caption='Post testing AJAX like count!')
        self.client.login(username='sarah_connor', password='Password123!')

        # Test AJAX fetch like
        response = self.client.post(
            reverse('like_post', kwargs={'post_id': post.id}),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(response.status_code, 200)
        json_data = response.json()
        self.assertEqual(json_data['status'], 'success')
        self.assertTrue(json_data['liked'])
        self.assertEqual(json_data['total_likes'], 1)

        # Profile total likes received update
        self.assertEqual(self.user.profile.total_likes_received, 1)

        # Second unlike via AJAX
        response2 = self.client.post(
            reverse('like_post', kwargs={'post_id': post.id}),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        json_data2 = response2.json()
        self.assertFalse(json_data2['liked'])
        self.assertEqual(json_data2['total_likes'], 0)
        self.assertEqual(self.user.profile.total_likes_received, 0)

    # 11. User can edit their profile
    def test_11_user_can_edit_profile(self):
        self.client.login(username='sarah_connor', password='Password123!')
        edit_data = {
            'bio': 'Robotics and Computer Science student. Building the future.'
        }
        response = self.client.post(reverse('edit_profile'), edit_data)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('profile', kwargs={'username': 'sarah_connor'}))

        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.bio, 'Robotics and Computer Science student. Building the future.')

    # 12. Users can view other profiles
    def test_12_users_can_view_other_profiles(self):
        self.user2.profile.bio = "John bio details here."
        self.user2.profile.save()
        Post.objects.create(user=self.user2, caption="John special project")

        self.client.login(username='sarah_connor', password='Password123!')
        response = self.client.get(reverse('profile', kwargs={'username': 'john_doe'}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '@john_doe')
        self.assertContains(response, "John bio details here.")
        self.assertContains(response, "John special project")
        # Ensure 'Edit Profile' button is NOT visible for other users
        self.assertNotContains(response, 'Edit Your Profile')

    # 13. Users cannot edit other people's profiles
    def test_13_users_cannot_edit_other_profiles(self):
        self.client.login(username='sarah_connor', password='Password123!')
        # /profile/edit/ strictly edits request.user's profile
        edit_data = {'bio': 'Sarah attempted edit'}
        self.client.post(reverse('edit_profile'), edit_data)

        # Confirm John's profile remains untouched
        self.user2.profile.refresh_from_db()
        self.assertNotEqual(self.user2.profile.bio, 'Sarah attempted edit')

    # 14. Logout works
    def test_14_logout_works(self):
        self.client.login(username='sarah_connor', password='Password123!')
        response = self.client.get(reverse('logout'))
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('home'))
        # Confirm user is logged out
        self.assertNotIn('_auth_user_id', self.client.session)

    # 15. Protected pages redirect logged-out users
    def test_15_protected_pages_redirect_logged_out_users(self):
        protected_urls = [
            reverse('feed'),
            reverse('create_post'),
            reverse('edit_profile'),
        ]
        for url in protected_urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 302)
                self.assertTrue(response.url.startswith(reverse('login')))

    # 16. Static CSS and JavaScript load
    def test_16_static_css_and_js_load(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '/static/social/css/style.css')
        self.assertContains(response, '/static/social/js/main.js')

    # 17. Media images load
    def test_17_media_images_load(self):
        image_file = create_test_image()
        post = Post.objects.create(
            user=self.user,
            caption='Media load verification post',
            image=image_file
        )
        self.assertIsNotNone(post.image)
        # Test request against post image URL
        response = self.client.get(post.image.url)
        self.assertEqual(response.status_code, 200)

    # 18. All navigation links work and resolve
    def test_18_all_navigation_links_work(self):
        named_routes = [
            ('home', {}, '/'),
            ('feed', {}, '/feed/'),
            ('explore', {}, '/explore/'),
            ('profile', {'username': 'sarah_connor'}, '/profile/sarah_connor/'),
            ('edit_profile', {}, '/profile/edit/'),
            ('create_post', {}, '/create/'),
            ('like_post', {'post_id': 1}, '/like/1/'),
            ('login', {}, '/login/'),
            ('signup', {}, '/signup/'),
            ('logout', {}, '/logout/'),
        ]
        for name, kwargs, expected_path in named_routes:
            with self.subTest(route=name):
                resolved_url = reverse(name, kwargs=kwargs)
                self.assertEqual(resolved_url, expected_path)

/**
 * Connectly — Client Interaction Scripts
 * - Asynchronous Like/Unlike via Fetch API
 * - Real-time Image Previews
 * - Mobile Navigation Drawer Toggle
 * - Dismissible Alert Banners
 */

document.addEventListener('DOMContentLoaded', () => {
    // -------------------------------------------------------------
    // 1. Asynchronous Like / Unlike System
    // -------------------------------------------------------------
    const likeForms = document.querySelectorAll('.like-form');

    likeForms.forEach(form => {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();

            const button = form.querySelector('.btn-like');
            const counter = form.querySelector('.likes-counter');
            const url = form.action;
            const csrfToken = form.querySelector('input[name="csrfmiddlewaretoken"]')?.value;

            // Optimistic UI state
            button.disabled = true;

            try {
                const response = await fetch(url, {
                    method: 'POST',
                    headers: {
                        'X-CSRFToken': csrfToken,
                        'X-Requested-With': 'XMLHttpRequest',
                        'Accept': 'application/json',
                    },
                    body: new URLSearchParams({ ajax: '1' }),
                });

                if (response.ok) {
                    const data = await response.json();
                    if (data.status === 'success') {
                        // Update liked state
                        if (data.liked) {
                            button.classList.add('liked');
                        } else {
                            button.classList.remove('liked');
                        }

                        // Update likes counter text
                        if (counter) {
                            const count = data.total_likes;
                            counter.textContent = `${count} ${count === 1 ? 'like' : 'likes'}`;
                        }
                    }
                } else if (response.status === 403 || response.status === 401) {
                    // Redirect to login if unauthenticated
                    window.location.href = '/login/?next=' + encodeURIComponent(window.location.pathname);
                }
            } catch (err) {
                console.error('Error toggling like:', err);
                // Fallback to native form submission if fetch encounters an unexpected failure
                form.submit();
            } finally {
                button.disabled = false;
            }
        });
    });

    // -------------------------------------------------------------
    // 2. Live Image Preview for Post Creation
    // -------------------------------------------------------------
    const postImageInput = document.getElementById('post-image-input');
    const imagePreviewWrapper = document.getElementById('image-preview-wrapper');
    const imagePreviewImg = document.getElementById('image-preview-img');
    const btnRemovePreview = document.getElementById('btn-remove-preview');

    if (postImageInput && imagePreviewWrapper && imagePreviewImg) {
        postImageInput.addEventListener('change', () => {
            const file = postImageInput.files[0];
            if (file && file.type.startsWith('image/')) {
                const objectUrl = URL.createObjectURL(file);
                imagePreviewImg.src = objectUrl;
                imagePreviewWrapper.style.display = 'block';

                imagePreviewImg.onload = () => {
                    URL.revokeObjectURL(objectUrl);
                };
            } else {
                imagePreviewWrapper.style.display = 'none';
            }
        });

        if (btnRemovePreview) {
            btnRemovePreview.addEventListener('click', (e) => {
                e.preventDefault();
                postImageInput.value = '';
                imagePreviewImg.src = '';
                imagePreviewWrapper.style.display = 'none';
            });
        }
    }

    // -------------------------------------------------------------
    // 3. Live Image Preview for Profile Picture
    // -------------------------------------------------------------
    const profileImageInput = document.getElementById('profile-image-input');
    const profileAvatarPreview = document.getElementById('profile-avatar-preview');

    if (profileImageInput && profileAvatarPreview) {
        profileImageInput.addEventListener('change', () => {
            const file = profileImageInput.files[0];
            if (file && file.type.startsWith('image/')) {
                const objectUrl = URL.createObjectURL(file);
                profileAvatarPreview.src = objectUrl;

                profileAvatarPreview.onload = () => {
                    URL.revokeObjectURL(objectUrl);
                };
            }
        });
    }

    // -------------------------------------------------------------
    // 4. Mobile Navigation Toggle
    // -------------------------------------------------------------
    const mobileToggle = document.getElementById('mobile-nav-toggle');
    const mobileDrawer = document.getElementById('mobile-menu-drawer');

    if (mobileToggle && mobileDrawer) {
        mobileToggle.addEventListener('click', () => {
            mobileDrawer.classList.toggle('open');
        });
    }

    // -------------------------------------------------------------
    // 5. Dismissible Alert Messages
    // -------------------------------------------------------------
    const dismissButtons = document.querySelectorAll('.alert-dismiss');
    dismissButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const alertCard = btn.closest('.alert-card');
            if (alertCard) {
                alertCard.style.transition = 'opacity 0.2s ease, transform 0.2s ease';
                alertCard.style.opacity = '0';
                alertCard.style.transform = 'translateY(-6px)';
                setTimeout(() => alertCard.remove(), 200);
            }
        });
    });
});

from django.contrib import admin
from .models import Profile, Post


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'user_email', 'get_post_count', 'get_likes_count', 'created_at')
    search_fields = ('user__username', 'user__email', 'bio')
    list_filter = ('created_at',)
    readonly_fields = ('created_at', 'get_post_count', 'get_likes_count')

    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'Email'

    def get_post_count(self, obj):
        return obj.post_count
    get_post_count.short_description = 'Posts'

    def get_likes_count(self, obj):
        return obj.total_likes_received
    get_likes_count.short_description = 'Likes Received'


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'caption_preview', 'total_likes', 'has_image', 'created_at')
    list_filter = ('created_at', 'user')
    search_fields = ('user__username', 'caption')
    readonly_fields = ('created_at', 'total_likes')

    def caption_preview(self, obj):
        if obj.caption:
            return obj.caption[:60] + ('...' if len(obj.caption) > 60 else '')
        return ''
    caption_preview.short_description = 'Caption'

    def has_image(self, obj):
        return bool(obj.image)
    has_image.boolean = True
    has_image.short_description = 'Image'

    def total_likes(self, obj):
        return obj.likes.count()
    total_likes.short_description = 'Likes'

from django.db import models
from django.contrib.auth.models import User
import os
import uuid
from datetime import timedelta


def get_unique_filename(instance, filename):
    ext = filename.split('.')[-1]
    unique_filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join('posts/', unique_filename)


class Post(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    image = models.ImageField(upload_to=get_unique_filename, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def likes_count(self):
        return self.likes.count()
        
    def comments_count(self):
        return self.comments.count()
    
    def comments_list(self):
        comments = self.comments.all()
        comments_reversed = list(comments)[::-1]
        return comments_reversed
    
    def views_count(self):
        return self.views.count()
    
    def total_time_spent(self):
        """Calculates the total time spent on this post by all users."""
        # Calculate the duration for each view (end_time - start_time)
        durations = self.view_durations.all()
        
        total_duration = timedelta(seconds=0)
        for view in durations:
            # Make sure start_time and end_time are not None and calculate the duration
            if view.start_time and view.end_time:
                total_duration += (view.end_time - view.start_time)

        return total_duration

    def __str__(self):
        return f"Post by {self.author.username} on {self.created_at}"


class Comment(models.Model):
    post = models.ForeignKey(Post, related_name='comments', on_delete=models.CASCADE)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment by {self.author.username} on {self.created_at}"


class Like(models.Model):
    post = models.ForeignKey(Post, related_name='likes', on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return f"Like by {self.user.username}"


class Follow(models.Model):
    follower = models.ForeignKey(User, related_name='following', on_delete=models.CASCADE)
    followed = models.ForeignKey(User, related_name='followers', on_delete=models.CASCADE)

    def count_followers(self):
        return self.followed.followers.count()

    def __str__(self):
        return f"{self.follower.username} follows {self.followed.username}"


class View(models.Model):
    viewer = models.ForeignKey(User, related_name="viewed", on_delete=models.DO_NOTHING)
    post = models.ForeignKey(Post, related_name="views", on_delete=models.CASCADE)
    viewed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.viewer} viewed {self.post}"


class PostViewDuration(models.Model):
    """Stores how long a user spends on a post"""
    viewer = models.ForeignKey(User, related_name="view_durations", on_delete=models.CASCADE)
    post = models.ForeignKey(Post, related_name="view_durations", on_delete=models.CASCADE)
    start_time = models.DateTimeField(null=True)
    end_time = models.DateTimeField(null=True, blank=True)
    duration = models.IntegerField(default=0)  # Store the duration in seconds

    def save(self, *args, **kwargs):
        """Override save method to calculate duration before saving"""
        if self.end_time:
            # Ensure duration is in seconds, converting timedelta to seconds
            self.duration = int((self.end_time - self.start_time).total_seconds())
        super().save(*args, **kwargs)

    def __str__(self):
        duration_str = f"{self.duration} seconds" if self.end_time else "Still Viewing"
        return f"{self.viewer} spent {duration_str} on {self.post}"

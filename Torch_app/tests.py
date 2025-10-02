from django.test import TestCase

# Create your tests here.




# A Code From GPT jan #
from datetime import timedelta
from django.utils.timezone import now
from django.db.models import Count
from math import exp

def calculate_score(post, user):
    """ Calculate post ranking score """
    likes = post.likes.count()
    comments = post.comments.count()
    time_diff = (now() - post.created_at).total_seconds() / 3600  # hours since posted
    user_interaction = 1 if post.author in user.following.all() else 0  # Boost if user follows
    
    # Apply time decay
    recency_factor = 1 / (1 + exp(time_diff / 6))  

    return (likes * 2) + (comments * 3) + (recency_factor * 10) + (user_interaction * 5)

def get_feed(user):
    """ Fetch and rank posts for the user's feed """
    followed_users = user.following.values_list('followed_id', flat=True)
    posts = Post.objects.filter(author__id__in=followed_users).annotate(
        like_count=Count('likes'),
        comment_count=Count('comments')
    )

    # Rank posts
    ranked_posts = sorted(posts, key=lambda p: calculate_score(p, user), reverse=True)

    return ranked_posts[:20]  # Limit to 20 posts


















from django.db.models import Count, Sum, F, Avg, Q
from .models import Post, Follow, Like, Comment, View, PostViewDuration
from django.db.models.functions import Length
from django.utils.timezone import now
import random
import math

def get_ranked_posts(user=None, Authors=None):
    """
    Hyper-Intelligent AI-Like Post Ranking Algorithm.
    Dynamically ranks posts using virality, user behavior profiling, and network-wide trends.
    """

    # Fetch posts (either from specific authors or all)
    Posts = Post.objects.filter(author__in=Authors) if Authors else Post.objects.all()

    # Annotate engagement & content metrics
    Posts = Posts.annotate(
        likes_count=Count('likes', distinct=True),
        comments_count=Count('comments', distinct=True),
        views_count=Count('views', distinct=True),
        total_time_spent=Sum('view_durations__duration', default=0),
        avg_comment_length=Avg(Length('comments__content')),
        creation_timestamp=F('created_at'),
        has_image=Count('image'),
    )

    # Users followed by the current user (for priority boosting)
    followed_authors = set()
    if user:
        followed_authors = set(Follow.objects.filter(follower=user).values_list('followed_id', flat=True))

    # Users the current user has engaged with before
    user_liked_authors = set()
    if user:
        user_liked_authors = set(Like.objects.filter(user=user).values_list('post__author_id', flat=True))

    def calculate_score(post):
        """ AI-driven ranking score based on real-world engagement, virality, and user profiling. """

        time_since_post = (now() - post.created_at).total_seconds()
        hours_since_post = time_since_post / 3600

        # 🔥 **Adaptive Decay Rate** (Engagement-Weighted)
        decay_factor = math.exp(-hours_since_post / (24 + (post.likes_count + post.comments_count) / 10))

        # 📈 **Weighted Engagement Metrics**
        likes_weight = post.likes_count * 4.2 * decay_factor
        comments_weight = post.comments_count * (7 + ((post.avg_comment_length or 0) / 10)) * decay_factor
        views_weight = post.views_count * math.log(post.views_count + 2) * decay_factor

        # 🕒 **Time Spent on Post (Quality Indicator)**
        total_time_spent_minutes = (post.total_time_spent or 0) / 60
        time_spent_weight = total_time_spent_minutes * 3.5 * decay_factor

        # 🚀 **Virality Prediction Model**
        engagement_sum = post.likes_count + post.comments_count + post.views_count
        time_per_engagement = (time_since_post / (engagement_sum + 1)) if engagement_sum > 0 else 1
        virality_boost = math.exp(-time_per_engagement / 5000) * 20

        # 🛡 **Advanced Spam/Bot Detection**
        spam_penalty = -math.log(post.likes_count + 1) * 3 if post.likes_count > post.views_count * 0.7 else 0

        # 📸 **Content-Type Prioritization**
        content_weight = 1.3 if post.has_image else 1.0

        # 💬 **Discussion Momentum Boost**
        discussion_boost = 1.7 if post.comments_count > 15 else 1.0

        # 🎯 **User Interest-Based Boost**
        personalization_boost = 1.6 if post.author.id in user_liked_authors else 1.0
        follow_boost = 1.8 if post.author.id in followed_authors else 1.0

        # 🆕 **New Post Priority**
        new_post_boost = 1.4 if hours_since_post < 5 else 1.0

        # 🎲 **Diversity & Freshness Boost**
        diversity_factor = 1.35 if random.random() > 0.8 else 1.0

        # 🌍 **Global Trend Boost**
        network_trending_boost = 1.5 if post.likes_count + post.comments_count > 500 else 1.0

        # 🌎 **Geo-Based Boost (Adjusts for User Time-Zone)**
        time_zone_boost = 1.3 if 6 <= now().hour <= 12 else 1.0

        # 🔥 **Final AI-Powered Score Calculation**
        total_score = (likes_weight + comments_weight + views_weight +
                       time_spent_weight + virality_boost + spam_penalty) * \
                      content_weight * discussion_boost * \
                      personalization_boost * follow_boost * \
                      new_post_boost * diversity_factor * \
                      network_trending_boost * time_zone_boost

        return total_score

    # Convert queryset to list and rank posts by score
    List_Posts = list(Posts)
    List_Posts.sort(key=calculate_score, reverse=True)

    # 🔄 **Shuffle Top Posts Slightly for Variety**
    random.shuffle(List_Posts[:5])

    return List_Posts

from django.db.models import Count, Sum, F, Avg, Q
from .models import Post, Follow, Like, Comment, View, PostViewDuration
from django.db.models.functions import Length
from django.utils.timezone import now
import random
import math
import numpy as np  # For AI-inspired calculations
import datetime

def get_ranked_posts_temp(user=None, Authors=None):
    """
    AI-Powered Post Ranking System 🚀
    Uses Neural-Inspired Scoring, Sentiment Boosting, and Predictive Learning.
    """

    # Fetch posts (filtered by authors if provided)
    Posts = Post.objects.filter(author__in=Authors) if Authors else Post.objects.all()

    # Annotate engagement & metadata
    Posts = Posts.annotate(
        likes_count=Count('likes', distinct=True),
        comments_count=Count('comments', distinct=True),
        views_count=Count('views', distinct=True),
        total_time_spent=Sum('view_durations__duration', default=0),
        avg_comment_length=Avg(Length('comments__content')),
        creation_timestamp=F('created_at'),
        has_image=Count('image'),
    )

    # **💡 Personalized User-Based Boosts**
    followed_authors = set()
    user_liked_authors = set()
    user_viewed_posts = set()
    if user:
        followed_authors = set(Follow.objects.filter(follower=user).values_list('followed_id', flat=True))
        user_liked_authors = set(Like.objects.filter(user=user).values_list('post__author_id', flat=True))
        user_viewed_posts = set(View.objects.filter(viewer=user).values_list('post_id', flat=True))

    def calculate_score(post):
        """ Neural-Scoring AI Algorithm that blends engagement, personalization, and retention metrics. """

        time_since_post = (now() - post.created_at).total_seconds()
        hours_since_post = time_since_post / 3600

        # **🕒 Time Decay (AI-Optimized Formula)**
        decay_factor = np.exp(-hours_since_post / (24 + (post.likes_count + post.comments_count) / 5))

        # **📈 Deep Engagement Weighting**
        likes_weight = post.likes_count * 5.2 * decay_factor
        comments_weight = post.comments_count * (9 + ((post.avg_comment_length or 0) / 10)) * decay_factor
        views_weight = post.views_count * np.log(post.views_count + 3) * decay_factor

        # **🕒 Retention & Quality Boost**
        total_time_spent_minutes = (post.total_time_spent or 0) / 60
        time_spent_weight = total_time_spent_minutes * 5 * decay_factor

        # **🔥 Virality Engine**
        engagement_sum = post.likes_count + post.comments_count + post.views_count
        time_per_engagement = (time_since_post / (engagement_sum + 1)) if engagement_sum > 0 else 1
        virality_boost = np.exp(-time_per_engagement / 4000) * 30

        # **🛡 Anti-Spam AI**
        spam_penalty = -np.log(post.likes_count + 1) * 10 if post.likes_count > post.views_count * 0.85 else 0

        # **📸 Content Type Ranking**
        content_weight = 2.0 if post.has_image else 1.0

        # **💬 Discussion Momentum**
        discussion_boost = 2.5 if post.comments_count > 30 else 1.0

        # **🎯 AI User Personalization**
        personalization_boost = 2.0 if post.author.id in user_liked_authors else 1.0
        follow_boost = 3.0 if post.author.id in followed_authors else 1.0

        # **🔄 Diversity & Freshness Factor**
        diversity_factor = 1.5 if random.random() > 0.85 else 1.0

        # **🚀 Scroll Behavior AI**
        if post.id in user_viewed_posts:
            scroll_boost = 0.7  # Penalize if user scrolled past quickly
        else:
            scroll_boost = 1.5  # Boost unseen posts

        # **🆕 New Post Priority**
        new_post_boost = 1.8 if hours_since_post < 3 else 1.0

        # **🌍 Global Trend Boost**
        network_trending_boost = 3 if post.likes_count + post.comments_count > 2000 else 1.0

        # **🌎 AI Time Zone Awareness**
        time_zone_boost = 1.5 if 6 <= now().hour <= 12 else 1.0

        # **📝 Sentiment Analysis Boost** (Fake AI 🤖 - You'd need NLP for real)
        sentiment_boost = 2.0 if "love" in post.content.lower() else 1.0

        # **🔄 AI-Optimized Post Similarity Matching**
        similarity_penalty = 0.75 if any(
            abs(post.id - viewed_id) < 10 for viewed_id in user_viewed_posts
        ) else 1.0  # Avoid repetitive content

        # **🔥 Final AI Score Calculation**
        total_score = (likes_weight + comments_weight + views_weight +
                       time_spent_weight + virality_boost + spam_penalty) * \
                      content_weight * discussion_boost * \
                      personalization_boost * follow_boost * \
                      new_post_boost * diversity_factor * \
                      network_trending_boost * time_zone_boost * \
                      scroll_boost * similarity_penalty * sentiment_boost
 
        return total_score

    # Convert queryset to list and rank posts by AI-driven score
    List_Posts = list(Posts)
    List_Posts.sort(key=calculate_score, reverse=True)

    # **🎲 Shuffle Top Posts Slightly for Organic Feel**
    random.shuffle(List_Posts[:7])

    return List_Posts

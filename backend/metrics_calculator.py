"""
Core Metrics Calculator
Calculates all core metrics defined in logical plan
"""

import pandas as pd
from typing import Dict, Optional


class MetricsCalculator:
    def __init__(self, tweets_df: pd.DataFrame):
        """
        Initialize calculator with tweets data
        
        Args:
            tweets_df: DataFrame with tweet data
        """
        self.tweets_df = tweets_df
    
    def calculate_total_tweets(self) -> int:
        """
        Calculate total number of original tweets (excluding retweets)
        
        Returns:
            Count of tweets
        """
        return len(self.tweets_df)
    
    def calculate_total_engagement(self) -> Dict[str, int]:
        """
        Calculate total engagement metrics
        
        Returns:
            Dictionary with total likes, replies, retweets
        """
        return {
            'total_likes': int(self.tweets_df['favorite_count'].sum()),
            'total_replies': int(self.tweets_df['reply_count'].sum()),
            'total_retweets': int(self.tweets_df['retweet_count'].sum()),
            'total_engagement': int(
                self.tweets_df['favorite_count'].sum() +
                self.tweets_df['reply_count'].sum() +
                self.tweets_df['retweet_count'].sum()
            )
        }
    
    def calculate_engagement_efficiency(self) -> float:
        """
        Calculate engagement efficiency (Fav/Tweet ratio)
        
        Returns:
            Ratio of favorites to tweets
        """
        total_tweets = self.calculate_total_tweets()
        if total_tweets == 0:
            return 0.0
        
        total_likes = self.tweets_df['favorite_count'].sum()
        return round(total_likes / total_tweets, 2)
    
    def find_ratio_tweet(self) -> Optional[Dict]:
        """
        Find tweet where replies > 2x likes (got ratioed)
        
        Returns:
            Dictionary with tweet info or None
        """
        # Filter tweets where replies > 2 * likes
        ratioed = self.tweets_df[
            self.tweets_df['reply_count'] > (2 * self.tweets_df['favorite_count'])
        ].copy()
        
        if len(ratioed) == 0:
            return None
        
        # Get the one with most replies
        worst = ratioed.nlargest(1, 'reply_count').iloc[0]
        
        ratio = 0
        if worst['favorite_count'] > 0:
            ratio = worst['reply_count'] / worst['favorite_count']
        else:
            ratio = worst['reply_count']  # If no likes, ratio is just reply count
        
        return {
            'id': worst['id'],
            'text': worst['text'][:100] + '...' if len(worst['text']) > 100 else worst['text'],
            'replies': int(worst['reply_count']),
            'likes': int(worst['favorite_count']),
            'ratio': round(ratio, 2)
        }
    
    def get_all_metrics(self) -> Dict:
        """
        Calculate and return all core metrics
        
        Returns:
            Dictionary with all metrics
        """
        engagement = self.calculate_total_engagement()
        ratio_tweet = self.find_ratio_tweet()
        
        return {
            'total_tweets': self.calculate_total_tweets(),
            'engagement': engagement,
            'engagement_efficiency': self.calculate_engagement_efficiency(),
            'ratio_tweet': ratio_tweet
        }

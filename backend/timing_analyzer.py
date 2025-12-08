"""
Timing & Usage Analyzer
Analyzes temporal patterns in user activity
"""

import pandas as pd
from typing import Dict, List
from collections import Counter


class TimingAnalyzer:
    def __init__(self, tweets_df: pd.DataFrame):
        """
        Initialize analyzer with tweets data
        
        Args:
            tweets_df: DataFrame with tweet data including created_at
        """
        self.tweets_df = tweets_df
        
        # Turkish day names
        self.turkish_days = {
            0: 'Pazartesi',
            1: 'Salı',
            2: 'Çarşamba',
            3: 'Perşembe',
            4: 'Cuma',
            5: 'Cumartesi',
            6: 'Pazar'
        }
    
    def analyze_hourly_activity(self) -> Dict:
        """
        Analyze activity by hour of day
        
        Returns:
            Dictionary with hourly distribution and labels
        """
        # Extract hour from created_at
        hours = self.tweets_df['created_at'].dt.hour
        
        # Count tweets per hour
        hourly_counts = Counter(hours)
        
        # Create 24-hour distribution
        hourly_dist = [hourly_counts.get(h, 0) for h in range(24)]
        total = sum(hourly_dist)
        
        if total == 0:
            return {
                'distribution': [0] * 24,
                'label': 'Belirsiz',
                'peak_hour': 12
            }
        
        # Calculate percentage
        hourly_percent = [round((count / total) * 100, 1) for count in hourly_dist]
        
        # Determine if night owl or early bird
        night_activity = sum(hourly_counts.get(h, 0) for h in range(0, 6))  # 00:00-06:00
        morning_activity = sum(hourly_counts.get(h, 0) for h in range(6, 12))  # 06:00-12:00
        
        night_percent = (night_activity / total) * 100 if total > 0 else 0
        morning_percent = (morning_activity / total) * 100 if total > 0 else 0
        
        if night_percent > 30:
            label = 'Gece Kuşu 🦉'
        elif morning_percent > 30:
            label = 'Sabah Şekeri ☀️'
        else:
            label = 'Dengeli Kullanıcı ⚖️'
        
        # Find peak hour
        peak_hour = hourly_percent.index(max(hourly_percent))
        
        return {
            'distribution': hourly_percent,
            'hourly_counts': hourly_dist,
            'label': label,
            'peak_hour': peak_hour,
            'peak_hour_percent': max(hourly_percent)
        }
    
    def find_most_active_day(self) -> Dict:
        """
        Find most active day of the week
        
        Returns:
            Dictionary with day name and activity count
        """
        # Extract day of week (0=Monday, 6=Sunday)
        days = self.tweets_df['created_at'].dt.dayofweek
        
        # Count tweets per day
        day_counts = Counter(days)
        
        if len(day_counts) == 0:
            return {
                'day': 'Bilinmiyor',
                'count': 0,
                'distribution': [0] * 7
            }
        
        # Find most active day
        most_active_day_num = day_counts.most_common(1)[0][0]
        most_active_count = day_counts[most_active_day_num]
        
        # Create weekly distribution
        weekly_dist = [day_counts.get(d, 0) for d in range(7)]
        
        return {
            'day': self.turkish_days[most_active_day_num],
            'count': most_active_count,
            'distribution': weekly_dist,
            'day_names': list(self.turkish_days.values())
        }
    
    def detect_tweet_marathon(self) -> List[Dict]:
        """
        Detect tweet marathons (>5 tweets in 1 hour)
        
        Returns:
            List of marathon events with date, time, and count
        """
        if len(self.tweets_df) == 0:
            return []
        
        # Sort by created_at
        sorted_tweets = self.tweets_df.sort_values('created_at')
        
        marathons = []
        
        # Group tweets by hour windows
        for i in range(len(sorted_tweets)):
            current_time = sorted_tweets.iloc[i]['created_at']
            
            # Count tweets in next hour
            one_hour_later = current_time + pd.Timedelta(hours=1)
            tweets_in_window = sorted_tweets[
                (sorted_tweets['created_at'] >= current_time) &
                (sorted_tweets['created_at'] < one_hour_later)
            ]
            
            count = len(tweets_in_window)
            
            if count > 5:
                # Check if we already recorded this marathon
                is_duplicate = any(
                    abs((m['datetime'] - current_time).total_seconds()) < 3600
                    for m in marathons
                )
                
                if not is_duplicate:
                    marathons.append({
                        'datetime': current_time,
                        'date': current_time.strftime('%d %B %Y'),
                        'time': current_time.strftime('%H:%M'),
                        'count': count
                    })
        
        # Return top 3 marathons
        marathons.sort(key=lambda x: x['count'], reverse=True)
        return marathons[:3]
    
    def get_all_timing_metrics(self) -> Dict:
        """
        Calculate and return all timing metrics
        
        Returns:
            Dictionary with all timing metrics
        """
        return {
            'hourly_activity': self.analyze_hourly_activity(),
            'most_active_day': self.find_most_active_day(),
            'tweet_marathons': self.detect_tweet_marathon()
        }

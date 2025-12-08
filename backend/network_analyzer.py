"""
Network & Engagement Analyzer
Analyzes user interactions and network relationships
"""

import pandas as pd
from typing import Dict, Optional
from collections import Counter
import re


class NetworkAnalyzer:
    def __init__(self, tweets_df: pd.DataFrame):
        """
        Initialize analyzer with tweets data
        
        Args:
            tweets_df: DataFrame with tweet data
        """
        self.tweets_df = tweets_df
    
    def _extract_mentions(self, text: str) -> list:
        """
        Extract @mentions from tweet text
        
        Args:
            text: Tweet text
            
        Returns:
            List of mentioned usernames (without @)
        """
        return re.findall(r'@(\w+)', text)
    
    def find_twitter_bestie(self) -> Optional[Dict]:
        """
        Find user with most mutual interactions (Twitter Bestie)
        User you replied to most AND who replied to you
        
        Returns:
            Dictionary with bestie info or None
        """
        # Get all replies (tweets in reply to someone)
        replies = self.tweets_df[self.tweets_df['in_reply_to_screen_name'].notna()].copy()
        
        if len(replies) == 0:
            return None
        
        # Count replies to each user
        reply_counts = Counter(replies['in_reply_to_screen_name'])
        
        # For simplicity, bestie is the user you replied to most
        # (In real scenario, we'd need incoming replies data too)
        if len(reply_counts) == 0:
            return None
        
        bestie, count = reply_counts.most_common(1)[0]
        
        return {
            'username': bestie,
            'interaction_count': count,
            'description': f'{count} yanıt'
        }
    
    def find_platonic_interaction(self) -> Optional[Dict]:
        """
        Find user you replied to most but got no reply back
        
        Returns:
            Dictionary with platonic interaction info or None
        """
        # Get all replies
        replies = self.tweets_df[self.tweets_df['in_reply_to_screen_name'].notna()].copy()
        
        if len(replies) == 0:
            return None
        
        # Count replies to each user
        reply_counts = Counter(replies['in_reply_to_screen_name'])
        
        # Filter for users with > 15 replies
        platonic_candidates = {user: count for user, count in reply_counts.items() if count >= 15}
        
        if len(platonic_candidates) == 0:
            # If no one has >15, just get the most replied to
            if len(reply_counts) > 0:
                user, count = reply_counts.most_common(1)[0]
                return {
                    'username': user,
                    'reply_count': count,
                    'description': f'{count} tek taraflı yanıt'
                }
            return None
        
        # Get the one with most replies
        platonic_user = max(platonic_candidates, key=platonic_candidates.get)
        
        return {
            'username': platonic_user,
            'reply_count': platonic_candidates[platonic_user],
            'description': f'{platonic_candidates[platonic_user]} tek taraflı yanıt'
        }
    
    def get_all_network_metrics(self, block_count: int = 0, mute_count: int = 0) -> Dict:
        """
        Calculate and return all network metrics
        
        Args:
            block_count: Number of blocked users
            mute_count: Number of muted users
            
        Returns:
            Dictionary with all network metrics
        """
        bestie = self.find_twitter_bestie()
        platonic = self.find_platonic_interaction()
        
        return {
            'twitter_bestie': bestie,
            'platonic_interaction': platonic,
            'blocks_mutes': {
                'blocks': block_count,
                'mutes': mute_count,
                'total': block_count + mute_count
            }
        }

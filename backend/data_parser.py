"""
Twitter Archive Data Parser
Extracts and normalizes data from Twitter archive ZIP file
"""

import json
import zipfile
import os
import re
import glob
from datetime import datetime
import pandas as pd
from typing import Dict, List, Optional, Tuple


class TwitterArchiveParser:
    def __init__(self, zip_path: str, target_year: int = 2025):
        """
        Initialize parser with archive path and target year
        
        Args:
            zip_path: Path to Twitter archive ZIP file
            target_year: Year to filter data (default: 2025)
        """
        self.zip_path = zip_path
        self.target_year = target_year
        self.temp_dir = None
    
    def _find_js_files(self, base_names: List[str]) -> List[str]:
        """
        Find JS data files by base name (supports split parts like tweet-part0.js)
        """
        if self.temp_dir is None:
            return []
        
        matches = []
        for base in base_names:
            # Search recursively to handle archives that add an extra top-level folder
            pattern = os.path.join(self.temp_dir, '**', f"{base}*.js")
            matches.extend(glob.glob(pattern, recursive=True))
        return sorted(set(matches))
        
    def extract_archive(self, output_dir: str = None) -> str:
        """
        Extract ZIP archive to temporary directory
        
        Args:
            output_dir: Optional output directory path
            
        Returns:
            Path to extracted directory
        """
        if output_dir is None:
            output_dir = os.path.join(os.path.dirname(self.zip_path), 'temp_twitter_data')
        
        os.makedirs(output_dir, exist_ok=True)
        
        with zipfile.ZipFile(self.zip_path, 'r') as zip_ref:
            zip_ref.extractall(output_dir)
        
        self.temp_dir = output_dir
        return output_dir
    
    def _clean_js_file(self, file_path: str) -> List[Dict]:
        """
        Parse Twitter's JavaScript format files
        Twitter exports data as: window.YTD.tweets.part0 = [...]
        
        Args:
            file_path: Path to .js file
            
        Returns:
            List of dictionaries from JSON data
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Remove JavaScript variable assignment
            # Pattern: window.YTD.*.part* = 
            content = re.sub(r'^.*?=\s*', '', content, count=1)
            
            # Parse JSON
            data = json.loads(content)
            return data
        except Exception as e:
            print(f"Error parsing {file_path}: {e}")
            return []
    
    def parse_tweets(self) -> pd.DataFrame:
        """
        Parse tweets.js file and return DataFrame
        Filters by target year and removes retweets
        
        Returns:
            DataFrame with columns: id, text, created_at, retweet_count, 
            favorite_count, reply_count, lang, entities
        """
        if self.temp_dir is None:
            raise ValueError("Archive not extracted. Call extract_archive() first.")
        
        # Find tweets.js file(s) (supports multi-part exports like tweet-part0.js)
        tweet_paths = self._find_js_files(['tweets', 'tweet'])
        
        if not tweet_paths:
            raise FileNotFoundError("tweets.js not found in archive")
        
        data = []
        for path in tweet_paths:
            data.extend(self._clean_js_file(path))
        
        # Extract tweet objects (Twitter wraps each tweet in {"tweet": {...}})
        tweets = []
        for item in data:
            if 'tweet' not in item:
                continue

            tweet = item['tweet']

            # Parse timestamp; skip rows with unknown format instead of crashing
            created_at_raw = tweet.get('created_at', '')
            try:
                created_at = datetime.strptime(
                    created_at_raw,
                    '%a %b %d %H:%M:%S %z %Y'
                )
            except Exception:
                # Try ISO format as fallback (newer archives sometimes use it)
                try:
                    created_at = datetime.fromisoformat(created_at_raw.replace('Z', '+00:00'))
                except Exception:
                    continue  # skip unparsable rows
            
            # Filter by year
            if created_at.year != self.target_year:
                continue
            
            # Check if it's a retweet
            full_text = tweet.get('full_text', tweet.get('text', ''))
            is_retweet = full_text.startswith('RT @') or 'retweeted_status' in tweet
            
            if is_retweet:
                continue
            
            tweets.append({
                'id': tweet.get('id_str', ''),
                'text': full_text,
                'created_at': created_at,
                'retweet_count': int(tweet.get('retweet_count', 0) or 0),
                'favorite_count': int(tweet.get('favorite_count', 0) or 0),
                'reply_count': int(tweet.get('reply_count', 0) or 0),
                'lang': tweet.get('lang', 'tr'),
                'entities': tweet.get('entities', {}),
                'in_reply_to_screen_name': tweet.get('in_reply_to_screen_name', None)
            })
        
        return pd.DataFrame(tweets)
    
    def parse_likes(self) -> pd.DataFrame:
        """
        Parse like.js file
        
        Returns:
            DataFrame with columns: tweet_id, full_text, created_at
        """
        if self.temp_dir is None:
            raise ValueError("Archive not extracted. Call extract_archive() first.")
        
        like_paths = self._find_js_files(['like', 'likes'])
        
        if not like_paths:
            return pd.DataFrame()  # Return empty if not found
        
        data = []
        for path in like_paths:
            data.extend(self._clean_js_file(path))
        
        likes = []
        for item in data:
            if 'like' in item:
                like = item['like']
                likes.append({
                    'tweet_id': like.get('tweetId', ''),
                    'full_text': like.get('fullText', ''),
                })
        
        return pd.DataFrame(likes)
    
    def parse_followers(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Parse follower.js and following.js files
        
        Returns:
            Tuple of (followers_df, following_df)
        """
        if self.temp_dir is None:
            raise ValueError("Archive not extracted. Call extract_archive() first.")
        
        # Parse followers
        followers = []
        followers_paths = self._find_js_files(['follower'])
        for path in followers_paths:
            data = self._clean_js_file(path)
            for item in data:
                if 'follower' in item:
                    follower = item['follower']
                    followers.append({
                        'account_id': follower.get('accountId', ''),
                        'username': follower.get('userLink', '').replace('https://twitter.com/', '')
                    })
        
        # Parse following
        following = []
        following_paths = self._find_js_files(['following'])
        for path in following_paths:
            data = self._clean_js_file(path)
            for item in data:
                if 'following' in item:
                    follow = item['following']
                    following.append({
                        'account_id': follow.get('accountId', ''),
                        'username': follow.get('userLink', '').replace('https://twitter.com/', '')
                    })
        
        return pd.DataFrame(followers), pd.DataFrame(following)
    
    def parse_blocks_mutes(self) -> Tuple[int, int]:
        """
        Parse block.js and mute.js files
        
        Returns:
            Tuple of (block_count, mute_count)
        """
        if self.temp_dir is None:
            raise ValueError("Archive not extracted. Call extract_archive() first.")
        
        # Parse blocks
        block_count = 0
        block_paths = self._find_js_files(['block', 'blocks'])
        for path in block_paths:
            data = self._clean_js_file(path)
            block_count += len(data)
        
        # Parse mutes
        mute_count = 0
        mute_paths = self._find_js_files(['mute', 'mutes'])
        for path in mute_paths:
            data = self._clean_js_file(path)
            mute_count += len(data)
        
        return block_count, mute_count
    
    def cleanup(self):
        """Remove temporary extracted files"""
        if self.temp_dir and os.path.exists(self.temp_dir):
            import shutil
            shutil.rmtree(self.temp_dir)

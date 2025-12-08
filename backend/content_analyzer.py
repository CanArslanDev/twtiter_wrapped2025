"""
Content & Sentiment Analyzer
Analyzes tweet content, emojis, hashtags, and sentiment
"""

import pandas as pd
import re
from collections import Counter
from typing import Dict, List, Tuple
import emoji


class ContentAnalyzer:
    def __init__(self, tweets_df: pd.DataFrame):
        """
        Initialize analyzer with tweets data
        
        Args:
            tweets_df: DataFrame with tweet data
        """
        self.tweets_df = tweets_df
        
        # Turkish stopwords
        self.turkish_stopwords = {
            've', 'bir', 'bu', 'da', 'de', 'ben', 'sen', 'o', 'biz', 'siz', 'onlar',
            'mi', 'mı', 'mu', 'mü', 'ile', 'için', 'gibi', 'var', 'yok', 'ama',
            'fakat', 'veya', 'ya', 'ki', 'ne', 'nasıl', 'neden', 'niçin', 'çok',
            'daha', 'en', 'şu', 'şey', 'olarak', 'kadar', 'sonra', 'artık', 'her',
            'bazı', 'böyle', 'şöyle', 'aynı', 'kendi', 'belki', 'çünkü', 'eğer',
            'ise', 'gibi', 'göre', 'karşı', 'üzere', 'dolayı', 'beri', 'itibaren',
            'ait', 'rağmen', 'dair', 'sadece', 'olduğu', 'oldu', 'olan', 'oluyor'
        }
    
    def _clean_text(self, text: str) -> str:
        """
        Clean tweet text: remove URLs, mentions, RT markers
        
        Args:
            text: Tweet text
            
        Returns:
            Cleaned text
        """
        # Remove URLs
        text = re.sub(r'http\S+|www\S+', '', text)
        # Remove mentions
        text = re.sub(r'@\w+', '', text)
        # Remove hashtags (but keep the word)
        text = re.sub(r'#(\w+)', r'\1', text)
        # Remove RT marker
        text = re.sub(r'\bRT\b', '', text)
        # Remove extra whitespace
        text = ' '.join(text.split())
        return text.lower()
    
    def generate_word_cloud_data(self, top_n: int = 10) -> List[Dict]:
        """
        Generate word frequency data for word cloud
        
        Args:
            top_n: Number of top words to return
            
        Returns:
            List of dictionaries with word and frequency
        """
        all_words = []
        
        for text in self.tweets_df['text']:
            cleaned = self._clean_text(text)
            words = cleaned.split()
            
            # Filter stopwords and short words
            words = [
                w for w in words 
                if w not in self.turkish_stopwords and len(w) > 2
            ]
            all_words.extend(words)
        
        # Count frequencies
        word_counts = Counter(all_words)
        top_words = word_counts.most_common(top_n)
        
        return [
            {'word': word, 'frequency': count}
            for word, count in top_words
        ]
    
    def find_top_emojis(self, top_n: int = 3) -> List[Dict]:
        """
        Find most used emojis in tweets
        
        Args:
            top_n: Number of top emojis to return
            
        Returns:
            List of dictionaries with emoji and count
        """
        all_emojis = []
        
        for text in self.tweets_df['text']:
            # Extract emojis from text
            emojis_in_text = [c for c in text if c in emoji.EMOJI_DATA]
            all_emojis.extend(emojis_in_text)
        
        if len(all_emojis) == 0:
            return []
        
        # Count frequencies
        emoji_counts = Counter(all_emojis)
        top_emojis = emoji_counts.most_common(top_n)
        
        return [
            {'emoji': em, 'count': count}
            for em, count in top_emojis
        ]
    
    def categorize_hashtags(self, top_n: int = 5) -> List[Dict]:
        """
        Find top hashtags and categorize them
        
        Args:
            top_n: Number of top hashtags to return
            
        Returns:
            List of dictionaries with hashtag, count, and category
        """
        all_hashtags = []
        
        for text in self.tweets_df['text']:
            hashtags = re.findall(r'#(\w+)', text)
            all_hashtags.extend([h.lower() for h in hashtags])
        
        if len(all_hashtags) == 0:
            return []
        
        # Count frequencies
        hashtag_counts = Counter(all_hashtags)
        top_hashtags = hashtag_counts.most_common(top_n)
        
        # Simple categorization based on keywords
        def categorize(hashtag: str) -> str:
            politics_keywords = ['siyaset', 'seçim', 'chp', 'akp', 'mhp', 'politika', 'cumhurbaşkanı']
            sports_keywords = ['futbol', 'basketbol', 'spor', 'maç', 'galatasaray', 'fenerbahçe', 'beşiktaş']
            tech_keywords = ['teknoloji', 'ai', 'yapay', 'zeka', 'kod', 'programming', 'software']
            entertainment_keywords = ['müzik', 'film', 'dizi', 'eğlence', 'konser', 'netflix']
            
            hashtag_lower = hashtag.lower()
            
            if any(kw in hashtag_lower for kw in politics_keywords):
                return 'Siyaset'
            elif any(kw in hashtag_lower for kw in sports_keywords):
                return 'Spor'
            elif any(kw in hashtag_lower for kw in tech_keywords):
                return 'Teknoloji'
            elif any(kw in hashtag_lower for kw in entertainment_keywords):
                return 'Eğlence'
            else:
                return 'Diğer'
        
        return [
            {
                'hashtag': f'#{tag}',
                'count': count,
                'category': categorize(tag)
            }
            for tag, count in top_hashtags
        ]
    
    def analyze_sentiment(self) -> Dict:
        """
        Simple sentiment analysis
        Returns most positive and most negative tweets
        
        Returns:
            Dictionary with sentiment info
        """
        # Simple Turkish sentiment keywords
        positive_words = {
            'güzel', 'harika', 'mükemmel', 'süper', 'iyi', 'mutlu', 'sevindim',
            'teşekkür', 'başarılı', 'kazandık', 'tebrikler', 'seviyorum', 'aşk'
        }
        negative_words = {
            'kötü', 'berbat', 'rezalet', 'utanç', 'üzgün', 'kızgın', 'sinir',
            'yalan', 'saçma', 'kaybettik', 'hüzün', 'nefret', 'korkunç'
        }
        
        def calculate_sentiment(text: str) -> float:
            """Calculate simple sentiment score"""
            text_lower = text.lower()
            positive_count = sum(1 for word in positive_words if word in text_lower)
            negative_count = sum(1 for word in negative_words if word in text_lower)
            return positive_count - negative_count
        
        # Calculate sentiment for all tweets
        self.tweets_df['sentiment_score'] = self.tweets_df['text'].apply(calculate_sentiment)
        
        # Find most positive
        most_positive = None
        if self.tweets_df['sentiment_score'].max() > 0:
            pos_tweet = self.tweets_df.nlargest(1, 'sentiment_score').iloc[0]
            most_positive = {
                'text': pos_tweet['text'][:150] + '...' if len(pos_tweet['text']) > 150 else pos_tweet['text'],
                'score': float(pos_tweet['sentiment_score'])
            }
        
        # Find most negative
        most_negative = None
        if self.tweets_df['sentiment_score'].min() < 0:
            neg_tweet = self.tweets_df.nsmallest(1, 'sentiment_score').iloc[0]
            most_negative = {
                'text': neg_tweet['text'][:150] + '...' if len(neg_tweet['text']) > 150 else neg_tweet['text'],
                'score': float(neg_tweet['sentiment_score'])
            }
        
        return {
            'most_positive': most_positive,
            'most_negative': most_negative
        }
    
    def get_all_content_metrics(self) -> Dict:
        """
        Calculate and return all content metrics
        
        Returns:
            Dictionary with all content metrics
        """
        return {
            'word_cloud': self.generate_word_cloud_data(),
            'top_emojis': self.find_top_emojis(),
            'top_hashtags': self.categorize_hashtags(),
            'sentiment': self.analyze_sentiment()
        }

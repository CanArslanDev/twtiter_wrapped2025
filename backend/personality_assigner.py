"""
Personality Archetype Assigner
Assigns Twitter personality based on metrics
"""

from typing import Dict


class PersonalityAssigner:
    def __init__(self):
        """Initialize personality assigner with archetype definitions"""
        
        self.archetypes = {
            'lurker': {
                'name': 'Gizli Gözlemci',
                'emoji': '👁️',
                'title': 'The Lurker',
                'description': 'Çok beğenip az paylaşan, sosyal medyayı sessizce takip eden bir kullanıcısın.',
                'characteristics': [
                    'Aktif takipçi ama pasif katılımcı',
                    'Görüşlerini kendinize saklıyorsun',
                    'İçerikleri sessizce değerlendiriyorsun'
                ]
            },
            'pundit': {
                'name': 'Fikir İnsanı',
                'emoji': '🎓',
                'title': 'The Pundit',
                'description': 'Düşüncelerini paylaşmaktan çekinmeyen, görüş lideri bir kullanıcısın.',
                'characteristics': [
                    'Gündemdeki konulara aktif katılım',
                    'Uzun ve düşündürücü içerikler',
                    'Siyaset, ekonomi ve sosyal konulara ilgi'
                ]
            },
            'reactor': {
                'name': 'Tepkici',
                'emoji': '⚡',
                'title': 'The Reactor',
                'description': 'Hızlı tepki veren, tartışmalara girmekten çekinmeyen bir kullanıcısın.',
                'characteristics': [
                    'Yüksek yanıt oranı',
                    'Tartışmalara aktif katılım',
                    'Anlık tepkiler ve yorumlar'
                ]
            },
            'broadcaster': {
                'name': 'Yayıncı',
                'emoji': '📢',
                'title': 'The Broadcaster',
                'description': 'Düşüncelerini dünyayla paylaşan, monolog seven bir kullanıcısın.',
                'characteristics': [
                    'Çok tweet ama az yanıt',
                    'Kendi düşüncelerini yayınlıyorsun',
                    'Etkileşim almaktan çok paylaşmayı seviyorsun'
                ]
            },
            'engager': {
                'name': 'Sosyalleşen',
                'emoji': '🤝',
                'title': 'The Engager',
                'description': 'Karşılıklı etkileşimi seven, ağını güçlü tutan bir kullanıcısın.',
                'characteristics': [
                    'Yüksek karşılıklı etkileşim',
                    'Güçlü sosyal bağlar',
                    'Dengeli tweet ve yanıt oranı'
                ]
            },
            'marathoner': {
                'name': 'Maraton Koşucusu',
                'emoji': '🏃',
                'title': 'The Marathoner',
                'description': 'Bazen duramayan, hızla arka arkaya tweet atan bir kullanıcısın.',
                'characteristics': [
                    'Düşünce akış dönemleri',
                    'Yoğun aktivite patlamaları',
                    'Zamanında kesilemeyen tweet zincirleri'
                ]
            }
        }
    
    def assign_personality(self, all_metrics: Dict) -> Dict:
        """
        Assign personality archetype based on all metrics
        
        Args:
            all_metrics: Dictionary containing all calculated metrics
            
        Returns:
            Dictionary with assigned archetype and reasoning
        """
        scores = {}
        reasoning = []
        
        # Extract key metrics
        total_tweets = all_metrics.get('metrics', {}).get('total_tweets', 0)
        engagement = all_metrics.get('metrics', {}).get('engagement', {})
        total_likes = engagement.get('total_likes', 0)
        
        network = all_metrics.get('network', {})
        bestie = network.get('twitter_bestie')
        
        content = all_metrics.get('content', {})
        hashtags = content.get('top_hashtags', [])
        
        timing = all_metrics.get('timing', {})
        marathons = timing.get('tweet_marathons', [])
        
        # Calculate ratios
        like_per_tweet = total_likes / total_tweets if total_tweets > 0 else 0
        
        # Count replies (approximate from network data)
        reply_count = 0
        if bestie:
            reply_count = bestie.get('interaction_count', 0)
        
        reply_per_tweet = reply_count / total_tweets if total_tweets > 0 else 0
        
        # THE LURKER: High like ratio, low tweet count, low reply ratio
        lurker_score = 0
        if like_per_tweet > 50 and reply_per_tweet < 0.1:
            lurker_score = 10
            reasoning.append("Beğeni/Tweet oranı çok yüksek ama yanıt oranı düşük")
        elif total_tweets < 50:
            lurker_score = 5
            reasoning.append("Az tweet atıyorsun")
        
        scores['lurker'] = lurker_score
        
        # THE PUNDIT: Politics/serious topics in hashtags
        pundit_score = 0
        serious_topics = sum(
            1 for h in hashtags
            if h.get('category') in ['Siyaset', 'Teknoloji']
        )
        if serious_topics >= 3:
            pundit_score = 10
            reasoning.append("Siyaset ve ciddi konulara odaklanıyorsun")
        elif serious_topics >= 1:
            pundit_score = 5
        
        scores['pundit'] = pundit_score
        
        # THE REACTOR: High reply ratio
        reactor_score = 0
        if reply_per_tweet > 2:
            reactor_score = 10
            reasoning.append("Çok fazla yanıt veriyorsun")
        elif reply_per_tweet > 1:
            reactor_score = 5
        
        # High blocks/mutes also indicate reactor
        blocks_mutes = network.get('blocks_mutes', {})
        if blocks_mutes.get('total', 0) > 20:
            reactor_score += 5
            reasoning.append("Yüksek blok/susturma sayısı")
        
        scores['reactor'] = reactor_score
        
        # THE BROADCASTER: High tweet count, low reply ratio
        broadcaster_score = 0
        if total_tweets > 200 and reply_per_tweet < 0.5:
            broadcaster_score = 10
            reasoning.append("Çok tweet atıyor ama az yanıt veriyorsun")
        elif total_tweets > 100:
            broadcaster_score = 5
        
        scores['broadcaster'] = broadcaster_score
        
        # THE ENGAGER: Has strong bestie connection
        engager_score = 0
        if bestie and bestie.get('interaction_count', 0) > 30:
            engager_score = 10
            reasoning.append("Güçlü karşılıklı etkileşimler kuruyorsun")
        elif bestie:
            engager_score = 5
        
        scores['engager'] = engager_score
        
        # THE MARATHONER: Has tweet marathons
        marathoner_score = 0
        if len(marathons) >= 2:
            marathoner_score = 10
            reasoning.append(f"{len(marathons)} tweet maratonu yaptın")
        elif len(marathons) == 1:
            marathoner_score = 5
        
        scores['marathoner'] = marathoner_score
        
        # Determine winner (highest score)
        if not scores or max(scores.values()) == 0:
            # Default to broadcaster if no clear winner
            archetype_key = 'broadcaster'
        else:
            archetype_key = max(scores, key=scores.get)
        
        archetype = self.archetypes[archetype_key]
        
        return {
            'archetype': archetype_key,
            'name': archetype['name'],
            'emoji': archetype['emoji'],
            'title': archetype['title'],
            'description': archetype['description'],
            'characteristics': archetype['characteristics'],
            'scores': scores,
            'reasoning': reasoning[:3]  # Top 3 reasons
        }

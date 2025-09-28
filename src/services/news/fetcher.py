import requests
import os
from typing import List, Dict, Optional
import logging
from datetime import datetime, timedelta
from src.services.content.strategy import ContentStrategy

logger = logging.getLogger(__name__)

class NewsFetcher:
    def __init__(self):
        self.api_key = os.getenv('NEWSAPI_KEY')
        self.base_url = "https://newsapi.org/v2"
        self.content_strategy = ContentStrategy()

        if not self.api_key:
            raise ValueError("NewsAPI key not found in environment variables")

    def _fetch_articles_with_timeframe(self, query: str, limit: int, days_back: Optional[int] = None) -> List[Dict]:
        """Helper method to fetch articles with specific timeframe"""
        try:
            params = {
                'q': query,
                'language': 'en',
                'sortBy': 'publishedAt',
                'pageSize': limit * 2,
                'apiKey': self.api_key
            }
            
            # Add date filter only if days_back is specified
            if days_back is not None:
                from_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
                params['from'] = from_date
                logger.info(f"Searching for articles from last {days_back} days with query: {query[:100]}...")
            else:
                logger.info(f"Searching for all available articles with query: {query[:100]}...")

            response = requests.get(f"{self.base_url}/everything", params=params)
            response.raise_for_status()

            data = response.json()

            if data['status'] == 'ok':
                articles = []
                for article in data['articles']:
                    # Filter out articles with missing content or [Removed] content
                    if (article.get('description') and 
                        article.get('content') and 
                        '[Removed]' not in article.get('content', '') and
                        article.get('title') and
                        article.get('url') and
                        self.validate_article_quality(article)):

                        processed_article = {
                            'title': article['title'],
                            'description': article['description'],
                            'content': article['content'],
                            'url': article['url'],
                            'published_at': article['publishedAt'],
                            'source': article['source']['name'],
                            'author': article.get('author', 'Unknown'),
                            'url_to_image': article.get('urlToImage')
                        }
                        articles.append(processed_article)

                return articles[:limit]  # Return only requested number
            else:
                logger.error(f"NewsAPI error: {data.get('message', 'Unknown error')}")
                return []

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching news: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error fetching news: {e}")
            return []

    def fetch_ai_articles(self, limit: int = 5, custom_keywords: List[str] = None) -> List[Dict]:
        """Fetch articles about Artificial Intelligence with fallback mechanism"""
        try:
            # الحصول على استراتيجية المحتوى لليوم
            today_content = self.content_strategy.get_daily_content(datetime.now())
            enhanced_keywords = self.content_strategy.get_enhanced_keywords(today_content)

            # بناء استعلام محسّن بناءً على الموضوع اليومي
            base_query = 'artificial intelligence OR machine learning OR AI'

            # Use custom keywords if provided, otherwise use default
            if custom_keywords:
                query = ' OR '.join(custom_keywords[:5])  # Limit to 5 keywords
            else:
                query = base_query

            # إضافة كلمات مفتاحية خاصة بالموضوع
            specific_keywords = enhanced_keywords[:3]  # أفضل 3 كلمات
            if specific_keywords:
                topic_query = ' OR '.join([f'"{kw}"' for kw in specific_keywords])
                query = f'({query}) AND ({topic_query})'
            else:
                query = base_query

            # Fallback mechanism: Try different time periods
            timeframes = [7, 30, 90, None]  # 7 days, 30 days, 90 days, all time
            
            for timeframe in timeframes:
                articles = self._fetch_articles_with_timeframe(query, limit, timeframe)
                
                if articles:
                    timeframe_desc = f"last {timeframe} days" if timeframe else "all available time"
                    logger.info(f"Found {len(articles)} AI articles from {timeframe_desc}")
                    return articles
                else:
                    timeframe_desc = f"last {timeframe} days" if timeframe else "all available time"
                    logger.warning(f"No articles found in {timeframe_desc}, trying wider timeframe...")

            # If still no articles with enhanced query, try basic query
            logger.warning("No articles found with enhanced query, trying basic AI query...")
            for timeframe in [None]:  # Try all time with basic query
                articles = self._fetch_articles_with_timeframe(base_query, limit, timeframe)
                if articles:
                    logger.info(f"Found {len(articles)} AI articles with basic query")
                    return articles

            logger.error("Unable to find any AI articles with any query or timeframe")
            return []

        except Exception as e:
            logger.error(f"Unexpected error in fetch_ai_articles: {e}")
            return []

    def fetch_specific_topic(self, topic: str, limit: int = 3) -> List[Dict]:
        """Fetch articles about a specific AI-related topic"""
        try:
            from_date = (datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d')

            params = {
                'q': f'"{topic}" AND (artificial intelligence OR AI)',
                'language': 'en',
                'sortBy': 'publishedAt',
                'from': from_date,
                'pageSize': limit,
                'apiKey': self.api_key
            }

            response = requests.get(f"{self.base_url}/everything", params=params)
            response.raise_for_status()

            data = response.json()

            if data['status'] == 'ok':
                articles = []
                for article in data['articles']:
                    if (article.get('description') and 
                        article.get('content') and 
                        '[Removed]' not in article.get('content', '')):

                        processed_article = {
                            'title': article['title'],
                            'description': article['description'],
                            'content': article['content'],
                            'url': article['url'],
                            'published_at': article['publishedAt'],
                            'source': article['source']['name'],
                            'author': article.get('author', 'Unknown'),
                            'url_to_image': article.get('urlToImage')
                        }
                        articles.append(processed_article)

                logger.info(f"Fetched {len(articles)} articles for topic: {topic}")
                return articles
            else:
                logger.error(f"NewsAPI error for topic {topic}: {data.get('message')}")
                return []

        except Exception as e:
            logger.error(f"Error fetching articles for topic {topic}: {e}")
            return []

    def get_trending_ai_topics(self) -> List[str]:
        """Get trending AI-related topics"""
        trending_topics = [
            "ChatGPT",
            "Machine Learning",
            "Neural Networks",
            "Computer Vision",
            "Natural Language Processing",
            "AI Ethics",
            "Autonomous Vehicles",
            "AI in Healthcare",
            "Robotics",
            "AI Startups"
        ]
        return trending_topics

    def validate_article_quality(self, article: Dict) -> bool:
        """Validate if an article meets quality standards"""
        # Check if article has sufficient content
        content = article.get('content', '')
        description = article.get('description', '')

        # Article should have reasonable length
        if len(content) < 100 or len(description) < 50:
            return False

        # Check for spam indicators
        spam_indicators = ['[Removed]', 'Click here', 'Subscribe now', 'Ad:']
        for indicator in spam_indicators:
            if indicator.lower() in content.lower():
                return False

        # Must have a valid URL
        if not article.get('url') or 'http' not in article.get('url', ''):
            return False

        return True
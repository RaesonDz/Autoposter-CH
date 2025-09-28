import requests
import os
import logging
from typing import Optional, Dict, List
import random
from src.services.content.strategy import ContentStrategy
from datetime import datetime

logger = logging.getLogger(__name__)


class ImageGenerator:

    def __init__(self):
        self.api_key = os.getenv('UNSPLASH_API_KEY')
        self.base_url = "https://api.unsplash.com"
        self.content_strategy = ContentStrategy()

        if not self.api_key:
            logger.warning(
                "Unsplash API key not found in environment variables")
            raise ValueError(
                "Unsplash API key not found in environment variables")

        self.headers = {'Authorization': f'Client-ID {self.api_key}'}

    def search_relevant_image(self, article_data: Dict) -> Optional[Dict]:
        """Search for relevant images based on article content and content strategy"""
        try:
            title = article_data.get('title', '')
            content = article_data.get('content', '')

            # الحصول على استراتيجية المحتوى لليوم
            today_content = self.content_strategy.get_daily_content(
                datetime.now())

            # استخدام كلمات مفتاحية محسّنة من استراتيجية المحتوى
            strategic_keywords = today_content.get('keywords', [])
            image_category = today_content.get('image_category', 'technology')

            # دمج الكلمات المفتاحية الاستراتيجية مع كلمات المقال
            article_keywords = self._extract_keywords(title, content)

            # ترتيب أولوية البحث: استراتيجية المحتوى أولاً
            priority_terms = strategic_keywords[:3] + article_keywords[:2]

            # البحث بالكلمات ذات الأولوية
            for term in priority_terms:
                image_data = self._search_unsplash(term)
                if image_data:
                    logger.info(f"Found strategic image for term: {term}")
                    return image_data

            # البحث بفئة الصورة المحددة من الاستراتيجية
            if image_category in self.content_strategy.image_keywords:
                category_keywords = self.content_strategy.image_keywords[
                    image_category]
                for term in category_keywords:
                    image_data = self._search_unsplash(term)
                    if image_data:
                        logger.info(f"Found category image for term: {term}")
                        return image_data

            # Fallback to generic AI images
            fallback_terms = [
                "artificial intelligence", "technology", "computer science",
                "innovation", "digital technology"
            ]

            for term in fallback_terms:
                image_data = self._search_unsplash(term)
                if image_data:
                    logger.info(f"Found fallback image for term: {term}")
                    return image_data

            logger.warning("No suitable images found")
            return None

        except Exception as e:
            logger.error(f"Error searching for relevant image: {e}")
            return None

    def _search_unsplash(self,
                         query: str,
                         per_page: int = 10) -> Optional[Dict]:
        """Search Unsplash for images"""
        try:
            params = {
                'query': query,
                'per_page': per_page,
                'orientation': 'landscape',
                'content_filter': 'high',
                'order_by': 'relevant'
            }

            response = requests.get(f"{self.base_url}/search/photos",
                                    headers=self.headers,
                                    params=params)
            response.raise_for_status()

            data = response.json()

            if data['results']:
                # Select a random image from the results
                selected_image = random.choice(data['results'])

                image_data = {
                    'id':
                    selected_image['id'],
                    'url':
                    selected_image['urls']['regular'],
                    'download_url':
                    selected_image['urls']['full'],
                    'thumb_url':
                    selected_image['urls']['thumb'],
                    'description':
                    selected_image.get('description', ''),
                    'alt_description':
                    selected_image.get('alt_description', ''),
                    'photographer':
                    selected_image['user']['name'],
                    'photographer_url':
                    selected_image['user']['links']['html'],
                    'download_location':
                    selected_image['links']['download_location']
                }

                # Trigger download tracking (required by Unsplash API)
                self._track_download(image_data['download_location'])

                return image_data

            return None

        except requests.exceptions.RequestException as e:
            logger.error(f"Error searching Unsplash: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error in Unsplash search: {e}")
            return None

    def _track_download(self, download_location: str):
        """Track image download as required by Unsplash API"""
        try:
            response = requests.get(download_location, headers=self.headers)
            response.raise_for_status()
            logger.info("Download tracked successfully")
        except Exception as e:
            logger.error(f"Error tracking download: {e}")

    def _extract_keywords(self, title: str, content: str) -> List[str]:
        """Extract relevant keywords for image search"""
        # AI and technology related keywords
        ai_keywords = [
            "artificial intelligence", "machine learning", "neural network",
            "deep learning", "computer vision", "natural language processing",
            "robotics", "automation", "algorithm", "data science"
        ]

        # Extract keywords from title and content
        text = (title + " " + content).lower()
        found_keywords = []

        # Check for AI keywords in the text
        for keyword in ai_keywords:
            if keyword in text:
                found_keywords.append(keyword)

        # Add some generic terms
        generic_terms = [
            "technology", "innovation", "digital", "future", "science"
        ]

        # Combine and prioritize
        search_terms = found_keywords + generic_terms

        # Remove duplicates while preserving order
        seen = set()
        unique_terms = []
        for term in search_terms:
            if term not in seen:
                seen.add(term)
                unique_terms.append(term)

        return unique_terms[:5]  # Return top 5 terms

    def download_image(self, image_url: str, save_path: str) -> bool:
        """Download image from URL and save to local path"""
        try:
            response = requests.get(image_url, stream=True)
            response.raise_for_status()

            with open(save_path, 'wb') as file:
                for chunk in response.iter_content(chunk_size=8192):
                    file.write(chunk)

            logger.info(f"Image downloaded successfully to {save_path}")
            return True

        except Exception as e:
            logger.error(f"Error downloading image: {e}")
            return False

    def get_curated_ai_images(self) -> List[Dict]:
        """Get curated AI-related images"""
        try:
            # Use curated collections related to technology and AI
            collections = [
                '3816141',  # Technology collection
                '1319040',  # Innovation collection
                '1065396',  # Future collection
            ]

            all_images = []

            for collection_id in collections:
                response = requests.get(
                    f"{self.base_url}/collections/{collection_id}/photos",
                    headers=self.headers,
                    params={'per_page': 5})
                response.raise_for_status()

                photos = response.json()
                all_images.extend(photos)

            # Process and return image data
            processed_images = []
            for photo in all_images:
                image_data = {
                    'id': photo['id'],
                    'url': photo['urls']['regular'],
                    'download_url': photo['urls']['full'],
                    'thumb_url': photo['urls']['thumb'],
                    'description': photo.get('description', ''),
                    'photographer': photo['user']['name'],
                    'photographer_url': photo['user']['links']['html']
                }
                processed_images.append(image_data)

            return processed_images

        except Exception as e:
            logger.error(f"Error getting curated AI images: {e}")
            return []

    def get_random_image(self, keyword="artificial intelligence"):
        """الحصول على صورة عشوائية"""
        try:
            images = self._search_unsplash(keyword, 1)
            if images:
                return {
                    'url': images[0]['url'],
                    'description': images[0]['description'],
                    'photographer': images[0]['photographer']
                }
            return None
        except Exception as e:
            logger.error(f"Error getting random image: {e}")
            return None

    def get_random_ai_image(self):
        """الحصول على صورة عشوائية للذكاء الاصطناعي"""
        try:
            ai_keywords = [
                "artificial intelligence",
                "machine learning",
                "neural networks",
                "robotics",
                "automation",
                "deep learning",
                "computer vision",
                "data science"
            ]

            import random
            keyword = random.choice(ai_keywords)
            return self.get_random_image(keyword)
        except Exception as e:
            logger.error(f"Error getting random AI image: {e}")
            return None

    def search_images_by_keyword(self, keyword, limit=5):
        """البحث عن صور بكلمة مفتاحية"""
        try:
            return self._search_unsplash(keyword, limit)
        except Exception as e:
            logger.error(f"Error searching images by keyword: {e}")
            return []
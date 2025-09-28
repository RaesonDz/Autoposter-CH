import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)

class ArticleStorage:
    def __init__(self, db_path: str = "articles.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the SQLite database with required tables"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create articles table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS articles (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        url TEXT UNIQUE NOT NULL,
                        original_content TEXT,
                        translated_content TEXT,
                        enhanced_content TEXT,
                        image_url TEXT,
                        telegram_post_id TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        published_at TIMESTAMP
                    )
                ''')
                
                # Create settings table for bot configuration
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS settings (
                        key TEXT PRIMARY KEY,
                        value TEXT NOT NULL,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Create channel statistics table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS channel_stats (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        date TEXT NOT NULL,
                        posts_count INTEGER DEFAULT 0,
                        total_views INTEGER DEFAULT 0,
                        total_forwards INTEGER DEFAULT 0,
                        total_reactions INTEGER DEFAULT 0,
                        engagement_rate REAL DEFAULT 0.0,
                        best_post_id TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        UNIQUE(date)
                    )
                ''')
                
                # Create channel settings table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS channel_settings (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        setting_name TEXT UNIQUE NOT NULL,
                        setting_value TEXT NOT NULL,
                        setting_type TEXT DEFAULT 'string',
                        description TEXT,
                        is_active BOOLEAN DEFAULT TRUE,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Insert default channel settings
                cursor.execute('''
                    INSERT OR IGNORE INTO channel_settings 
                    (setting_name, setting_value, setting_type, description) VALUES
                    ('auto_publish_enabled', 'true', 'boolean', 'Enable automatic publishing'),
                    ('publish_interval_hours', '24', 'integer', 'Hours between automatic posts'),
                    ('max_content_length', '3000', 'integer', 'Maximum content length for posts'),
                    ('include_source_url', 'true', 'boolean', 'Include source URL in posts'),
                    ('use_hashtags', 'true', 'boolean', 'Include hashtags in posts'),
                    ('image_generation_enabled', 'true', 'boolean', 'Generate images for articles'),
                    ('content_enhancement_enabled', 'true', 'boolean', 'Enhance article content'),
                    ('analytics_enabled', 'true', 'boolean', 'Enable content analytics tracking')
                ''')
                
                conn.commit()
                logger.info("Database initialized successfully")
                
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            raise
    
    def is_article_published(self, url: str) -> bool:
        """Check if an article has already been published"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM articles WHERE url = ?", (url,))
                count = cursor.fetchone()[0]
                return count > 0
        except Exception as e:
            logger.error(f"Error checking if article is published: {e}")
            return False
    
    def save_article(self, article_data: Dict) -> Optional[int]:
        """Save a new article to the database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO articles (
                        title, url, original_content, translated_content, 
                        enhanced_content, image_url, telegram_post_id, published_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    article_data.get('title'),
                    article_data.get('url'),
                    article_data.get('original_content'),
                    article_data.get('translated_content'),
                    article_data.get('enhanced_content'),
                    article_data.get('image_url'),
                    article_data.get('telegram_post_id'),
                    datetime.now()
                ))
                conn.commit()
                logger.info(f"Article saved with ID: {cursor.lastrowid}")
                return cursor.lastrowid
        except Exception as e:
            logger.error(f"Error saving article: {e}")
            return None
    
    def get_recent_articles(self, limit: int = 10) -> List[Dict]:
        """Get recent articles from the database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, title, url, published_at, telegram_post_id
                    FROM articles 
                    ORDER BY published_at DESC 
                    LIMIT ?
                ''', (limit,))
                
                rows = cursor.fetchall()
                articles = []
                for row in rows:
                    articles.append({
                        'id': row[0],
                        'title': row[1],
                        'url': row[2],
                        'published_at': row[3],
                        'telegram_post_id': row[4]
                    })
                return articles
        except Exception as e:
            logger.error(f"Error getting recent articles: {e}")
            return []
    
    def get_setting(self, key: str) -> Optional[str]:
        """Get a setting value"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
                result = cursor.fetchone()
                return result[0] if result else None
        except Exception as e:
            logger.error(f"Error getting setting {key}: {e}")
            return None
    
    def set_setting(self, key: str, value: str) -> bool:
        """Set a setting value"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO settings (key, value, updated_at)
                    VALUES (?, ?, CURRENT_TIMESTAMP)
                ''', (key, value))
                conn.commit()
                logger.info(f"Setting {key} updated")
                return True
        except Exception as e:
            logger.error(f"Error setting {key}: {e}")
            return False
    
    def get_stats(self) -> Dict:
        """Get statistics about published articles"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Total articles
                cursor.execute("SELECT COUNT(*) FROM articles")
                total_articles = cursor.fetchone()[0]
                
                # Articles published today
                cursor.execute('''
                    SELECT COUNT(*) FROM articles 
                    WHERE DATE(published_at) = DATE('now')
                ''')
                today_articles = cursor.fetchone()[0]
                
                # Articles published this week
                cursor.execute('''
                    SELECT COUNT(*) FROM articles 
                    WHERE published_at >= DATE('now', '-7 days')
                ''')
                week_articles = cursor.fetchone()[0]
                
                return {
                    'total_articles': total_articles,
                    'today_articles': today_articles,
                    'week_articles': week_articles
                }
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            return {
                'total_articles': 0,
                'today_articles': 0,
                'week_articles': 0
            }
    
    # Channel Statistics Methods
    def save_daily_stats(self, date: str, stats_data: Dict) -> bool:
        """Save daily channel statistics"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO channel_stats 
                    (date, posts_count, total_views, total_forwards, total_reactions, 
                     engagement_rate, best_post_id) 
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    date,
                    stats_data.get('posts_count', 0),
                    stats_data.get('total_views', 0),
                    stats_data.get('total_forwards', 0),
                    stats_data.get('total_reactions', 0),
                    stats_data.get('engagement_rate', 0.0),
                    stats_data.get('best_post_id')
                ))
                conn.commit()
                logger.info(f"Daily stats saved for {date}")
                return True
        except Exception as e:
            logger.error(f"Error saving daily stats: {e}")
            return False
    
    def get_channel_stats(self, days: int = 30) -> List[Dict]:
        """Get channel statistics for the last N days"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT date, posts_count, total_views, total_forwards, 
                           total_reactions, engagement_rate, best_post_id
                    FROM channel_stats 
                    ORDER BY date DESC 
                    LIMIT ?
                ''', (days,))
                
                rows = cursor.fetchall()
                stats = []
                for row in rows:
                    stats.append({
                        'date': row[0],
                        'posts_count': row[1],
                        'total_views': row[2],
                        'total_forwards': row[3],
                        'total_reactions': row[4],
                        'engagement_rate': row[5],
                        'best_post_id': row[6]
                    })
                return stats
        except Exception as e:
            logger.error(f"Error getting channel stats: {e}")
            return []
    
    def get_weekly_summary(self) -> Dict:
        """Get weekly summary of channel performance"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT 
                        SUM(posts_count) as total_posts,
                        SUM(total_views) as total_views,
                        SUM(total_forwards) as total_forwards,
                        SUM(total_reactions) as total_reactions,
                        AVG(engagement_rate) as avg_engagement
                    FROM channel_stats 
                    WHERE date >= DATE('now', '-7 days')
                ''')
                
                row = cursor.fetchone()
                if row:
                    return {
                        'total_posts': row[0] or 0,
                        'total_views': row[1] or 0,
                        'total_forwards': row[2] or 0,
                        'total_reactions': row[3] or 0,
                        'avg_engagement': round(row[4] or 0.0, 2)
                    }
                return {}
        except Exception as e:
            logger.error(f"Error getting weekly summary: {e}")
            return {}
    
    # Channel Settings Methods
    def get_channel_setting(self, setting_name: str) -> Optional[str]:
        """Get a channel setting value"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT setting_value FROM channel_settings 
                    WHERE setting_name = ? AND is_active = TRUE
                ''', (setting_name,))
                result = cursor.fetchone()
                return result[0] if result else None
        except Exception as e:
            logger.error(f"Error getting channel setting {setting_name}: {e}")
            return None
    
    def set_channel_setting(self, setting_name: str, setting_value: str, setting_type: str = 'string') -> bool:
        """Set a channel setting value"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO channel_settings 
                    (setting_name, setting_value, setting_type, updated_at)
                    VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                ''', (setting_name, setting_value, setting_type))
                conn.commit()
                logger.info(f"Channel setting {setting_name} updated")
                return True
        except Exception as e:
            logger.error(f"Error setting channel setting {setting_name}: {e}")
            return False
    
    def get_all_channel_settings(self) -> Dict:
        """Get all active channel settings"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT setting_name, setting_value, setting_type 
                    FROM channel_settings 
                    WHERE is_active = TRUE
                ''')
                
                settings = {}
                for row in cursor.fetchall():
                    setting_name, setting_value, setting_type = row
                    
                    # Convert value based on type
                    if setting_type == 'boolean':
                        settings[setting_name] = setting_value.lower() == 'true'
                    elif setting_type == 'integer':
                        settings[setting_name] = int(setting_value)
                    elif setting_type == 'float':
                        settings[setting_name] = float(setting_value)
                    else:
                        settings[setting_name] = setting_value
                        
                return settings
        except Exception as e:
            logger.error(f"Error getting all channel settings: {e}")
            return {}
    
    def delete_channel_setting(self, setting_name: str) -> bool:
        """Delete a channel setting"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE channel_settings 
                    SET is_active = FALSE, updated_at = CURRENT_TIMESTAMP
                    WHERE setting_name = ?
                ''', (setting_name,))
                conn.commit()
                logger.info(f"Channel setting {setting_name} deleted")
                return True
        except Exception as e:
            logger.error(f"Error deleting channel setting {setting_name}: {e}")
            return False

from datetime import datetime, timedelta
from typing import Dict, List
import json
import sqlite3
from src.services.content.strategy import ContentStrategy
from src.core.database.storage import ArticleStorage
import logging

logger = logging.getLogger(__name__)

class ContentAnalytics:
    def __init__(self):
        self.content_strategy = ContentStrategy()
        self.db_path = "content_analytics.db"
        self.article_storage = ArticleStorage()
        self._init_database()

    def _init_database(self):
        """تهيئة قاعدة البيانات للتحليلات"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS content_performance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT,
                    topic TEXT,
                    week_theme TEXT,
                    month_theme TEXT,
                    telegram_post_id TEXT,
                    keywords TEXT,
                    image_category TEXT,
                    engagement_score REAL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            conn.commit()
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
        finally:
            conn.close()

    def log_content_performance(self, content_data: Dict, telegram_post_id: str):
        """تسجيل أداء المحتوى"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            today_content = self.content_strategy.get_daily_content(datetime.now())

            cursor.execute("""
                INSERT INTO content_performance 
                (date, topic, week_theme, month_theme, telegram_post_id, keywords, image_category)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                datetime.now().strftime('%Y-%m-%d'),
                today_content['topic'],
                today_content['week_theme'],
                today_content['month'],
                telegram_post_id,
                ','.join(today_content['keywords']),
                today_content['image_category']
            ))

            conn.commit()
            logger.info(f"Content performance logged for post: {telegram_post_id}")
        except Exception as e:
            logger.error(f"Error logging content performance: {e}")
        finally:
            conn.close()

    def get_content_calendar(self, days: int = 7) -> List[Dict]:
        """الحصول على تقويم المحتوى للأيام القادمة"""
        calendar = []
        day_names = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']

        try:
            for i in range(days):
                date = datetime.now() + timedelta(days=i)
                daily_content = self.content_strategy.get_daily_content(date)

                calendar.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'day_name': day_names[date.weekday()],
                    'topic': daily_content['topic'],
                    'week_theme': daily_content['week_theme'],
                    'month': daily_content['month'],
                    'keywords': daily_content['keywords'][:5],  # أفضل 5 كلمات
                    'image_category': daily_content['image_category']
                })
        except Exception as e:
            logger.error(f"Error getting content calendar: {e}")

        return calendar

    def get_weekly_report(self, week_start: datetime = None) -> Dict:
        """إنشاء تقرير أسبوعي"""
        if not week_start:
            week_start = datetime.now() - timedelta(days=datetime.now().weekday())

        week_end = week_start + timedelta(days=6)

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # احصائيات الأسبوع
            cursor.execute("""
                SELECT COUNT(*), AVG(engagement_score), week_theme
                FROM content_performance 
                WHERE date >= ? AND date <= ?
                GROUP BY week_theme
                ORDER BY COUNT(*) DESC
                LIMIT 1
            """, (week_start.strftime('%Y-%m-%d'), week_end.strftime('%Y-%m-%d')))

            week_stats = cursor.fetchone()

            # المواضيع المنشورة
            cursor.execute("""
                SELECT topic FROM content_performance 
                WHERE date >= ? AND date <= ?
            """, (week_start.strftime('%Y-%m-%d'), week_end.strftime('%Y-%m-%d')))

            topics = [row[0] for row in cursor.fetchall()]

            # الكلمات المفتاحية
            cursor.execute("""
                SELECT keywords FROM content_performance 
                WHERE date >= ? AND date <= ?
            """, (week_start.strftime('%Y-%m-%d'), week_end.strftime('%Y-%m-%d')))

            all_keywords = []
            for row in cursor.fetchall():
                if row[0]:
                    all_keywords.extend(row[0].split(','))

            conn.close()

            return {
                'week_start': week_start.strftime('%Y-%m-%d'),
                'theme': week_stats[2] if week_stats else 'غير محدد',
                'posts_published': week_stats[0] if week_stats else 0,
                'average_engagement': week_stats[1] if week_stats else 0.0,
                'topics_covered': topics,
                'keywords_used': list(set(all_keywords))
            }

        except Exception as e:
            logger.error(f"Error getting weekly report: {e}")
            return {
                'week_start': week_start.strftime('%Y-%m-%d'),
                'theme': 'غير محدد',
                'posts_published': 0,
                'average_engagement': 0.0,
                'topics_covered': [],
                'keywords_used': []
            }

    def get_monthly_insights(self, month: int = None) -> Dict:
        """رؤى شهرية للمحتوى"""
        if not month:
            month = datetime.now().month

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # تحليل الموضوعات الأكثر نجاحاً
            cursor.execute("""
                SELECT topic, AVG(engagement_score), COUNT(*)
                FROM content_performance 
                WHERE strftime('%m', date) = ?
                GROUP BY topic
                ORDER BY AVG(engagement_score) DESC
            """, (f"{month:02d}",))

            topic_performance = cursor.fetchall()

            # تحليل أداء فئات الصور
            cursor.execute("""
                SELECT image_category, AVG(engagement_score), COUNT(*)
                FROM content_performance 
                WHERE strftime('%m', date) = ?
                GROUP BY image_category
                ORDER BY AVG(engagement_score) DESC
            """, (f"{month:02d}",))

            image_performance = cursor.fetchall()
            conn.close()

            return {
                'month': month,
                'top_topics': topic_performance[:5],
                'best_image_categories': image_performance[:5],
                'recommendations': self._generate_recommendations(topic_performance, image_performance)
            }

        except Exception as e:
            logger.error(f"Error getting monthly insights: {e}")
            return {
                'month': month,
                'top_topics': [],
                'best_image_categories': [],
                'recommendations': ['تعذر الحصول على بيانات هذا الشهر']
            }

    def _generate_recommendations(self, topic_perf: List, image_perf: List) -> List[str]:
        """إنتاج توصيات لتحسين المحتوى"""
        recommendations = []

        try:
            if topic_perf and len(topic_perf) > 0:
                best_topic = topic_perf[0]
                recommendations.append(f"الموضوع الأكثر تفاعلاً: {best_topic[0]} - ركز على مواضيع مشابهة")

            if image_perf and len(image_perf) > 0:
                best_image_cat = image_perf[0]
                recommendations.append(f"فئة الصور الأفضل: {best_image_cat[0]} - استخدم المزيد من هذا النوع")

            recommendations.extend([
                "انشر في الأوقات التي تحقق أفضل تفاعل",
                "استخدم الهاشتاغات الأكثر رواجاً في مجالك",
                "حافظ على تنوع المحتوى لتجنب الملل"
            ])
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            recommendations = ["تعذر إنتاج التوصيات"]

        return recommendations

    def export_content_plan(self, days: int = 90) -> str:
        """تصدير خطة المحتوى إلى ملف JSON"""
        try:
            calendar = self.get_content_calendar(days)

            export_data = {
                'export_date': datetime.now().isoformat(),
                'total_days': days,
                'content_calendar': calendar,
                'summary': {
                    'total_topics': len(set(item['topic'] for item in calendar)),
                    'themes_covered': len(set(item['week_theme'] for item in calendar)),
                    'image_categories': len(set(item['image_category'] for item in calendar))
                }
            }

            filename = f"content_plan_{datetime.now().strftime('%Y%m%d')}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)

            logger.info(f"Content plan exported to: {filename}")
            return filename

        except Exception as e:
            logger.error(f"Error exporting content plan: {e}")
            return ""

    def get_performance_stats(self) -> Dict:
        """إحصائيات الأداء العامة"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # إجمالي المنشورات
            cursor.execute("SELECT COUNT(*) FROM content_performance")
            total_posts = cursor.fetchone()[0]

            # متوسط التفاعل
            cursor.execute("SELECT AVG(engagement_score) FROM content_performance")
            avg_engagement = cursor.fetchone()[0] or 0

            # منشورات هذا الشهر
            current_month = datetime.now().strftime('%Y-%m')
            cursor.execute("""
                SELECT COUNT(*) FROM content_performance 
                WHERE strftime('%Y-%m', date) = ?
            """, (current_month,))
            month_posts = cursor.fetchone()[0]

            conn.close()

            return {
                'total_posts': total_posts,
                'average_engagement': round(avg_engagement, 2),
                'month_posts': month_posts,
                'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }

        except Exception as e:
            logger.error(f"Error getting performance stats: {e}")
            return {
                'total_posts': 0,
                'average_engagement': 0,
                'month_posts': 0,
                'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
    
    # Enhanced Telegram Channel Analytics
    def get_channel_engagement_report(self) -> Dict:
        """تقرير شامل عن تفاعل القناة"""
        try:
            # Get stats from main storage
            weekly_summary = self.article_storage.get_weekly_summary()
            channel_stats = self.article_storage.get_channel_stats(7)
            
            # Calculate trends
            engagement_trend = self._calculate_engagement_trend(channel_stats)
            best_performing_content = self._get_best_performing_content()
            
            return {
                'weekly_summary': weekly_summary,
                'engagement_trend': engagement_trend,
                'best_content': best_performing_content,
                'recommendations': self._generate_channel_recommendations(weekly_summary, engagement_trend),
                'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
        except Exception as e:
            logger.error(f"Error generating channel engagement report: {e}")
            return {
                'error': 'تعذر إنشاء تقرير التفاعل',
                'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
    
    def _calculate_engagement_trend(self, stats: List[Dict]) -> Dict:
        """حساب اتجاه التفاعل"""
        if len(stats) < 2:
            return {'trend': 'insufficient_data', 'change_percentage': 0}
        
        try:
            latest_engagement = stats[0].get('engagement_rate', 0)
            previous_engagement = stats[1].get('engagement_rate', 0)
            
            if previous_engagement == 0:
                return {'trend': 'no_previous_data', 'change_percentage': 0}
            
            change_percentage = ((latest_engagement - previous_engagement) / previous_engagement) * 100
            
            if change_percentage > 10:
                trend = 'improving'
            elif change_percentage < -10:
                trend = 'declining'
            else:
                trend = 'stable'
            
            return {
                'trend': trend,
                'change_percentage': round(change_percentage, 2),
                'latest_rate': latest_engagement,
                'previous_rate': previous_engagement
            }
            
        except Exception as e:
            logger.error(f"Error calculating engagement trend: {e}")
            return {'trend': 'error', 'change_percentage': 0}
    
    def _get_best_performing_content(self) -> List[Dict]:
        """الحصول على أفضل المحتوى أداءً"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT telegram_post_id, topic, engagement_score, date
                FROM content_performance 
                ORDER BY engagement_score DESC 
                LIMIT 5
            """)
            
            results = []
            for row in cursor.fetchall():
                results.append({
                    'post_id': row[0],
                    'topic': row[1],
                    'engagement_score': row[2],
                    'date': row[3]
                })
            
            conn.close()
            return results
            
        except Exception as e:
            logger.error(f"Error getting best performing content: {e}")
            return []
    
    def _generate_channel_recommendations(self, weekly_summary: Dict, engagement_trend: Dict) -> List[str]:
        """إنشاء توصيات للقناة"""
        recommendations = []
        
        try:
            # توصيات بناءً على التفاعل
            if engagement_trend.get('trend') == 'declining':
                recommendations.extend([
                    "🔽 انخفض معدل التفاعل، جرب تنويع نوع المحتوى",
                    "📸 استخدم صور أكثر جاذبية",
                    "⏰ راجع أوقات النشر واختر الأوقات الأكثر نشاطاً"
                ])
            elif engagement_trend.get('trend') == 'improving':
                recommendations.extend([
                    "📈 التفاعل في تحسن، واصل على نفس الاستراتيجية",
                    "🎯 ركز على نوع المحتوى الحالي"
                ])
            
            # توصيات بناءً على الإحصائيات الأسبوعية
            if weekly_summary.get('total_posts', 0) < 3:
                recommendations.append("📝 زد من عدد المنشورات الأسبوعية لتحسين الوصول")
            
            if weekly_summary.get('avg_engagement', 0) > 0.05:
                recommendations.append("✨ معدل التفاعل ممتاز، حافظ على الجودة")
            
            # توصيات عامة
            recommendations.extend([
                "📊 تابع التحليلات بانتظام لتحسين الأداء",
                "🔗 استخدم الهاشتاغات المناسبة لزيادة الوصول",
                "👥 تفاعل مع التعليقات لبناء مجتمع قوي"
            ])
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            recommendations = ["تعذر إنشاء التوصيات"]
        
        return recommendations[:7]  # أفضل 7 توصيات
    
    def get_monthly_performance_report(self, month: int = None, year: int = None) -> Dict:
        """تقرير أداء شهري شامل"""
        if not month:
            month = datetime.now().month
        if not year:
            year = datetime.now().year
            
        try:
            # إحصائيات الشهر
            monthly_stats = self._get_monthly_stats(month, year)
            
            # مقارنة مع الشهر السابق
            prev_month = month - 1 if month > 1 else 12
            prev_year = year if month > 1 else year - 1
            prev_monthly_stats = self._get_monthly_stats(prev_month, prev_year)
            
            # تحليل التحسن
            improvements = self._calculate_monthly_improvements(monthly_stats, prev_monthly_stats)
            
            # أفضل أيام النشر
            best_days = self._get_best_publishing_days(month, year)
            
            return {
                'month': month,
                'year': year,
                'stats': monthly_stats,
                'improvements': improvements,
                'best_publishing_days': best_days,
                'insights': self._generate_monthly_insights(monthly_stats, improvements),
                'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
        except Exception as e:
            logger.error(f"Error generating monthly performance report: {e}")
            return {
                'error': 'تعذر إنشاء التقرير الشهري',
                'month': month,
                'year': year,
                'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
    
    def _get_monthly_stats(self, month: int, year: int) -> Dict:
        """إحصائيات شهر محدد"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            date_filter = f"{year}-{month:02d}"
            
            cursor.execute("""
                SELECT 
                    COUNT(*) as posts_count,
                    AVG(engagement_score) as avg_engagement,
                    MAX(engagement_score) as max_engagement,
                    MIN(engagement_score) as min_engagement
                FROM content_performance 
                WHERE strftime('%Y-%m', date) = ?
            """, (date_filter,))
            
            stats = cursor.fetchone()
            
            # احصائيات إضافية من قاعدة بيانات المقالات
            articles_stats = self.article_storage.get_stats()
            
            conn.close()
            
            return {
                'posts_count': stats[0] if stats else 0,
                'avg_engagement': round(stats[1] if stats and stats[1] else 0, 3),
                'max_engagement': stats[2] if stats else 0,
                'min_engagement': stats[3] if stats else 0,
                'total_articles': articles_stats.get('total_articles', 0)
            }
            
        except Exception as e:
            logger.error(f"Error getting monthly stats: {e}")
            return {}
    
    def _calculate_monthly_improvements(self, current: Dict, previous: Dict) -> Dict:
        """حساب التحسينات الشهرية"""
        if not current or not previous:
            return {'data_insufficient': True}
        
        try:
            improvements = {}
            
            # مقارنة عدد المنشورات
            posts_change = current.get('posts_count', 0) - previous.get('posts_count', 0)
            improvements['posts_change'] = {
                'value': posts_change,
                'percentage': (posts_change / max(previous.get('posts_count', 1), 1)) * 100
            }
            
            # مقارنة متوسط التفاعل
            current_eng = current.get('avg_engagement', 0)
            prev_eng = previous.get('avg_engagement', 0)
            eng_change = current_eng - prev_eng
            improvements['engagement_change'] = {
                'value': round(eng_change, 3),
                'percentage': (eng_change / max(prev_eng, 0.001)) * 100 if prev_eng > 0 else 0
            }
            
            return improvements
            
        except Exception as e:
            logger.error(f"Error calculating improvements: {e}")
            return {}
    
    def _get_best_publishing_days(self, month: int, year: int) -> List[str]:
        """أفضل أيام النشر في الشهر"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            date_filter = f"{year}-{month:02d}"
            
            cursor.execute("""
                SELECT strftime('%w', date) as day_of_week, AVG(engagement_score)
                FROM content_performance 
                WHERE strftime('%Y-%m', date) = ?
                GROUP BY strftime('%w', date)
                ORDER BY AVG(engagement_score) DESC
            """, (date_filter,))
            
            days_map = {
                '0': 'الأحد', '1': 'الاثنين', '2': 'الثلاثاء', '3': 'الأربعاء',
                '4': 'الخميس', '5': 'الجمعة', '6': 'السبت'
            }
            
            results = []
            for row in cursor.fetchall():
                day_num, avg_eng = row
                day_name = days_map.get(day_num, 'غير معروف')
                results.append(f"{day_name} (متوسط التفاعل: {avg_eng:.3f})")
            
            conn.close()
            return results[:3]  # أفضل 3 أيام
            
        except Exception as e:
            logger.error(f"Error getting best publishing days: {e}")
            return []
    
    def _generate_monthly_insights(self, stats: Dict, improvements: Dict) -> List[str]:
        """رؤى وتحليلات شهرية"""
        insights = []
        
        try:
            # تحليل عدد المنشورات
            posts_count = stats.get('posts_count', 0)
            if posts_count > 20:
                insights.append("🎯 عدد المنشورات ممتاز هذا الشهر")
            elif posts_count > 10:
                insights.append("📝 عدد مناسب من المنشورات")
            else:
                insights.append("⚠️ يمكن زيادة عدد المنشورات لتحسين الوصول")
            
            # تحليل التفاعل
            avg_engagement = stats.get('avg_engagement', 0)
            if avg_engagement > 0.1:
                insights.append("⭐ معدل تفاعل ممتاز")
            elif avg_engagement > 0.05:
                insights.append("👍 معدل تفاعل جيد")
            else:
                insights.append("📈 يمكن تحسين معدل التفاعل")
            
            # تحليل التحسينات
            if improvements.get('engagement_change', {}).get('percentage', 0) > 0:
                insights.append("📊 التفاعل في تحسن مقارنة بالشهر السابق")
            
            if improvements.get('posts_change', {}).get('value', 0) > 0:
                insights.append("📝 زيادة في النشاط مقارنة بالشهر السابق")
            
        except Exception as e:
            logger.error(f"Error generating insights: {e}")
            insights = ["تعذر إنشاء التحليلات"]
        
        return insights
    
    def update_post_engagement(self, telegram_post_id: str, engagement_data: Dict) -> bool:
        """تحديث بيانات التفاعل لمنشور محدد"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # حساب نقاط التفاعل
            engagement_score = self._calculate_engagement_score(engagement_data)
            
            cursor.execute("""
                UPDATE content_performance 
                SET engagement_score = ?
                WHERE telegram_post_id = ?
            """, (engagement_score, telegram_post_id))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Updated engagement for post {telegram_post_id}: {engagement_score}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating post engagement: {e}")
            return False
    
    def _calculate_engagement_score(self, engagement_data: Dict) -> float:
        """حساب نقاط التفاعل بناءً على البيانات"""
        try:
            views = engagement_data.get('views', 0)
            reactions = engagement_data.get('reactions', 0)
            forwards = engagement_data.get('forwards', 0)
            
            # وزن للتفاعلات المختلفة
            if views > 0:
                score = (reactions * 1.0 + forwards * 2.0) / views
            else:
                score = 0
            
            return min(score, 1.0)  # تحديد الحد الأقصى بـ 1.0
            
        except Exception as e:
            logger.error(f"Error calculating engagement score: {e}")
            return 0.0

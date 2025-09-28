import asyncio
import logging
import os
from typing import Dict, Optional, List
from datetime import datetime
from telegram import Bot
from telegram.error import TelegramError

logger = logging.getLogger(__name__)

class TelegramChannelPublisher:
    """خدمة النشر على قناة تليجرام مع معالجة الأخطاء المتقدمة"""

    def __init__(self):
        self.bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.channel_id = os.getenv('TELEGRAM_CHANNEL_ID')

        if not self.bot_token:
            raise ValueError("Telegram bot token not found in environment variables")

        if not self.channel_id:
            raise ValueError("Telegram channel ID not found in environment variables")

        self.bot = Bot(token=self.bot_token)
        self.published_posts = []  # تتبع المنشورات المنشورة

    async def publish_article(self, article_data: Dict) -> Optional[Dict]:
        """
        نشر مقال على قناة تليجرام مع النص والصورة

        Args:
            article_data: بيانات المقال (العنوان، المحتوى، الصورة، الروابط، الهاشتاغز)

        Returns:
            بيانات المنشور المنشور أو None في حالة الفشل
        """
        try:
            # تحضير المحتوى
            content = self._prepare_content(article_data)

            # نشر مع صورة إذا كانت متوفرة
            if article_data.get('image_url'):
                result = await self._publish_with_image(content, article_data['image_url'])
            else:
                result = await self._publish_text_only(content)

            if result:
                # تتبع المنشور
                post_data = {
                    'message_id': result.message_id,
                    'published_at': datetime.now(),
                    'article_title': article_data.get('title', ''),
                    'article_url': article_data.get('url', ''),
                    'channel_id': self.channel_id
                }
                self.published_posts.append(post_data)

                logger.info(f"Article published successfully to channel: {result.message_id}")
                return post_data

            return None

        except Exception as e:
            logger.error(f"Error publishing article to channel: {e}")
            return None

    def _prepare_content(self, article_data: Dict) -> str:
        """تحضير محتوى المنشور مع التنسيق والهاشتاغز"""
        try:
            title = article_data.get('enhanced_title', article_data.get('title', ''))
            content = article_data.get('enhanced_content', article_data.get('content', ''))
            url = article_data.get('url', '')
            hashtags = article_data.get('hashtags', [])

            # تنسيق المحتوى
            formatted_content = f"🤖 **{title}**\n\n"

            # إضافة المحتوى الأساسي
            if content:
                # تحديد طول المحتوى المناسب لتليجرام (4096 حرف كحد أقصى)
                max_content_length = 3000  # ترك مساحة للعنوان والهاشتاغز
                if len(content) > max_content_length:
                    content = content[:max_content_length] + "..."

                formatted_content += f"{content}\n\n"

            # إضافة الرابط
            if url:
                formatted_content += f"🔗 **المصدر:** {url}\n\n"

            # إضافة الهاشتاغز
            if hashtags:
                if isinstance(hashtags, str):
                    formatted_content += hashtags
                elif isinstance(hashtags, list):
                    formatted_content += " ".join(hashtags)

            return formatted_content

        except Exception as e:
            logger.error(f"Error preparing content: {e}")
            return article_data.get('title', 'مقال جديد')

    async def _publish_with_image(self, content: str, image_url: str) -> Optional[object]:
        """نشر مقال مع صورة"""
        try:
            # إرسال الصورة مع التعليق
            message = await self.bot.send_photo(
                chat_id=self.channel_id,
                photo=image_url,
                caption=content,
                parse_mode='Markdown'
            )
            return message

        except TelegramError as e:
            logger.error(f"Telegram error publishing with image: {e}")
            # محاولة النشر بدون صورة كبديل
            return await self._publish_text_only(content)
        except Exception as e:
            logger.error(f"Error publishing with image: {e}")
            return None

    async def _publish_text_only(self, content: str) -> Optional[object]:
        """نشر مقال نصي فقط"""
        try:
            message = await self.bot.send_message(
                chat_id=self.channel_id,
                text=content,
                parse_mode='Markdown',
                disable_web_page_preview=False
            )
            return message

        except TelegramError as e:
            logger.error(f"Telegram error publishing text: {e}")
            # محاولة بدون تنسيق Markdown
            try:
                message = await self.bot.send_message(
                    chat_id=self.channel_id,
                    text=content,
                    disable_web_page_preview=False
                )
                return message
            except Exception as fallback_error:
                logger.error(f"Fallback publish failed: {fallback_error}")
                return None
        except Exception as e:
            logger.error(f"Error publishing text: {e}")
            return None

    async def delete_post(self, message_id: int) -> bool:
        """حذف منشور من القناة"""
        try:
            await self.bot.delete_message(
                chat_id=self.channel_id,
                message_id=message_id
            )
            logger.info(f"Post {message_id} deleted successfully")
            return True
        except Exception as e:
            logger.error(f"Error deleting post {message_id}: {e}")
            return False

    async def edit_post(self, message_id: int, new_content: str, image_url: Optional[str] = None) -> bool:
        """تعديل منشور موجود"""
        try:
            if image_url:
                # لا يمكن تعديل الصورة، يجب حذف المنشور وإعادة النشر
                logger.warning("Cannot edit image, delete and repost required")
                return False
            else:
                await self.bot.edit_message_text(
                    chat_id=self.channel_id,
                    message_id=message_id,
                    text=new_content,
                    parse_mode='Markdown'
                )
            logger.info(f"Post {message_id} edited successfully")
            return True
        except Exception as e:
            logger.error(f"Error editing post {message_id}: {e}")
            return False

    def get_published_posts(self) -> list:
        """الحصول على المنشورات المنشورة"""
        try:
            # يمكن تطوير هذه الوظيفة لجلب المنشورات الفعلية من القناة
            return []
        except Exception as e:
            logger.error(f"Error getting published posts: {e}")
            return []

    async def publish_text_only(self, article_data: Dict) -> Optional[Dict]:
        """نشر نص فقط بدون صورة"""
        try:
            if not self._validate_article_data(article_data):
                logger.error("Invalid article data for text-only publishing")
                return None

            # إنشاء المحتوى النصي
            content = self._format_article_content(article_data, include_image=False)

            # إرسال النص فقط
            message = await self.bot.send_message(
                chat_id=self.channel_id,
                text=content,
                parse_mode='HTML',
                disable_web_page_preview=True
            )

            result = {
                'message_id': message.message_id,
                'published_at': datetime.now(),
                'success': True,
                'type': 'text_only'
            }

            logger.info(f"Text-only article published successfully to channel: {message.message_id}")
            return result

        except Exception as e:
            logger.error(f"Error publishing text-only article: {e}")
            return None

    async def test_channel_access(self) -> Dict[str, bool]:
        """اختبار الوصول إلى القناة والصلاحيات"""
        results = {
            'can_access': False,
            'can_post': False,
            'can_edit': False,
            'can_delete': False
        }

        try:
            # اختبار الوصول الأساسي
            chat = await self.bot.get_chat(self.channel_id)
            results['can_access'] = True
            logger.info(f"Channel access successful: {chat.title}")

            # اختبار النشر
            test_message = await self.bot.send_message(
                chat_id=self.channel_id,
                text="🧪 اختبار النشر - سيتم حذف هذه الرسالة"
            )
            results['can_post'] = True

            # اختبار التعديل
            try:
                await self.bot.edit_message_text(
                    chat_id=self.channel_id,
                    message_id=test_message.message_id,
                    text="🧪 اختبار التعديل - سيتم حذف هذه الرسالة"
                )
                results['can_edit'] = True
            except:
                pass

            # اختبار الحذف
            try:
                await self.bot.delete_message(
                    chat_id=self.channel_id,
                    message_id=test_message.message_id
                )
                results['can_delete'] = True
            except:
                pass

        except Exception as e:
            logger.error(f"Channel access test failed: {e}")

        return results

    async def get_channel_info(self) -> Optional[Dict]:
        """الحصول على معلومات القناة"""
        try:
            chat = await self.bot.get_chat(self.channel_id)
            return {
                'title': chat.title,
                'username': chat.username,
                'description': chat.description,
                'member_count': await self.bot.get_chat_member_count(self.channel_id),
                'type': chat.type
            }
        except Exception as e:
            logger.error(f"Error getting channel info: {e}")
            return None

    def _validate_article_data(self, article_data: Dict) -> bool:
        """التحقق من صحة بيانات المقال للنشر"""
        if not article_data:
            return False
        # يمكن إضافة المزيد من التحققات هنا
        return True

    def _format_article_content(self, article_data: Dict, include_image: bool = True) -> str:
        """تنسيق محتوى المقال للنشر"""
        title = article_data.get('enhanced_title', article_data.get('title', ''))
        content = article_data.get('enhanced_content', article_data.get('content', ''))
        url = article_data.get('url', '')
        hashtags = article_data.get('hashtags', [])

        formatted_content = f"<b>🤖 {title}</b>\n\n"

        if content:
            max_content_length = 3000
            if len(content) > max_content_length:
                content = content[:max_content_length] + "..."
            formatted_content += f"{content}\n\n"

        if url:
            formatted_content += f"<b>🔗 المصدر:</b> {url}\n\n"

        if hashtags:
            if isinstance(hashtags, str):
                formatted_content += hashtags
            elif isinstance(hashtags, list):
                formatted_content += " ".join(hashtags)

        return formatted_content
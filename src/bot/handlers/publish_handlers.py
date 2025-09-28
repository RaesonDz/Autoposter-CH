import logging
import asyncio
from datetime import datetime
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes
from src.bot.keyboards.admin_keyboard import AdminKeyboard
from src.bot.keyboards.reply_keyboard import ReplyKeyboard

logger = logging.getLogger(__name__)

class PublishHandlers:
    """معالجات النشر المتقدمة"""

    def __init__(self, bot_instance):
        self.bot = bot_instance
        self.user_contexts = {}

    async def handle_instant_publish(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """نشر فوري لمقال جديد"""
        try:
            query = update.callback_query if hasattr(update, 'callback_query') else update

            # إرسال رسالة تحميل
            loading_msg = await query.edit_message_text("🔄 جاري جلب مقال جديد...")

            # جلب مقال جديد
            articles = self.bot.news_fetcher.fetch_ai_articles(limit=1)

            if not articles:
                await loading_msg.edit_text("❌ لم يتم العثور على مقالات جديدة")
                return

            article = articles[0]

            # التحقق من النشر المسبق
            if self.bot.storage.is_article_published(article['url']):
                await loading_msg.edit_text("⚠️ هذا المقال تم نشره من قبل. جاري البحث عن مقال آخر...")
                # محاولة جلب مقال آخر
                articles = self.bot.news_fetcher.fetch_ai_articles(limit=5)
                article = next((a for a in articles if not self.bot.storage.is_article_published(a['url'])), None)

                if not article:
                    await loading_msg.edit_text("❌ لا توجد مقالات جديدة للنشر")
                    return

            # ترجمة وتحسين المحتوى
            await loading_msg.edit_text("🌐 جاري ترجمة وتحسين المحتوى...")
            enhanced_content = self.bot.translator.enhance_content(article)

            if enhanced_content:
                article.update(enhanced_content)

            # البحث عن صورة
            await loading_msg.edit_text("🖼️ جاري البحث عن صورة مناسبة...")
            image_data = self.bot.image_generator.search_relevant_image(article)

            if image_data:
                article['image_url'] = image_data['url']

            # النشر على القناة
            await loading_msg.edit_text("📤 جاري النشر على القناة...")
            publish_result = await self.bot.channel_publisher.publish_article(article)

            if publish_result:
                # حفظ في قاعدة البيانات
                article_data = {
                    'title': article.get('enhanced_title', article.get('title')),
                    'url': article.get('url'),
                    'original_content': article.get('content'),
                    'translated_content': article.get('enhanced_content'),
                    'enhanced_content': article.get('enhanced_content'),
                    'image_url': article.get('image_url'),
                    'telegram_post_id': str(publish_result['message_id']),
                    'published_at': datetime.now().isoformat()
                }

                self.bot.storage.save_article(article_data)

                success_text = f"""
✅ **تم النشر بنجاح!**

📰 **العنوان:** {article.get('enhanced_title', article.get('title', ''))[:100]}...
📺 **رقم المنشور:** {publish_result['message_id']}
🕐 **وقت النشر:** {publish_result.get('published_at', datetime.now()).strftime('%Y-%m-%d %H:%M:%S')}
🔗 **المصدر:** {article.get('url', '')}
                """

                keyboard = [
                    [InlineKeyboardButton("📰 نشر آخر", callback_data="publish_new_article")],
                    [InlineKeyboardButton("⬅️ رجوع", callback_data="admin_main")]
                ]

                await loading_msg.edit_text(
                    success_text, 
                    parse_mode='Markdown',
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
            else:
                await loading_msg.edit_text("❌ فشل في النشر على القناة")

        except Exception as e:
            logger.error(f"Error in instant publish: {e}")
            await query.edit_message_text("❌ حدث خطأ في النشر الفوري")

    async def handle_custom_article(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """إنشاء مقال مخصص"""
        try:
            query = update.callback_query
            user_id = update.effective_user.id

            self.user_contexts[user_id] = {
                'state': 'waiting_custom_title',
                'data': {}
            }

            custom_text = """
✏️ **إنشاء مقال مخصص**

أرسل عنوان المقال الذي تريد إنشاءه:

مثال: "مستقبل الذكاء الاصطناعي في التعليم"
            """

            keyboard = [[InlineKeyboardButton("❌ إلغاء", callback_data="admin_main")]]

            await query.edit_message_text(
                custom_text,
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )

        except Exception as e:
            logger.error(f"Error in custom article: {e}")
            await query.edit_message_text("❌ حدث خطأ في إنشاء المقال المخصص")

    async def handle_article_selection(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """اختيار مقال من القائمة"""
        try:
            query = update.callback_query

            # جلب أحدث المقالات المحفوظة
            articles = self.bot.storage.get_recent_articles(10)

            if not articles:
                await query.edit_message_text("❌ لا توجد مقالات محفوظة")
                return

            selection_text = "📋 **اختيار مقال للنشر**\n\nاختر مقالاً من القائمة:\n\n"

            keyboard = []

            for i, article in enumerate(articles[:5], 1):
                title = article.get('title', 'بدون عنوان')[:50]
                callback_data = f"select_article_{article.get('id', i)}"
                keyboard.append([InlineKeyboardButton(f"{i}. {title}...", callback_data=callback_data)])

            keyboard.append([InlineKeyboardButton("🔄 تحديث القائمة", callback_data="publish_from_list")])
            keyboard.append([InlineKeyboardButton("⬅️ رجوع", callback_data="admin_publish_now")])

            await query.edit_message_text(
                selection_text,
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )

        except Exception as e:
            logger.error(f"Error in article selection: {e}")
            await query.edit_message_text("❌ حدث خطأ في اختيار المقال")

    async def handle_image_customization(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """تخصيص الصور للمنشورات"""
        try:
            query = update.callback_query
            user_id = update.effective_user.id

            self.user_contexts[user_id] = {
                'state': 'waiting_image_topic',
                'data': {}
            }

            image_text = """
🖼️ **تخصيص الصور**

اختر نوع الصورة:

1. **صورة من موضوع محدد** - أرسل الموضوع
2. **صورة عشوائية للذكاء الاصطناعي**
3. **بحث عن صورة بكلمة مفتاحية**

أرسل الموضوع أو الكلمة المفتاحية:
            """

            keyboard = [
                [InlineKeyboardButton("🎲 صورة عشوائية", callback_data="random_ai_image")],
                [InlineKeyboardButton("❌ إلغاء", callback_data="admin_main")]
            ]

            await query.edit_message_text(
                image_text,
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )

        except Exception as e:
            logger.error(f"Error in image customization: {e}")
            await query.edit_message_text("❌ حدث خطأ في تخصيص الصور")

    async def handle_text_input(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالجة إدخالات النص للنشر"""
        try:
            user_id = update.effective_user.id
            text = update.message.text.strip()

            if user_id not in self.user_contexts:
                return

            user_state = self.user_contexts[user_id]['state']

            if user_state == 'waiting_custom_title':
                await self._handle_custom_title(update, context, text)
            elif user_state == 'waiting_custom_content':
                await self._handle_custom_content(update, context, text)
            elif user_state == 'waiting_image_topic':
                await self._handle_image_topic(update, context, text)

        except Exception as e:
            logger.error(f"Error handling text input: {e}")
            await update.message.reply_text("❌ حدث خطأ في معالجة الإدخال")

    async def _handle_custom_title(self, update: Update, context: ContextTypes.DEFAULT_TYPE, title: str):
        """معالجة عنوان المقال المخصص"""
        try:
            user_id = update.effective_user.id

            self.user_contexts[user_id]['data']['title'] = title
            self.user_contexts[user_id]['state'] = 'waiting_custom_content'

            await update.message.reply_text(
                f"✅ تم حفظ العنوان: **{title}**\n\nالآن أرسل المحتوى الأساسي للمقال:",
                parse_mode='Markdown'
            )

        except Exception as e:
            logger.error(f"Error handling custom title: {e}")

    async def _handle_custom_content(self, update: Update, context: ContextTypes.DEFAULT_TYPE, content: str):
        """معالجة محتوى المقال المخصص"""
        try:
            user_id = update.effective_user.id

            # إنشاء المقال المخصص
            custom_article = {
                'title': self.user_contexts[user_id]['data']['title'],
                'content': content,
                'url': f"custom_article_{datetime.now().timestamp()}"
            }

            # تحسين المحتوى
            loading_msg = await update.message.reply_text("🔄 جاري تحسين المحتوى...")

            enhanced_content = self.bot.translator.enhance_content(custom_article)
            if enhanced_content:
                custom_article.update(enhanced_content)

            # البحث عن صورة
            await loading_msg.edit_text("🖼️ جاري البحث عن صورة...")
            image_data = self.bot.image_generator.search_relevant_image(custom_article)

            if image_data:
                custom_article['image_url'] = image_data['url']

            # النشر
            await loading_msg.edit_text("📤 جاري النشر...")
            publish_result = await self.bot.channel_publisher.publish_article(custom_article)

            if publish_result:
                # حفظ المقال
                article_data = {
                    'title': custom_article.get('enhanced_title', custom_article.get('title')),
                    'url': custom_article.get('url'),
                    'original_content': content,
                    'enhanced_content': custom_article.get('enhanced_content'),
                    'image_url': custom_article.get('image_url'),
                    'telegram_post_id': str(publish_result['message_id']),
                    'published_at': datetime.now().isoformat(),
                    'is_custom': True
                }

                self.bot.storage.save_article(article_data)

                success_text = f"""
✅ **تم نشر المقال المخصص بنجاح!**

📰 **العنوان:** {custom_article.get('title')}
📺 **رقم المنشور:** {publish_result['message_id']}
🕐 **وقت النشر:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
                """

                await loading_msg.edit_text(success_text, parse_mode='Markdown')

                # مسح حالة المستخدم
                del self.user_contexts[user_id]
            else:
                await loading_msg.edit_text("❌ فشل في النشر")

        except Exception as e:
            logger.error(f"Error handling custom content: {e}")
            await update.message.reply_text("❌ حدث خطأ في معالجة المحتوى")

    async def _handle_image_topic(self, update: Update, context: ContextTypes.DEFAULT_TYPE, topic: str):
        """معالجة موضوع الصورة"""
        try:
            user_id = update.effective_user.id

            loading_msg = await update.message.reply_text(f"🔍 جاري البحث عن صورة: {topic}...")

            # البحث عن صورة
            image_data = self.bot.image_generator.search_images_by_keyword(topic, 1)

            if image_data and len(image_data) > 0:
                image_url = image_data[0]['url']

                # عرض الصورة
                await loading_msg.edit_text("🖼️ تم العثور على صورة مناسبة!")

                keyboard = [
                    [InlineKeyboardButton("✅ استخدام هذه الصورة", callback_data=f"use_image_{image_url}")],
                    [InlineKeyboardButton("🔄 بحث آخر", callback_data="publish_with_image")],
                    [InlineKeyboardButton("❌ إلغاء", callback_data="admin_main")]
                ]

                try:
                    await update.message.reply_photo(
                        photo=image_url,
                        caption=f"الصورة الموجودة لموضوع: {topic}",
                        reply_markup=InlineKeyboardMarkup(keyboard)
                    )
                except:
                    await update.message.reply_text(
                        f"🖼️ تم العثور على صورة لموضوع: {topic}\n\nالرابط: {image_url}",
                        reply_markup=InlineKeyboardMarkup(keyboard)
                    )

                # حفظ رابط الصورة
                self.user_contexts[user_id]['data']['selected_image'] = image_url
            else:
                await loading_msg.edit_text("❌ لم يتم العثور على صور مناسبة")

            # مسح حالة المستخدم
            if user_id in self.user_contexts:
                del self.user_contexts[user_id]

        except Exception as e:
            logger.error(f"Error handling image topic: {e}")
            await update.message.reply_text("❌ حدث خطأ في البحث عن الصورة")
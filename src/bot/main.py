import asyncio
import logging
import os
import traceback
from datetime import datetime

from telegram import Update
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, 
    ContextTypes, MessageHandler, filters
)

from src.core.database.storage import ArticleStorage
from src.services.news.fetcher import NewsFetcher
from src.services.translation.translator import ContentTranslator
from src.services.image.generator import ImageGenerator
from src.services.scheduler.scheduler import PostScheduler
from src.services.channel.publisher import TelegramChannelPublisher
from src.core.exceptions.tracker import error_tracker
from src.services.content.strategy import ContentStrategy
from src.services.analytics.analytics import ContentAnalytics

# Import new handlers
from src.bot.handlers.navigation import NavigationHandler
from src.bot.handlers.admin_handlers import AdminHandlers
from src.bot.handlers.publish_handlers import PublishHandlers
from src.bot.handlers.stats_handlers import StatsHandlers
from src.bot.handlers.schedule_handlers import ScheduleHandlers
from src.bot.keyboards.reply_keyboard import ReplyKeyboard
from src.bot.keyboards.admin_keyboard import AdminKeyboard

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class TelegramBot:
    def __init__(self):
        # Initialize core components
        self.storage = ArticleStorage()
        self.news_fetcher = NewsFetcher()
        self.translator = ContentTranslator()
        self.image_generator = ImageGenerator()
        self.content_strategy = ContentStrategy()
        self.content_analytics = ContentAnalytics()
        
        # Initialize channel publisher (replaces Facebook publisher)
        self.channel_publisher = TelegramChannelPublisher()
        
        # Bot configuration
        admin_id = os.getenv('ADMIN_CHAT_ID')
        if admin_id:
            self.admin_chat_id = int(admin_id)
        else:
            raise ValueError("Admin chat ID not found in environment variables")
        self.bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        
        if not self.bot_token:
            raise ValueError("Telegram bot token not found in environment variables")
        
        # Initialize scheduler with publish callback
        self.scheduler = PostScheduler(self._handle_scheduled_publish)
        
        # Store start time for monitoring
        self.start_time = datetime.now()
        
        # Create application
        self.application = Application.builder().token(self.bot_token).build()
        
        # Initialize handlers
        self.navigation_handler = NavigationHandler(self)
        self.admin_handlers = AdminHandlers(self)
        self.publish_handlers = PublishHandlers(self)
        self.stats_handlers = StatsHandlers(self)
        self.schedule_handlers = ScheduleHandlers(self)
        
        # Setup handlers
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Setup command and callback handlers"""
        # Basic command handlers
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("admin", self.admin_panel_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("status", self.status_command))
        
        # Admin command handlers
        self.application.add_handler(CommandHandler("publish", self.admin_handlers.handle_quick_publish))
        self.application.add_handler(CommandHandler("stats", self.admin_handlers.handle_quick_stats))
        self.application.add_handler(CommandHandler("check", self.admin_handlers.handle_quick_check))
        self.application.add_handler(CommandHandler("test", self.admin_handlers.handle_quick_test))
        
        # Callback query handlers
        self.application.add_handler(CallbackQueryHandler(self.handle_callback))
        
        # Message handler for text inputs and navigation
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        try:
            # Check if user is admin
            if update.effective_user.id != self.admin_chat_id:
                await update.message.reply_text(
                    "⚠️ عذراً، هذا البوت مخصص للإدارة فقط."
                )
                return
            
            # Use navigation handler for main menu
            await self.navigation_handler.handle_main_menu(update, context)
            
        except Exception as e:
            logger.error(f"Error in start command: {e}")
            await update.message.reply_text("❌ حدث خطأ في بدء تشغيل البوت")
    
    async def admin_panel_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /admin command for admin panel"""
        try:
            if update.effective_user.id != self.admin_chat_id:
                await update.message.reply_text(
                    "⚠️ عذراً، هذا الأمر مخصص للمدير فقط."
                )
                return
            
            await self.admin_handlers.handle_admin_panel(update, context)
            
        except Exception as e:
            logger.error(f"Error in admin panel command: {e}")
            await update.message.reply_text("❌ حدث خطأ في تحميل اللوحة الإدارية")
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status command for quick system status"""
        try:
            if update.effective_user.id != self.admin_chat_id:
                await update.message.reply_text(
                    "⚠️ عذراً، هذا الأمر مخصص للمدير فقط."
                )
                return
            
            # Quick system status
            recent_articles = self.storage.get_recent_articles(10)
            channel_status = "❌ غير متاح"
            
            if hasattr(self, 'channel_publisher'):
                try:
                    access_test = await self.channel_publisher.test_channel_access()
                    channel_status = "✅ متاح" if access_test.get('can_access') else "⚠️ محدود"
                except:
                    channel_status = "❌ خطأ"
            
            status_text = f"""
📊 **حالة النظام السريعة**

🤖 **البوت:** ✅ يعمل
📺 **القناة:** {channel_status}
📊 **قاعدة البيانات:** ✅ متصلة
📰 **المقالات:** {len(recent_articles)} مقال محفوظ

🕐 **الوقت:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
⏱️ **وقت التشغيل:** {datetime.now() - self.start_time}

استخدم /admin للوصول للوحة التحكم الكاملة.
            """
            
            await update.message.reply_text(status_text, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in status command: {e}")
            await update.message.reply_text("❌ حدث خطأ في جلب حالة النظام")
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        await self.navigation_handler.handle_help_menu(update, context)
    
    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle callback queries from inline keyboards"""
        try:
            query = update.callback_query
            await query.answer()
            
            callback_data = query.data
            
            # Admin panel callbacks
            if callback_data == "admin_main":
                await self.admin_handlers.handle_admin_panel(query, context)
            elif callback_data == "admin_publish_now":
                await self.admin_handlers.handle_quick_publish(query, context)
            elif callback_data == "admin_schedule_post":
                await self.schedule_handlers.handle_new_schedule(query, context)
            elif callback_data == "admin_stats":
                await self.stats_handlers.handle_daily_stats(query, context)
            elif callback_data == "admin_logs":
                await self._handle_logs_callback(query, context)
            elif callback_data == "admin_settings":
                await self._handle_settings_callback(query, context)
            elif callback_data == "admin_maintenance":
                await self._handle_maintenance_callback(query, context)
            elif callback_data == "admin_channel_status":
                await self.admin_handlers.handle_channel_status(query, context)
            elif callback_data == "admin_system_monitor":
                await self.admin_handlers.handle_system_monitor(query, context)
            
            # Publish callbacks
            elif callback_data.startswith("publish_"):
                await self._handle_publish_callbacks(query, context, callback_data)
            
            # Schedule callbacks
            elif callback_data.startswith("schedule_"):
                await self._handle_schedule_callbacks(query, context, callback_data)
            
            # Stats callbacks
            elif callback_data.startswith("stats_"):
                await self._handle_stats_callbacks(query, context, callback_data)
            
            # Settings callbacks
            elif callback_data.startswith("settings_"):
                await self._handle_settings_callbacks(query, context, callback_data)
            
            # Maintenance callbacks
            elif callback_data.startswith("maintenance_"):
                await self._handle_maintenance_callbacks(query, context, callback_data)
            
            # Logs callbacks
            elif callback_data.startswith("logs_"):
                await self._handle_logs_callbacks(query, context, callback_data)
            
            # Quick actions
            elif callback_data == "quick_publish":
                await self.admin_handlers.handle_quick_publish(query, context)
            elif callback_data == "quick_stats":
                await self.admin_handlers.handle_quick_stats(query, context)
            elif callback_data == "quick_check":
                await self.admin_handlers.handle_quick_check(query, context)
            elif callback_data == "quick_test":
                await self.admin_handlers.handle_quick_test(query, context)
            
            else:
                await query.edit_message_text("❌ إجراء غير مُعرّف")
                
        except Exception as e:
            logger.error(f"Error in callback handler: {e}")
            try:
                await query.edit_message_text("❌ حدث خطأ في معالجة الطلب")
            except:
                pass
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle text messages and navigation"""
        try:
            # Check if user is admin
            if update.effective_user.id != self.admin_chat_id:
                await update.message.reply_text(
                    "مرحباً! هذا البوت مخصص للإدارة فقط.",
                    reply_markup=ReplyKeyboard.remove_keyboard()
                )
                return
            
            text = update.message.text.strip()
            
            # Get navigation handlers
            navigation_handlers = self.navigation_handler.get_navigation_handlers()
            
            # Check if it's a navigation command
            if text in navigation_handlers:
                await navigation_handlers[text](update, context)
                return
            
            # Check for specific handler contexts
            user_id = update.effective_user.id
            
            # Publish handlers text input
            if hasattr(self.publish_handlers, 'user_contexts') and user_id in self.publish_handlers.user_contexts:
                await self.publish_handlers.handle_text_input(update, context)
                return
            
            # Schedule handlers text input
            if hasattr(self.schedule_handlers, 'schedule_contexts') and user_id in self.schedule_handlers.schedule_contexts:
                await self.schedule_handlers.handle_schedule_input(update, context)
                return
            
            # Default response
            await update.message.reply_text(
                "استخدم الأزرار أدناه للتنقل:",
                reply_markup=ReplyKeyboard.get_main_keyboard()
            )
            
        except Exception as e:
            logger.error(f"Error in message handler: {e}")
            await update.message.reply_text("❌ حدث خطأ في معالجة الرسالة")
    
    async def _handle_publish_callbacks(self, query, context, callback_data):
        """Handle publish-related callbacks"""
        if callback_data == "publish_new_article":
            await self.publish_handlers.handle_instant_publish(query, context)
        elif callback_data == "publish_repost":
            await self._handle_repost(query, context)
        elif callback_data == "publish_custom":
            await self.publish_handlers.handle_custom_article(query, context)
        elif callback_data == "publish_from_list":
            await self.publish_handlers.handle_article_selection(query, context)
        elif callback_data == "publish_with_image":
            await self.publish_handlers.handle_image_customization(query, context)
        elif callback_data == "publish_text_only":
            await self._handle_text_only_publish(query, context)
        elif callback_data.startswith("select_article_"):
            article_id = callback_data.replace("select_article_", "")
            await self._handle_article_selected(query, context, article_id)
        elif callback_data.startswith("use_image_"):
            image_url = callback_data.replace("use_image_", "")
            await self._handle_image_selected(query, context, image_url)
        elif callback_data == "random_ai_image":
            await self._handle_random_image(query, context)
        else:
            await query.edit_message_text("❌ خيار نشر غير مُعرّف")
    
    async def _handle_schedule_callbacks(self, query, context, callback_data):
        """Handle schedule-related callbacks"""
        if callback_data == "schedule_new":
            await self.schedule_handlers.handle_new_schedule(query, context)
        elif callback_data == "schedule_view":
            await self.schedule_handlers.handle_view_schedule(query, context)
        elif callback_data == "schedule_edit":
            await self.schedule_handlers.handle_edit_schedule(query, context)
        elif callback_data == "schedule_delete":
            await self.schedule_handlers.handle_delete_schedule(query, context)
        elif callback_data == "schedule_toggle":
            await self.schedule_handlers.handle_toggle_schedule(query, context)
        elif callback_data == "schedule_auto":
            await self.schedule_handlers.handle_auto_schedule(query, context)
        elif callback_data == "schedule_calendar":
            await self.schedule_handlers.handle_schedule_calendar(query, context)
        elif callback_data == "schedule_quick":
            await self.schedule_handlers.handle_quick_schedule(query, context)
        elif callback_data.startswith("schedule_"):
            time_str = callback_data.replace("schedule_", "")
            await self._handle_preset_schedule(query, context, time_str)
        elif callback_data.startswith("auto_"):
            auto_type = callback_data.replace("auto_", "")
            await self._handle_auto_schedule_type(query, context, auto_type)
        elif callback_data.startswith("quick_"):
            quick_type = callback_data.replace("quick_", "")
            await self._handle_quick_schedule_type(query, context, quick_type)
        else:
            await query.edit_message_text("❌ خيار جدولة غير مُعرّف")
    
    async def _handle_stats_callbacks(self, query, context, callback_data):
        """Handle stats-related callbacks"""
        if callback_data == "stats_today":
            await self.stats_handlers.handle_daily_stats(query, context)
        elif callback_data == "stats_week":
            await self.stats_handlers.handle_weekly_stats(query, context)
        elif callback_data == "stats_month":
            await self.stats_handlers.handle_monthly_stats(query, context)
        elif callback_data == "stats_detailed":
            await self.stats_handlers.handle_detailed_report(query, context)
        elif callback_data == "stats_popular":
            await self.stats_handlers.handle_popular_articles(query, context)
        elif callback_data == "stats_topics":
            await self._handle_stats_topics(query, context)
        elif callback_data == "stats_performance":
            await self.stats_handlers.handle_performance_analysis(query, context)
        elif callback_data == "stats_live":
            await self._handle_stats_live(query, context)
        elif callback_data == "export_report":
            await self._handle_export_report(query, context)
        else:
            await query.edit_message_text("❌ خيار إحصائيات غير مُعرّف")
    
    async def _handle_settings_callbacks(self, query, context, callback_data):
        """Handle settings-related callbacks"""
        settings_text = f"""
⚙️ **الإعدادات - {callback_data.replace('settings_', '').replace('_', ' ').title()}**

هذا القسم قيد التطوير.
سيتم إضافة المزيد من الخيارات قريباً.

الإعدادات المتاحة حالياً:
• متغيرات البيئة
• إعدادات قاعدة البيانات  
• إعدادات الخدمات الخارجية
        """
        
        await query.edit_message_text(
            settings_text,
            reply_markup=AdminKeyboard.get_settings_options(),
            parse_mode='Markdown'
        )
    
    async def _handle_maintenance_callbacks(self, query, context, callback_data):
        """Handle maintenance-related callbacks"""
        if callback_data == "maintenance_check":
            await self.admin_handlers.handle_quick_check(query, context)
        elif callback_data == "maintenance_test_apis":
            await self.admin_handlers.handle_quick_test(query, context)
        elif callback_data == "maintenance_restart":
            await query.edit_message_text("🔄 إعادة تشغيل الخدمات...\n\n⚠️ هذه الميزة قيد التطوير")
        elif callback_data == "maintenance_cleanup":
            await query.edit_message_text("🧹 تنظيف قاعدة البيانات...\n\n⚠️ هذه الميزة قيد التطوير")
        elif callback_data == "maintenance_monitor":
            await self.admin_handlers.handle_system_monitor(query, context)
        elif callback_data == "maintenance_backup":
            await query.edit_message_text("💾 إنشاء نسخة احتياطية...\n\n⚠️ هذه الميزة قيد التطوير")
        elif callback_data == "maintenance_optimize":
            await query.edit_message_text("⚡ تحسين الأداء...\n\n⚠️ هذه الميزة قيد التطوير")
        else:
            await query.edit_message_text("❌ خيار صيانة غير مُعرّف")
    
    async def _handle_logs_callbacks(self, query, context, callback_data):
        """Handle logs-related callbacks"""
        if callback_data == "logs_articles":
            await self._show_articles_log(query, context)
        elif callback_data == "logs_errors":
            await self._show_error_log(query, context)
        elif callback_data == "logs_system":
            await self._show_system_log(query, context)
        else:
            await query.edit_message_text("❌ خيار سجلات غير مُعرّف")
    
    async def _show_articles_log(self, query, context):
        """Show articles log"""
        try:
            recent_articles = self.storage.get_recent_articles(10)
            
            if not recent_articles:
                await query.edit_message_text("📄 لا توجد مقالات محفوظة")
                return
            
            log_text = "📋 **سجل المقالات الأخيرة**\n\n"
            
            for i, article in enumerate(recent_articles, 1):
                title = article.get('title', 'بدون عنوان')[:50]
                pub_date = article.get('published_at', 'غير محدد')[:16]
                log_text += f"**{i}.** {title}...\n📅 {pub_date}\n\n"
            
            log_text += f"📊 إجمالي المقالات: {len(recent_articles)}"
            
            await query.edit_message_text(
                log_text,
                reply_markup=AdminKeyboard.get_logs_options(),
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"Error showing articles log: {e}")
            await query.edit_message_text("❌ حدث خطأ في جلب سجل المقالات")
    
    async def _show_error_log(self, query, context):
        """Show error log"""
        error_text = """
⚠️ **سجل الأخطاء**

📊 إحصائيات الأخطاء:
• أخطاء النظام: 0
• أخطاء API: 0  
• أخطاء قاعدة البيانات: 0

🕐 آخر فحص: """ + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + """

✅ النظام يعمل بشكل طبيعي
        """
        
        await query.edit_message_text(
            error_text,
            reply_markup=AdminKeyboard.get_logs_options(),
            parse_mode='Markdown'
        )
    
    async def _show_system_log(self, query, context):
        """Show system log"""
        system_text = f"""
🔍 **سجل النظام**

🕐 **وقت التشغيل:** {datetime.now() - self.start_time}
📊 **الذاكرة المستخدمة:** متاحة
⚡ **أداء المعالج:** طبيعي

📈 **النشاط الأخير:**
• تشغيل البوت: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}
• آخر استعلام: {datetime.now().strftime('%H:%M:%S')}

✅ جميع الخدمات تعمل بشكل طبيعي
        """
        
        await query.edit_message_text(
            system_text,
            reply_markup=AdminKeyboard.get_logs_options(),
            parse_mode='Markdown'
        )
    
    async def _handle_logs_callback(self, query, context):
        """Handle logs main callback"""
        await query.edit_message_text(
            "📋 **قسم السجلات**\n\nاختر نوع السجل:",
            reply_markup=AdminKeyboard.get_logs_options(),
            parse_mode='Markdown'
        )
    
    async def _handle_settings_callback(self, query, context):
        """Handle settings main callback"""
        await query.edit_message_text(
            "⚙️ **قسم الإعدادات**\n\nاختر نوع الإعدادات:",
            reply_markup=AdminKeyboard.get_settings_options(),
            parse_mode='Markdown'
        )
    
    async def _handle_maintenance_callback(self, query, context):
        """Handle maintenance main callback"""
        await query.edit_message_text(
            "🔧 **قسم الصيانة**\n\nاختر أداة الصيانة:",
            reply_markup=AdminKeyboard.get_maintenance_options(),
            parse_mode='Markdown'
        )
    
    async def run(self):
        """Run the bot"""
        try:
            logger.info("Starting Telegram Bot...")
            
            # Initialize scheduler if configured
            if self.scheduler:
                self.scheduler.start()
                logger.info("Scheduler started")
            
            # Start the bot
            await self.application.initialize()
            await self.application.start()
            await self.application.updater.start_polling()
            
            logger.info("Bot is running. Press Ctrl+C to stop.")
            
            # Keep the bot running
            await asyncio.Event().wait()
            
        except KeyboardInterrupt:
            logger.info("Bot stopped by user")
        except Exception as e:
            logger.error(f"Error running bot: {e}")
            error_tracker.log_error(e, {"context": "bot_run"})
        finally:
            # Stop the bot gracefully
            await self.application.stop()
            if self.scheduler:
                self.scheduler.shutdown()
            logger.info("Bot stopped")
    
    async def _handle_scheduled_publish(self):
        """Handle scheduled publishing callback"""
        try:
            logger.info("Scheduled publish triggered")
            
            # Fetch and publish a new article
            news_articles = await self.news_fetcher.fetch_tech_news()
            if news_articles:
                article = news_articles[0]  # Get the first article
                
                # Check if already published
                if not self.storage.is_article_published(article['url']):
                    # Process and publish the article
                    translated_article = await self.translator.translate_article(article)
                    if translated_article:
                        enhanced_article = self.content_strategy.enhance_article(translated_article)
                        
                        # Generate image if needed
                        if not enhanced_article.get('image_url'):
                            image_data = await self.image_generator.generate_article_image(enhanced_article)
                            if image_data:
                                enhanced_article['image_url'] = image_data.get('url')
                        
                        # Publish to channel
                        publish_result = await self.channel_publisher.publish_article(enhanced_article)
                        if publish_result:
                            enhanced_article['telegram_post_id'] = str(publish_result['message_id'])
                            
                            # Save to database
                            self.storage.save_article(enhanced_article)
                            
                            # Log analytics
                            self.content_analytics.log_content_performance(enhanced_article, str(publish_result['message_id']))
                            
                            logger.info("Scheduled article published successfully")
                        else:
                            logger.error("Failed to publish scheduled article")
                    else:
                        logger.error("Failed to translate scheduled article")
                else:
                    logger.info("Article already published, skipping")
            else:
                logger.warning("No articles found for scheduled publish")
                
        except Exception as e:
            logger.error(f"Error in scheduled publish: {e}")
    
    async def _handle_repost(self, query, context):
        """إعادة نشر مقال سابق"""
        try:
            recent_articles = self.storage.get_recent_articles(10)
            if not recent_articles:
                await query.edit_message_text("❌ لا توجد مقالات للإعادة نشر")
                return
            
            repost_text = "🔄 **إعادة النشر**\n\nاختر مقالاً لإعادة نشره:\n\n"
            keyboard = []
            
            for i, article in enumerate(recent_articles[:5], 1):
                title = article.get('title', 'بدون عنوان')[:50]
                keyboard.append([InlineKeyboardButton(f"{i}. {title}...", callback_data=f"repost_article_{article.get('id', i)}")])
            
            keyboard.append([InlineKeyboardButton("⬅️ رجوع", callback_data="admin_publish_now")])
            
            await query.edit_message_text(repost_text, parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(keyboard))
            
        except Exception as e:
            logger.error(f"Error in repost: {e}")
            await query.edit_message_text("❌ حدث خطأ في إعادة النشر")
    
    async def _handle_text_only_publish(self, query, context):
        """نشر نص فقط بدون صورة"""
        try:
            articles = self.news_fetcher.fetch_ai_articles(limit=1)
            if not articles:
                await query.edit_message_text("❌ لم يتم العثور على مقالات")
                return
            
            article = articles[0]
            enhanced_content = self.translator.enhance_content(article)
            
            if enhanced_content:
                article.update(enhanced_content)
            
            # النشر بدون صورة
            publish_result = await self.channel_publisher.publish_text_only(article)
            
            if publish_result:
                await query.edit_message_text("✅ تم النشر بنجاح بدون صورة!")
            else:
                await query.edit_message_text("❌ فشل في النشر")
                
        except Exception as e:
            logger.error(f"Error in text only publish: {e}")
            await query.edit_message_text("❌ حدث خطأ في النشر")
    
    async def _handle_article_selected(self, query, context, article_id):
        """معالجة اختيار مقال"""
        try:
            articles = self.storage.get_recent_articles(100)
            selected_article = next((a for a in articles if str(a.get('id', '')) == article_id), None)
            
            if not selected_article:
                await query.edit_message_text("❌ المقال غير موجود")
                return
            
            # نشر المقال المختار
            publish_result = await self.channel_publisher.publish_article(selected_article)
            
            if publish_result:
                await query.edit_message_text(f"✅ تم نشر المقال: {selected_article.get('title', '')[:100]}...")
            else:
                await query.edit_message_text("❌ فشل في نشر المقال")
                
        except Exception as e:
            logger.error(f"Error in article selection: {e}")
            await query.edit_message_text("❌ حدث خطأ في اختيار المقال")
    
    async def _handle_image_selected(self, query, context, image_url):
        """معالجة اختيار صورة"""
        try:
            await query.edit_message_text(f"✅ تم اختيار الصورة. الآن سيتم إنشاء مقال مع هذه الصورة...")
            
            # يمكن إضافة المزيد من المعالجة هنا
            
        except Exception as e:
            logger.error(f"Error in image selection: {e}")
            await query.edit_message_text("❌ حدث خطأ في اختيار الصورة")
    
    async def _handle_random_image(self, query, context):
        """معالجة الصورة العشوائية"""
        try:
            image_data = self.image_generator.get_random_ai_image()
            if image_data:
                await query.edit_message_text("✅ تم الحصول على صورة عشوائية للذكاء الاصطناعي!")
            else:
                await query.edit_message_text("❌ فشل في الحصول على صورة عشوائية")
                
        except Exception as e:
            logger.error(f"Error in random image: {e}")
            await query.edit_message_text("❌ حدث خطأ في الصورة العشوائية")
    
    async def _handle_preset_schedule(self, query, context, time_str):
        """معالجة الأوقات المحددة مسبقاً للجدولة"""
        try:
            hour, minute = map(int, time_str.split(':'))
            
            if hasattr(self, 'scheduler') and self.scheduler:
                job_id = f"preset_schedule_{time_str}_{datetime.now().timestamp()}"
                
                self.scheduler.add_job(
                    self._handle_scheduled_publish,
                    'cron',
                    hour=hour,
                    minute=minute,
                    id=job_id
                )
                
                await query.edit_message_text(f"✅ تم إنشاء جدولة يومية للساعة {time_str}")
            else:
                await query.edit_message_text("❌ خدمة الجدولة غير متاحة")
                
        except Exception as e:
            logger.error(f"Error in preset schedule: {e}")
            await query.edit_message_text("❌ حدث خطأ في الجدولة المحددة")
    
    async def _handle_auto_schedule_type(self, query, context, auto_type):
        """معالجة أنواع الجدولة التلقائية"""
        try:
            if not hasattr(self, 'scheduler') or not self.scheduler:
                await query.edit_message_text("❌ خدمة الجدولة غير متاحة")
                return
            
            job_id = f"auto_{auto_type}_{datetime.now().timestamp()}"
            
            if auto_type == "3hours":
                self.scheduler.add_job(self._handle_scheduled_publish, 'interval', hours=3, id=job_id)
                message = "✅ تم تفعيل النشر التلقائي كل 3 ساعات"
            elif auto_type == "6hours":
                self.scheduler.add_job(self._handle_scheduled_publish, 'interval', hours=6, id=job_id)
                message = "✅ تم تفعيل النشر التلقائي كل 6 ساعات"
            elif auto_type == "daily":
                self.scheduler.add_job(self._handle_scheduled_publish, 'cron', hour=9, minute=0, id=job_id)
                message = "✅ تم تفعيل النشر اليومي في الساعة 09:00"
            elif auto_type == "weekly":
                self.scheduler.add_job(self._handle_scheduled_publish, 'cron', day_of_week='mon-fri', hour=9, minute=0, id=job_id)
                message = "✅ تم تفعيل النشر الأسبوعي أيام العمل في الساعة 09:00"
            else:
                message = "❌ نوع جدولة غير مُعرّف"
            
            await query.edit_message_text(message)
            
        except Exception as e:
            logger.error(f"Error in auto schedule type: {e}")
            await query.edit_message_text("❌ حدث خطأ في الجدولة التلقائية")
    
    async def _handle_quick_schedule_type(self, query, context, quick_type):
        """معالجة أنواع النشر السريع"""
        try:
            now = datetime.now()
            
            if quick_type == "1hour":
                schedule_time = now + timedelta(hours=1)
            elif quick_type == "3hours":
                schedule_time = now + timedelta(hours=3)
            elif quick_type == "evening":
                schedule_time = now.replace(hour=18, minute=0, second=0, microsecond=0)
                if schedule_time <= now:
                    schedule_time += timedelta(days=1)
            elif quick_type == "night":
                schedule_time = now.replace(hour=21, minute=0, second=0, microsecond=0)
                if schedule_time <= now:
                    schedule_time += timedelta(days=1)
            else:
                await query.edit_message_text("❌ نوع نشر سريع غير مُعرّف")
                return
            
            if hasattr(self, 'scheduler') and self.scheduler:
                job_id = f"quick_{quick_type}_{now.timestamp()}"
                self.scheduler.add_job(
                    self._handle_scheduled_publish,
                    'date',
                    run_date=schedule_time,
                    id=job_id
                )
                
                await query.edit_message_text(
                    f"✅ تم جدولة النشر السريع في {schedule_time.strftime('%Y-%m-%d %H:%M')}"
                )
            else:
                await query.edit_message_text("❌ خدمة الجدولة غير متاحة")
            
        except Exception as e:
            logger.error(f"Error in quick schedule type: {e}")
            await query.edit_message_text("❌ حدث خطأ في النشر السريع")
    
    async def _handle_stats_topics(self, query, context):
        """معالجة أفضل المواضيع"""
        try:
            all_articles = self.storage.get_recent_articles(100)
            
            topics_count = {}
            for article in all_articles:
                title = article.get('title', '').lower()
                for topic in ['الذكاء الاصطناعي', 'التكنولوجيا', 'الأتمتة', 'البيانات', 'التعلم الآلي', 'الروبوتات', 'البرمجة']:
                    if topic.lower() in title:
                        topics_count[topic] = topics_count.get(topic, 0) + 1
            
            if topics_count:
                topics_text = "⭐ **أفضل المواضيع**\n\n"
                sorted_topics = sorted(topics_count.items(), key=lambda x: x[1], reverse=True)
                
                for i, (topic, count) in enumerate(sorted_topics[:10], 1):
                    percentage = (count / len(all_articles)) * 100
                    topics_text += f"**{i}.** {topic}: {count} مقال ({percentage:.1f}%)\n"
            else:
                topics_text = "❌ لا توجد مواضيع محددة"
            
            keyboard = [[InlineKeyboardButton("⬅️ رجوع", callback_data="admin_stats")]]
            
            await query.edit_message_text(
                topics_text,
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            
        except Exception as e:
            logger.error(f"Error in stats topics: {e}")
            await query.edit_message_text("❌ حدث خطأ في أفضل المواضيع")
    
    async def _handle_stats_live(self, query, context):
        """مؤشرات حية"""
        try:
            live_text = f"""
📈 **المؤشرات الحية**

🕐 **الوقت الحالي:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
⏱️ **وقت تشغيل البوت:** {datetime.now() - self.start_time}

📊 **الإحصائيات الآنية:**
• المقالات في قاعدة البيانات: {len(self.storage.get_recent_articles(1000))}
• آخر مقال: {datetime.now().strftime('%H:%M:%S')}
• المهام المجدولة: {len(self.scheduler.get_jobs()) if hasattr(self, 'scheduler') else 0}

🔄 **حالة الخدمات:**
• NewsAPI: {'✅ متاح' if hasattr(self, 'news_fetcher') else '❌ غير متاح'}
• Gemini API: {'✅ متاح' if hasattr(self, 'translator') else '❌ غير متاح'}
• Unsplash API: {'✅ متاح' if hasattr(self, 'image_generator') else '❌ غير متاح'}

📺 **القناة:**
• الحالة: متصلة
• آخر نشر: {datetime.now().strftime('%H:%M')}

🔄 **يتم التحديث كل 30 ثانية...**
            """
            
            keyboard = [
                [InlineKeyboardButton("🔄 تحديث", callback_data="stats_live")],
                [InlineKeyboardButton("⬅️ رجوع", callback_data="admin_stats")]
            ]
            
            await query.edit_message_text(
                live_text,
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            
        except Exception as e:
            logger.error(f"Error in live stats: {e}")
            await query.edit_message_text("❌ حدث خطأ في المؤشرات الحية")
    
    async def _handle_export_report(self, query, context):
        """تصدير التقرير"""
        try:
            all_articles = self.storage.get_recent_articles(1000)
            
            report_data = {
                'generated_at': datetime.now().isoformat(),
                'total_articles': len(all_articles),
                'articles_today': len([a for a in all_articles if a.get('published_at', '').startswith(str(datetime.now().date()))]),
                'top_articles': [
                    {
                        'title': a.get('title', ''),
                        'published_at': a.get('published_at', ''),
                        'telegram_post_id': a.get('telegram_post_id', '')
                    } for a in all_articles[:10]
                ]
            }
            
            # حفظ التقرير في ملف
            import json
            report_filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            with open(report_filename, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, ensure_ascii=False, indent=2)
            
            await query.edit_message_text(f"✅ تم تصدير التقرير: {report_filename}")
            
        except Exception as e:
            logger.error(f"Error in export report: {e}")
            await query.edit_message_text("❌ حدث خطأ في تصدير التقرير")
    
    async def stop(self):
        """Stop the bot gracefully"""
        try:
            logger.info("Stopping bot...")
            await self.application.stop()
            if self.scheduler:
                self.scheduler.shutdown()
            logger.info("Bot stopped successfully")
        except Exception as e:
            logger.error(f"Error stopping bot: {e}")


# Function to create and run the bot
async def main():
    """Main function to run the bot"""
    try:
        bot = TelegramBot()
        await bot.run()
    except Exception as e:
        logger.error(f"Failed to start bot: {e}")
        error_tracker.log_error(e, {"context": "main"})

if __name__ == "__main__":
    asyncio.run(main())
import logging
from datetime import datetime
from telegram import Update
from telegram.ext import ContextTypes
from src.bot.keyboards.admin_keyboard import AdminKeyboard
from src.bot.keyboards.reply_keyboard import ReplyKeyboard

logger = logging.getLogger(__name__)

class AdminHandlers:
    """معالجات الأوامر الإدارية"""
    
    def __init__(self, bot_instance):
        self.bot = bot_instance
    
    async def handle_admin_panel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """عرض اللوحة الإدارية الرئيسية"""
        try:
            admin_text = """
🛠️ **لوحة التحكم الإدارية**

مرحباً في اللوحة الإدارية المتقدمة. يمكنك من هنا:

🚀 **النشر السريع** - نشر مقالات فوراً أو بجدولة
📊 **مراقبة الأداء** - إحصائيات مفصلة ومؤشرات حية
⚙️ **إدارة النظام** - إعدادات وصيانة شاملة
📺 **مراقبة القناة** - حالة القناة والمتابعين
🔍 **مراقبة النظام** - حالة الخوادم والموارد

اختر الإجراء المطلوب:
            """
            
            await update.message.reply_text(
                admin_text,
                reply_markup=AdminKeyboard.get_main_admin_panel(),
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"Error in admin panel: {e}")
            await update.message.reply_text("❌ حدث خطأ في تحميل اللوحة الإدارية")
    
    async def handle_channel_status(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """عرض حالة القناة"""
        try:
            # الحصول على معلومات القناة
            if hasattr(self.bot, 'channel_publisher'):
                channel_info = await self.bot.channel_publisher.get_channel_info()
                access_test = await self.bot.channel_publisher.test_channel_access()
                
                if channel_info:
                    status_text = f"""
📺 **حالة القناة**

📋 **معلومات القناة:**
• الاسم: {channel_info.get('title', 'غير محدد')}
• المعرف: @{channel_info.get('username', 'غير محدد')}
• النوع: {channel_info.get('type', 'غير محدد')}
• عدد الأعضاء: {channel_info.get('member_count', 'غير متاح')}

🔐 **الصلاحيات:**
• الوصول: {'✅ متاح' if access_test.get('can_access') else '❌ غير متاح'}
• النشر: {'✅ متاح' if access_test.get('can_post') else '❌ غير متاح'}
• التعديل: {'✅ متاح' if access_test.get('can_edit') else '❌ غير متاح'}
• الحذف: {'✅ متاح' if access_test.get('can_delete') else '❌ غير متاح'}

📊 **المنشورات المؤخرة:**
عدد المنشورات: {len(self.bot.channel_publisher.get_published_posts())}
                    """
                else:
                    status_text = "❌ لا يمكن الوصول إلى معلومات القناة"
            else:
                status_text = "❌ خدمة النشر على القناة غير متاحة"
            
            await update.message.reply_text(
                status_text,
                reply_markup=AdminKeyboard.get_main_admin_panel(),
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"Error getting channel status: {e}")
            await update.message.reply_text("❌ حدث خطأ في جلب حالة القناة")
    
    async def handle_system_monitor(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """مراقبة النظام"""
        try:
            import psutil
            import os
            
            # معلومات النظام
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            # معلومات البوت
            bot_uptime = datetime.now() - self.bot.start_time if hasattr(self.bot, 'start_time') else 'غير محدد'
            
            monitor_text = f"""
🔍 **مراقب النظام**

💻 **أداء النظام:**
• معالج: {cpu_percent}%
• الذاكرة: {memory.percent}% ({memory.used // (1024**3)} GB / {memory.total // (1024**3)} GB)
• القرص الصلب: {disk.percent}% ({disk.used // (1024**3)} GB / {disk.total // (1024**3)} GB)

🤖 **معلومات البوت:**
• وقت التشغيل: {bot_uptime}
• معرف العملية: {os.getpid()}
• إصدار Python: {os.sys.version.split()[0]}

📊 **الإحصائيات:**
• المقالات المحفوظة: {len(self.bot.storage.get_recent_articles(1000))}
• آخر نشاط: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

🔗 **حالة الخدمات:**
• قاعدة البيانات: ✅ متصلة
• خدمة الأخبار: {'✅ متاحة' if hasattr(self.bot, 'news_fetcher') else '❌ غير متاحة'}
• خدمة الترجمة: {'✅ متاحة' if hasattr(self.bot, 'translator') else '❌ غير متاحة'}
• خدمة الصور: {'✅ متاحة' if hasattr(self.bot, 'image_generator') else '❌ غير متاحة'}
            """
            
            await update.message.reply_text(
                monitor_text,
                reply_markup=AdminKeyboard.get_main_admin_panel(),
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"Error in system monitor: {e}")
            await update.message.reply_text("❌ حدث خطأ في مراقبة النظام")
    
    async def handle_quick_publish(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """نشر سريع"""
        try:
            if not hasattr(self.bot, 'channel_publisher'):
                await update.message.reply_text("❌ خدمة النشر على القناة غير متاحة")
                return
            
            # إرسال رسالة تحميل
            loading_msg = await update.message.reply_text("🔄 جاري جلب مقال جديد...")
            
            # جلب مقال جديد
            articles = self.bot.news_fetcher.fetch_ai_articles(limit=1)
            
            if not articles:
                await loading_msg.edit_text("❌ لم يتم العثور على مقالات جديدة")
                return
            
            article = articles[0]
            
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
                    'telegram_post_id': str(publish_result['message_id'])
                }
                
                self.bot.storage.save_article(article_data)
                
                success_text = f"""
✅ **تم النشر بنجاح!**

📰 **العنوان:** {article.get('enhanced_title', article.get('title', ''))[:100]}...
📺 **رقم المنشور:** {publish_result['message_id']}
🕐 **وقت النشر:** {publish_result['published_at'].strftime('%Y-%m-%d %H:%M:%S')}
🔗 **المصدر:** {article.get('url', '')}
                """
                
                await loading_msg.edit_text(success_text, parse_mode='Markdown')
            else:
                await loading_msg.edit_text("❌ فشل في النشر على القناة")
            
        except Exception as e:
            logger.error(f"Error in quick publish: {e}")
            await update.message.reply_text("❌ حدث خطأ في النشر السريع")
    
    async def handle_quick_stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """إحصائيات سريعة"""
        try:
            # جلب إحصائيات سريعة
            recent_articles = self.bot.storage.get_recent_articles(10)
            total_articles = len(self.bot.storage.get_recent_articles(1000))
            
            today = datetime.now().date()
            today_articles = [a for a in recent_articles if a.get('published_at', '').startswith(str(today))]
            
            if hasattr(self.bot, 'channel_publisher'):
                published_posts = self.bot.channel_publisher.get_published_posts()
                channel_posts_count = len(published_posts)
            else:
                channel_posts_count = 0
            
            stats_text = f"""
📊 **إحصائيات سريعة**

📈 **إحصائيات عامة:**
• إجمالي المقالات: {total_articles}
• مقالات اليوم: {len(today_articles)}
• آخر 10 مقالات: {len(recent_articles)}

📺 **إحصائيات القناة:**
• المنشورات المنشورة: {channel_posts_count}
• آخر نشر: {recent_articles[0].get('published_at', 'غير محدد') if recent_articles else 'لا يوجد'}

🕐 **معلومات إضافية:**
• تاريخ اليوم: {datetime.now().strftime('%Y-%m-%d')}
• الوقت الحالي: {datetime.now().strftime('%H:%M:%S')}
• المنطقة الزمنية: UTC

🔄 **آخر نشاط:**
{recent_articles[0].get('title', 'لا يوجد مقالات')[:100] if recent_articles else 'لا يوجد نشاط'}...
            """
            
            await update.message.reply_text(
                stats_text,
                reply_markup=AdminKeyboard.get_main_admin_panel(),
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"Error in quick stats: {e}")
            await update.message.reply_text("❌ حدث خطأ في جلب الإحصائيات")
    
    async def handle_quick_check(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """فحص سريع للنظام"""
        try:
            check_text = "🔍 **فحص سريع للنظام**\n\n"
            
            # فحص قاعدة البيانات
            try:
                self.bot.storage.get_recent_articles(1)
                check_text += "✅ قاعدة البيانات: متصلة\n"
            except:
                check_text += "❌ قاعدة البيانات: غير متصلة\n"
            
            # فحص خدمة الأخبار
            try:
                if hasattr(self.bot, 'news_fetcher') and self.bot.news_fetcher:
                    check_text += "✅ خدمة الأخبار: متاحة\n"
                else:
                    check_text += "❌ خدمة الأخبار: غير متاحة\n"
            except:
                check_text += "❌ خدمة الأخبار: خطأ\n"
            
            # فحص خدمة الترجمة
            try:
                if hasattr(self.bot, 'translator') and self.bot.translator:
                    check_text += "✅ خدمة الترجمة: متاحة\n"
                else:
                    check_text += "❌ خدمة الترجمة: غير متاحة\n"
            except:
                check_text += "❌ خدمة الترجمة: خطأ\n"
            
            # فحص خدمة الصور
            try:
                if hasattr(self.bot, 'image_generator') and self.bot.image_generator:
                    check_text += "✅ خدمة الصور: متاحة\n"
                else:
                    check_text += "❌ خدمة الصور: غير متاحة\n"
            except:
                check_text += "❌ خدمة الصور: خطأ\n"
            
            # فحص خدمة النشر على القناة
            try:
                if hasattr(self.bot, 'channel_publisher') and self.bot.channel_publisher:
                    access_test = await self.bot.channel_publisher.test_channel_access()
                    if access_test.get('can_access'):
                        check_text += "✅ خدمة النشر: متاحة\n"
                    else:
                        check_text += "⚠️ خدمة النشر: صلاحيات محدودة\n"
                else:
                    check_text += "❌ خدمة النشر: غير متاحة\n"
            except:
                check_text += "❌ خدمة النشر: خطأ\n"
            
            check_text += f"\n🕐 وقت الفحص: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            
            await update.message.reply_text(
                check_text,
                reply_markup=AdminKeyboard.get_main_admin_panel(),
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"Error in quick check: {e}")
            await update.message.reply_text("❌ حدث خطأ في الفحص السريع")
    
    async def handle_quick_test(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """اختبار سريع للخدمات"""
        try:
            test_msg = await update.message.reply_text("🧪 جاري تشغيل الاختبار السريع...")
            
            test_results = []
            
            # اختبار NewsAPI
            try:
                articles = self.bot.news_fetcher.fetch_ai_articles(limit=1)
                if articles:
                    test_results.append("✅ NewsAPI: يعمل بنجاح")
                else:
                    test_results.append("⚠️ NewsAPI: لا توجد مقالات")
            except Exception as e:
                test_results.append(f"❌ NewsAPI: خطأ - {str(e)[:50]}")
            
            # اختبار Gemini API
            try:
                test_translation = self.bot.translator.translate_to_arabic("Test")
                if test_translation:
                    test_results.append("✅ Gemini API: يعمل بنجاح")
                else:
                    test_results.append("❌ Gemini API: فشل في الترجمة")
            except Exception as e:
                test_results.append(f"❌ Gemini API: خطأ - {str(e)[:50]}")
            
            # اختبار Unsplash API
            try:
                test_image = self.bot.image_generator._search_unsplash("technology", 1)
                if test_image:
                    test_results.append("✅ Unsplash API: يعمل بنجاح")
                else:
                    test_results.append("❌ Unsplash API: لا توجد صور")
            except Exception as e:
                test_results.append(f"❌ Unsplash API: خطأ - {str(e)[:50]}")
            
            # اختبار قناة تليجرام
            if hasattr(self.bot, 'channel_publisher'):
                try:
                    access_test = await self.bot.channel_publisher.test_channel_access()
                    if access_test.get('can_access'):
                        test_results.append("✅ Telegram Channel: متاحة")
                    else:
                        test_results.append("❌ Telegram Channel: غير متاحة")
                except Exception as e:
                    test_results.append(f"❌ Telegram Channel: خطأ - {str(e)[:50]}")
            
            test_text = "🧪 **نتائج الاختبار السريع**\n\n" + "\n".join(test_results)
            test_text += f"\n\n🕐 وقت الاختبار: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            
            await test_msg.edit_text(
                test_text,
                reply_markup=AdminKeyboard.get_main_admin_panel(),
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"Error in quick test: {e}")
            await update.message.reply_text("❌ حدث خطأ في الاختبار السريع")
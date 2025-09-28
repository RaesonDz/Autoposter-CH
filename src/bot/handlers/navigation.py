import logging
from telegram import Update
from telegram.ext import ContextTypes
from src.bot.keyboards.reply_keyboard import ReplyKeyboard
from src.bot.keyboards.admin_keyboard import AdminKeyboard

logger = logging.getLogger(__name__)

class NavigationHandler:
    """نظام التنقل المحسن للبوت"""
    
    def __init__(self, bot_instance):
        self.bot = bot_instance
        self.user_states = {}  # تتبع حالة المستخدمين
    
    def set_user_state(self, user_id: int, state: str, data: dict = None):
        """تعيين حالة المستخدم"""
        self.user_states[user_id] = {
            'state': state,
            'data': data or {},
            'timestamp': None
        }
    
    def get_user_state(self, user_id: int) -> dict:
        """الحصول على حالة المستخدم"""
        return self.user_states.get(user_id, {'state': 'main', 'data': {}})
    
    def clear_user_state(self, user_id: int):
        """مسح حالة المستخدم"""
        if user_id in self.user_states:
            del self.user_states[user_id]
    
    async def handle_main_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالج القائمة الرئيسية"""
        try:
            user_id = update.effective_user.id
            self.set_user_state(user_id, 'main')
            
            welcome_text = """
🤖 **مرحباً بك في لوحة التحكم الرئيسية**

اختر القسم الذي تريد الوصول إليه من الأزرار أدناه:

📝 **النشر** - نشر مقالات جديدة أو مجدولة
📊 **الإحصائيات** - عرض تحليلات الأداء
⏰ **الجدولة** - إدارة جدولة المنشورات
⚙️ **الإعدادات** - تخصيص إعدادات النظام
📋 **السجلات** - مراجعة سجلات النشاط
🔧 **الصيانة** - أدوات الصيانة والمراقبة
            """
            
            await update.message.reply_text(
                welcome_text,
                reply_markup=ReplyKeyboard.get_main_keyboard(),
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"Error in main menu handler: {e}")
            await update.message.reply_text("❌ حدث خطأ في تحميل القائمة الرئيسية")
    
    async def handle_publish_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالج قائمة النشر"""
        try:
            user_id = update.effective_user.id
            self.set_user_state(user_id, 'publish')
            
            text = """
📝 **قسم النشر**

يمكنك من هنا:
🚀 نشر مقالات جديدة فوراً
📅 جدولة منشورات لوقت لاحق
📰 اختيار مقال محدد للنشر
🖼️ تخصيص الصور والمحتوى
🏷️ إدارة الهاشتاغز والروابط

اختر الإجراء الذي تريد تنفيذه:
            """
            
            await update.message.reply_text(
                text,
                reply_markup=ReplyKeyboard.get_publish_keyboard(),
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"Error in publish menu handler: {e}")
            await update.message.reply_text("❌ حدث خطأ في تحميل قائمة النشر")
    
    async def handle_stats_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالج قائمة الإحصائيات"""
        try:
            user_id = update.effective_user.id
            self.set_user_state(user_id, 'stats')
            
            text = """
📊 **قسم الإحصائيات والتحليلات**

استعرض أداء المحتوى:
📈 إحصائيات اليومية والأسبوعية
📋 تقارير شهرية مفصلة
🔥 أكثر المقالات مشاهدة
⭐ أفضل المواضيع أداءً
📊 تحليل شامل للأداء

اختر نوع التقرير:
            """
            
            await update.message.reply_text(
                text,
                reply_markup=ReplyKeyboard.get_stats_keyboard(),
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"Error in stats menu handler: {e}")
            await update.message.reply_text("❌ حدث خطأ في تحميل قائمة الإحصائيات")
    
    async def handle_schedule_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالج قائمة الجدولة"""
        try:
            user_id = update.effective_user.id
            self.set_user_state(user_id, 'schedule')
            
            text = """
⏰ **قسم إدارة الجدولة**

إدارة المنشورات المجدولة:
⏰ إنشاء جدولة جديدة
📋 عرض الجدولة الحالية
✏️ تعديل أو حذف الجدولة
⏯️ إيقاف/تشغيل الجدولة التلقائية
📅 عرض تقويم النشر

اختر العملية المطلوبة:
            """
            
            await update.message.reply_text(
                text,
                reply_markup=ReplyKeyboard.get_schedule_keyboard(),
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"Error in schedule menu handler: {e}")
            await update.message.reply_text("❌ حدث خطأ في تحميل قائمة الجدولة")
    
    async def handle_settings_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالج قائمة الإعدادات"""
        try:
            user_id = update.effective_user.id
            self.set_user_state(user_id, 'settings')
            
            text = """
⚙️ **قسم الإعدادات والتخصيص**

تخصيص إعدادات النظام:
🔗 إعدادات القناة والنشر
🤖 إعدادات البوت والواجهة
🌐 إعدادات الترجمة واللغة
🖼️ إعدادات الصور والوسائط
📰 إعدادات مصادر الأخبار
⏰ إعدادات التوقيت والمناطق الزمنية

اختر نوع الإعدادات:
            """
            
            await update.message.reply_text(
                text,
                reply_markup=ReplyKeyboard.get_settings_keyboard(),
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"Error in settings menu handler: {e}")
            await update.message.reply_text("❌ حدث خطأ في تحميل قائمة الإعدادات")
    
    async def handle_logs_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالج قائمة السجلات"""
        try:
            user_id = update.effective_user.id
            self.set_user_state(user_id, 'logs')
            
            text = """
📋 **قسم السجلات والمراقبة**

استعراض سجلات النظام:
📋 سجل المقالات المنشورة
📊 سجل الإحصائيات والأداء
⚠️ سجل الأخطاء والمشاكل
🔍 سجل النظام التفصيلي
📤 تصدير السجلات
🗑️ إدارة وتنظيف السجلات

اختر نوع السجل:
            """
            
            await update.message.reply_text(
                text,
                reply_markup=ReplyKeyboard.get_logs_keyboard(),
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"Error in logs menu handler: {e}")
            await update.message.reply_text("❌ حدث خطأ في تحميل قائمة السجلات")
    
    async def handle_maintenance_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالج قائمة الصيانة"""
        try:
            user_id = update.effective_user.id
            self.set_user_state(user_id, 'maintenance')
            
            text = """
🔧 **قسم الصيانة والمراقبة**

أدوات الصيانة والتشخيص:
🔍 فحص النظام الشامل
🧪 اختبار الـ APIs والخدمات
🔄 إعادة تشغيل الخدمات
🧹 تنظيف قاعدة البيانات
📊 مراقبة الموارد والأداء
💾 إنشاء نسخ احتياطية
⚡ تحسين الأداء والسرعة

اختر أداة الصيانة:
            """
            
            await update.message.reply_text(
                text,
                reply_markup=ReplyKeyboard.get_maintenance_keyboard(),
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"Error in maintenance menu handler: {e}")
            await update.message.reply_text("❌ حدث خطأ في تحميل قائمة الصيانة")
    
    async def handle_help_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالج قائمة المساعدة"""
        try:
            help_text = """
ℹ️ **دليل استخدام البوت**

**الأقسام الرئيسية:**

📝 **النشر:** لنشر المقالات والمحتوى على القناة
📊 **الإحصائيات:** لمراقبة الأداء والتحليلات
⏰ **الجدولة:** لإدارة المنشورات المجدولة
⚙️ **الإعدادات:** لتخصيص إعدادات النظام
📋 **السجلات:** لمراجعة سجلات النشاط
🔧 **الصيانة:** لأدوات الصيانة والتشخيص

**الأوامر السريعة:**
/start - العودة للقائمة الرئيسية
/help - عرض هذه المساعدة
/status - حالة النظام السريعة

**المتغيرات البيئية المطلوبة:**
- TELEGRAM_BOT_TOKEN
- ADMIN_CHAT_ID
- TELEGRAM_CHANNEL_ID
- NEWSAPI_KEY
- GEMINI_API_KEY
- UNSPLASH_ACCESS_KEY

لأي استفسار، تواصل مع المطور.
            """
            
            await update.message.reply_text(
                help_text,
                reply_markup=ReplyKeyboard.get_back_keyboard(),
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"Error in help menu handler: {e}")
            await update.message.reply_text("❌ حدث خطأ في تحميل المساعدة")
    
    async def handle_back_navigation(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالج العودة للخلف"""
        try:
            user_id = update.effective_user.id
            current_state = self.get_user_state(user_id)
            
            # العودة للقائمة الرئيسية
            await self.handle_main_menu(update, context)
            
        except Exception as e:
            logger.error(f"Error in back navigation: {e}")
            await update.message.reply_text("❌ حدث خطأ في التنقل")
    
    def get_navigation_handlers(self):
        """إرجاع قاموس معالجات التنقل"""
        return {
            # القوائم الرئيسية
            "🏠 القائمة الرئيسية": self.handle_main_menu,
            "📝 النشر": self.handle_publish_menu,
            "📊 الإحصائيات": self.handle_stats_menu,
            "⏰ الجدولة": self.handle_schedule_menu,
            "⚙️ الإعدادات": self.handle_settings_menu,
            "📋 السجلات": self.handle_logs_menu,
            "🔧 الصيانة": self.handle_maintenance_menu,
            "ℹ️ المساعدة": self.handle_help_menu,
            
            # التنقل
            "⬅️ رجوع": self.handle_back_navigation,
        }
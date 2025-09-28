from telegram import ReplyKeyboardMarkup, KeyboardButton
from typing import List

class ReplyKeyboard:
    """لوحة مفاتيح خارجية منظمة للبوت"""
    
    @staticmethod
    def get_main_keyboard() -> ReplyKeyboardMarkup:
        """لوحة المفاتيح الرئيسية"""
        keyboard = [
            [
                KeyboardButton("📝 النشر"),
                KeyboardButton("📊 الإحصائيات")
            ],
            [
                KeyboardButton("⏰ الجدولة"),
                KeyboardButton("⚙️ الإعدادات")
            ],
            [
                KeyboardButton("📋 السجلات"),
                KeyboardButton("🔧 الصيانة")
            ],
            [
                KeyboardButton("ℹ️ المساعدة")
            ]
        ]
        
        return ReplyKeyboardMarkup(
            keyboard,
            resize_keyboard=True,
            one_time_keyboard=False,
            selective=True
        )
    
    @staticmethod
    def get_publish_keyboard() -> ReplyKeyboardMarkup:
        """لوحة مفاتيح قسم النشر"""
        keyboard = [
            [
                KeyboardButton("🚀 نشر فوري"),
                KeyboardButton("📅 نشر مجدول")
            ],
            [
                KeyboardButton("📰 اختيار مقال"),
                KeyboardButton("🖼️ تخصيص صورة")
            ],
            [
                KeyboardButton("🏷️ إدارة الهاشتاغز"),
                KeyboardButton("🔗 إدارة الروابط")
            ],
            [
                KeyboardButton("📄 معاينة المنشور")
            ],
            [
                KeyboardButton("🏠 القائمة الرئيسية")
            ]
        ]
        
        return ReplyKeyboardMarkup(
            keyboard,
            resize_keyboard=True,
            one_time_keyboard=False
        )
    
    @staticmethod
    def get_stats_keyboard() -> ReplyKeyboardMarkup:
        """لوحة مفاتيح قسم الإحصائيات"""
        keyboard = [
            [
                KeyboardButton("📈 إحصائيات اليوم"),
                KeyboardButton("📊 إحصائيات الأسبوع")
            ],
            [
                KeyboardButton("📋 تقرير شهري"),
                KeyboardButton("📄 تقرير مفصل")
            ],
            [
                KeyboardButton("🔥 أكثر المقالات مشاهدة"),
                KeyboardButton("⭐ أفضل المواضيع")
            ],
            [
                KeyboardButton("📊 تحليل الأداء")
            ],
            [
                KeyboardButton("🏠 القائمة الرئيسية")
            ]
        ]
        
        return ReplyKeyboardMarkup(
            keyboard,
            resize_keyboard=True,
            one_time_keyboard=False
        )
    
    @staticmethod
    def get_schedule_keyboard() -> ReplyKeyboardMarkup:
        """لوحة مفاتيح قسم الجدولة"""
        keyboard = [
            [
                KeyboardButton("⏰ ضبط مؤقت جديد"),
                KeyboardButton("📋 عرض الجدولة")
            ],
            [
                KeyboardButton("✏️ تعديل جدولة"),
                KeyboardButton("🗑️ حذف جدولة")
            ],
            [
                KeyboardButton("⏯️ إيقاف/تشغيل الجدولة"),
                KeyboardButton("🔄 جدولة تلقائية")
            ],
            [
                KeyboardButton("📅 تقويم النشر")
            ],
            [
                KeyboardButton("🏠 القائمة الرئيسية")
            ]
        ]
        
        return ReplyKeyboardMarkup(
            keyboard,
            resize_keyboard=True,
            one_time_keyboard=False
        )
    
    @staticmethod
    def get_settings_keyboard() -> ReplyKeyboardMarkup:
        """لوحة مفاتيح قسم الإعدادات"""
        keyboard = [
            [
                KeyboardButton("🔗 إعدادات القناة"),
                KeyboardButton("🤖 إعدادات البوت")
            ],
            [
                KeyboardButton("🌐 إعدادات الترجمة"),
                KeyboardButton("🖼️ إعدادات الصور")
            ],
            [
                KeyboardButton("📰 إعدادات الأخبار"),
                KeyboardButton("⏰ إعدادات التوقيت")
            ],
            [
                KeyboardButton("🔧 إعدادات متقدمة")
            ],
            [
                KeyboardButton("🏠 القائمة الرئيسية")
            ]
        ]
        
        return ReplyKeyboardMarkup(
            keyboard,
            resize_keyboard=True,
            one_time_keyboard=False
        )
    
    @staticmethod
    def get_logs_keyboard() -> ReplyKeyboardMarkup:
        """لوحة مفاتيح قسم السجلات"""
        keyboard = [
            [
                KeyboardButton("📋 سجل المقالات"),
                KeyboardButton("📊 سجل الإحصائيات")
            ],
            [
                KeyboardButton("⚠️ سجل الأخطاء"),
                KeyboardButton("🔍 سجل النظام")
            ],
            [
                KeyboardButton("📤 تصدير السجلات"),
                KeyboardButton("🗑️ مسح السجلات")
            ],
            [
                KeyboardButton("🏠 القائمة الرئيسية")
            ]
        ]
        
        return ReplyKeyboardMarkup(
            keyboard,
            resize_keyboard=True,
            one_time_keyboard=False
        )
    
    @staticmethod
    def get_maintenance_keyboard() -> ReplyKeyboardMarkup:
        """لوحة مفاتيح قسم الصيانة"""
        keyboard = [
            [
                KeyboardButton("🔍 فحص النظام"),
                KeyboardButton("🧪 اختبار APIs")
            ],
            [
                KeyboardButton("🔄 إعادة تشغيل الخدمات"),
                KeyboardButton("🧹 تنظيف قاعدة البيانات")
            ],
            [
                KeyboardButton("📊 مراقبة الموارد"),
                KeyboardButton("🔧 إصلاح المشاكل")
            ],
            [
                KeyboardButton("💾 نسخ احتياطي"),
                KeyboardButton("⚡ تحسين الأداء")
            ],
            [
                KeyboardButton("🏠 القائمة الرئيسية")
            ]
        ]
        
        return ReplyKeyboardMarkup(
            keyboard,
            resize_keyboard=True,
            one_time_keyboard=False
        )
    
    @staticmethod
    def get_confirmation_keyboard() -> ReplyKeyboardMarkup:
        """لوحة مفاتيح التأكيد"""
        keyboard = [
            [
                KeyboardButton("✅ تأكيد"),
                KeyboardButton("❌ إلغاء")
            ],
            [
                KeyboardButton("🏠 القائمة الرئيسية")
            ]
        ]
        
        return ReplyKeyboardMarkup(
            keyboard,
            resize_keyboard=True,
            one_time_keyboard=True
        )
    
    @staticmethod
    def get_back_keyboard() -> ReplyKeyboardMarkup:
        """لوحة مفاتيح العودة"""
        keyboard = [
            [
                KeyboardButton("⬅️ رجوع"),
                KeyboardButton("🏠 القائمة الرئيسية")
            ]
        ]
        
        return ReplyKeyboardMarkup(
            keyboard,
            resize_keyboard=True,
            one_time_keyboard=False
        )
    
    @staticmethod 
    def remove_keyboard():
        """إزالة لوحة المفاتيح"""
        from telegram import ReplyKeyboardRemove
        return ReplyKeyboardRemove()
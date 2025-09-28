from telegram import InlineKeyboardMarkup, InlineKeyboardButton
from typing import List, Dict, Optional

class AdminKeyboard:
    """لوحة مفاتيح إدارية متقدمة مع أزرار تفاعلية"""
    
    @staticmethod
    def get_main_admin_panel() -> InlineKeyboardMarkup:
        """اللوحة الإدارية الرئيسية"""
        keyboard = [
            [
                InlineKeyboardButton("🚀 نشر فوري", callback_data="admin_publish_now"),
                InlineKeyboardButton("📅 نشر مجدول", callback_data="admin_schedule_post")
            ],
            [
                InlineKeyboardButton("📊 الإحصائيات", callback_data="admin_stats"),
                InlineKeyboardButton("📋 السجلات", callback_data="admin_logs")
            ],
            [
                InlineKeyboardButton("⚙️ الإعدادات", callback_data="admin_settings"),
                InlineKeyboardButton("🔧 الصيانة", callback_data="admin_maintenance")
            ],
            [
                InlineKeyboardButton("📺 حالة القناة", callback_data="admin_channel_status"),
                InlineKeyboardButton("🔍 مراقبة النظام", callback_data="admin_system_monitor")
            ]
        ]
        
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_publish_options() -> InlineKeyboardMarkup:
        """خيارات النشر"""
        keyboard = [
            [
                InlineKeyboardButton("📰 مقال جديد", callback_data="publish_new_article"),
                InlineKeyboardButton("🔄 إعادة نشر", callback_data="publish_repost")
            ],
            [
                InlineKeyboardButton("✏️ مقال مخصص", callback_data="publish_custom"),
                InlineKeyboardButton("📋 من القائمة", callback_data="publish_from_list")
            ],
            [
                InlineKeyboardButton("🖼️ مع صورة", callback_data="publish_with_image"),
                InlineKeyboardButton("💬 نص فقط", callback_data="publish_text_only")
            ],
            [
                InlineKeyboardButton("⬅️ رجوع", callback_data="admin_main")
            ]
        ]
        
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_schedule_options() -> InlineKeyboardMarkup:
        """خيارات الجدولة"""
        keyboard = [
            [
                InlineKeyboardButton("⏰ جدولة جديدة", callback_data="schedule_new"),
                InlineKeyboardButton("📋 عرض الجدولة", callback_data="schedule_view")
            ],
            [
                InlineKeyboardButton("✏️ تعديل جدولة", callback_data="schedule_edit"),
                InlineKeyboardButton("🗑️ حذف جدولة", callback_data="schedule_delete")
            ],
            [
                InlineKeyboardButton("⏯️ توقف/تشغيل", callback_data="schedule_toggle"),
                InlineKeyboardButton("🔄 جدولة تلقائية", callback_data="schedule_auto")
            ],
            [
                InlineKeyboardButton("📅 تقويم النشر", callback_data="schedule_calendar"),
                InlineKeyboardButton("⚡ نشر سريع", callback_data="schedule_quick")
            ],
            [
                InlineKeyboardButton("⬅️ رجوع", callback_data="admin_main")
            ]
        ]
        
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_stats_options() -> InlineKeyboardMarkup:
        """خيارات الإحصائيات"""
        keyboard = [
            [
                InlineKeyboardButton("📈 اليوم", callback_data="stats_today"),
                InlineKeyboardButton("📊 الأسبوع", callback_data="stats_week")
            ],
            [
                InlineKeyboardButton("📋 الشهر", callback_data="stats_month"),
                InlineKeyboardButton("📄 مفصل", callback_data="stats_detailed")
            ],
            [
                InlineKeyboardButton("🔥 الأكثر مشاهدة", callback_data="stats_popular"),
                InlineKeyboardButton("⭐ أفضل المواضيع", callback_data="stats_topics")
            ],
            [
                InlineKeyboardButton("📊 تحليل الأداء", callback_data="stats_performance"),
                InlineKeyboardButton("📈 مؤشرات حية", callback_data="stats_live")
            ],
            [
                InlineKeyboardButton("⬅️ رجوع", callback_data="admin_main")
            ]
        ]
        
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_settings_options() -> InlineKeyboardMarkup:
        """خيارات الإعدادات"""
        keyboard = [
            [
                InlineKeyboardButton("🔗 إعدادات القناة", callback_data="settings_channel"),
                InlineKeyboardButton("🤖 إعدادات البوت", callback_data="settings_bot")
            ],
            [
                InlineKeyboardButton("🌐 الترجمة", callback_data="settings_translation"),
                InlineKeyboardButton("🖼️ الصور", callback_data="settings_images")
            ],
            [
                InlineKeyboardButton("📰 الأخبار", callback_data="settings_news"),
                InlineKeyboardButton("⏰ التوقيت", callback_data="settings_timing")
            ],
            [
                InlineKeyboardButton("🔧 متقدمة", callback_data="settings_advanced"),
                InlineKeyboardButton("🔐 الأمان", callback_data="settings_security")
            ],
            [
                InlineKeyboardButton("⬅️ رجوع", callback_data="admin_main")
            ]
        ]
        
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_maintenance_options() -> InlineKeyboardMarkup:
        """خيارات الصيانة"""
        keyboard = [
            [
                InlineKeyboardButton("🔍 فحص النظام", callback_data="maintenance_check"),
                InlineKeyboardButton("🧪 اختبار APIs", callback_data="maintenance_test_apis")
            ],
            [
                InlineKeyboardButton("🔄 إعادة التشغيل", callback_data="maintenance_restart"),
                InlineKeyboardButton("🧹 تنظيف البيانات", callback_data="maintenance_cleanup")
            ],
            [
                InlineKeyboardButton("📊 مراقبة الموارد", callback_data="maintenance_monitor"),
                InlineKeyboardButton("🔧 إصلاح المشاكل", callback_data="maintenance_fix")
            ],
            [
                InlineKeyboardButton("💾 نسخ احتياطي", callback_data="maintenance_backup"),
                InlineKeyboardButton("⚡ تحسين الأداء", callback_data="maintenance_optimize")
            ],
            [
                InlineKeyboardButton("⬅️ رجوع", callback_data="admin_main")
            ]
        ]
        
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_logs_options() -> InlineKeyboardMarkup:
        """خيارات السجلات"""
        keyboard = [
            [
                InlineKeyboardButton("📋 سجل المقالات", callback_data="logs_articles"),
                InlineKeyboardButton("📊 سجل الإحصائيات", callback_data="logs_stats")
            ],
            [
                InlineKeyboardButton("⚠️ سجل الأخطاء", callback_data="logs_errors"),
                InlineKeyboardButton("🔍 سجل النظام", callback_data="logs_system")
            ],
            [
                InlineKeyboardButton("📤 تصدير السجلات", callback_data="logs_export"),
                InlineKeyboardButton("🗑️ مسح السجلات", callback_data="logs_clear")
            ],
            [
                InlineKeyboardButton("🔄 تحديث السجلات", callback_data="logs_refresh"),
                InlineKeyboardButton("📈 إحصائيات السجلات", callback_data="logs_statistics")
            ],
            [
                InlineKeyboardButton("⬅️ رجوع", callback_data="admin_main")
            ]
        ]
        
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_confirmation_keyboard(action: str, item_id: Optional[str] = None) -> InlineKeyboardMarkup:
        """لوحة مفاتيح التأكيد"""
        confirm_data = f"confirm_{action}"
        cancel_data = f"cancel_{action}"
        
        if item_id:
            confirm_data += f"_{item_id}"
            cancel_data += f"_{item_id}"
        
        keyboard = [
            [
                InlineKeyboardButton("✅ تأكيد", callback_data=confirm_data),
                InlineKeyboardButton("❌ إلغاء", callback_data=cancel_data)
            ]
        ]
        
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_pagination_keyboard(current_page: int, total_pages: int, prefix: str) -> InlineKeyboardMarkup:
        """لوحة مفاتيح التصفح"""
        keyboard = []
        
        # صف التنقل
        nav_row = []
        if current_page > 1:
            nav_row.append(InlineKeyboardButton("⬅️ السابق", callback_data=f"{prefix}_page_{current_page-1}"))
        
        nav_row.append(InlineKeyboardButton(f"{current_page}/{total_pages}", callback_data="noop"))
        
        if current_page < total_pages:
            nav_row.append(InlineKeyboardButton("➡️ التالي", callback_data=f"{prefix}_page_{current_page+1}"))
        
        keyboard.append(nav_row)
        
        # صف العودة
        keyboard.append([InlineKeyboardButton("⬅️ رجوع", callback_data="admin_main")])
        
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_article_actions(article_id: str) -> InlineKeyboardMarkup:
        """إجراءات المقال"""
        keyboard = [
            [
                InlineKeyboardButton("📰 عرض", callback_data=f"article_view_{article_id}"),
                InlineKeyboardButton("🚀 نشر", callback_data=f"article_publish_{article_id}")
            ],
            [
                InlineKeyboardButton("✏️ تعديل", callback_data=f"article_edit_{article_id}"),
                InlineKeyboardButton("🗑️ حذف", callback_data=f"article_delete_{article_id}")
            ],
            [
                InlineKeyboardButton("📅 جدولة", callback_data=f"article_schedule_{article_id}"),
                InlineKeyboardButton("📊 إحصائيات", callback_data=f"article_stats_{article_id}")
            ],
            [
                InlineKeyboardButton("⬅️ رجوع", callback_data="logs_articles")
            ]
        ]
        
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_quick_actions() -> InlineKeyboardMarkup:
        """الإجراءات السريعة"""
        keyboard = [
            [
                InlineKeyboardButton("⚡ نشر سريع", callback_data="quick_publish"),
                InlineKeyboardButton("📊 إحصائيات سريعة", callback_data="quick_stats")
            ],
            [
                InlineKeyboardButton("🔍 فحص سريع", callback_data="quick_check"),
                InlineKeyboardButton("🧪 اختبار سريع", callback_data="quick_test")
            ]
        ]
        
        return InlineKeyboardMarkup(keyboard)
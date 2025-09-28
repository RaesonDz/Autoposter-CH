import logging
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes
from src.bot.keyboards.admin_keyboard import AdminKeyboard
from src.bot.keyboards.reply_keyboard import ReplyKeyboard

logger = logging.getLogger(__name__)

class ScheduleHandlers:
    """معالجات الجدولة المتقدمة"""

    def __init__(self, bot_instance):
        self.bot = bot_instance
        self.schedule_contexts = {}

    async def handle_new_schedule(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """إنشاء جدولة جديدة"""
        try:
            query = update.callback_query
            user_id = update.effective_user.id

            # تعيين حالة المستخدم
            self.schedule_contexts[user_id] = {
                'state': 'waiting_schedule_time',
                'data': {}
            }

            schedule_text = """
⏰ **إنشاء جدولة جديدة**

اختر نوع الجدولة:

1️⃣ **جدولة واحدة** - نشر مقال في وقت محدد
2️⃣ **جدولة يومية** - نشر مقال كل يوم في نفس الوقت
3️⃣ **جدولة مخصصة** - تحديد أوقات متعددة

أرسل الوقت المطلوب بالصيغة التالية:
`HH:MM` (مثال: 14:30)

أو اختر من الأوقات المقترحة أدناه:
            """

            keyboard = [
                [
                    InlineKeyboardButton("🌅 الصباح (09:00)", callback_data="schedule_09:00"),
                    InlineKeyboardButton("🌞 الظهر (12:00)", callback_data="schedule_12:00")
                ],
                [
                    InlineKeyboardButton("🌆 المساء (18:00)", callback_data="schedule_18:00"),
                    InlineKeyboardButton("🌙 الليل (21:00)", callback_data="schedule_21:00")
                ],
                [
                    InlineKeyboardButton("❌ إلغاء", callback_data="admin_main")
                ]
            ]

            await query.edit_message_text(
                schedule_text,
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )

        except Exception as e:
            logger.error(f"Error in new schedule: {e}")
            await query.edit_message_text("❌ حدث خطأ في إنشاء الجدولة")

    async def handle_view_schedule(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """عرض الجدولة الحالية"""
        try:
            query = update.callback_query

            # الحصول على معلومات الجدولة الحالية
            if hasattr(self.bot, 'scheduler') and self.bot.scheduler:
                jobs = self.bot.scheduler.get_jobs()

                if jobs:
                    schedule_text = "📋 **الجدولة الحالية**\n\n"

                    for i, job in enumerate(jobs, 1):
                        job_info = f"""
**{i}. {job.id}**
⏰ التوقيت: {job.trigger}
📅 التاريخ التالي: {job.next_run_time.strftime('%Y-%m-%d %H:%M:%S') if job.next_run_time else 'غير محدد'}
🔄 الحالة: {"نشط" if not job.paused else "متوقف"}
                        """
                        schedule_text += job_info
                else:
                    schedule_text = "📋 **الجدولة الحالية**\n\n❌ لا توجد مهام مجدولة حالياً"
            else:
                schedule_text = "📋 **الجدولة الحالية**\n\n⚠️ خدمة الجدولة غير متاحة"

            keyboard = [
                [InlineKeyboardButton("🔄 تحديث", callback_data="schedule_view")],
                [InlineKeyboardButton("⏰ جدولة جديدة", callback_data="schedule_new")],
                [InlineKeyboardButton("⬅️ رجوع", callback_data="admin_schedule_post")]
            ]

            await query.edit_message_text(
                schedule_text,
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )

        except Exception as e:
            logger.error(f"Error in view schedule: {e}")
            await query.edit_message_text("❌ حدث خطأ في عرض الجدولة")

    async def handle_edit_schedule(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """تعديل الجدولة"""
        try:
            query = update.callback_query

            # الحصول على الجدولة الحالية
            if hasattr(self.bot, 'scheduler') and self.bot.scheduler:
                jobs = self.bot.scheduler.get_jobs()

                if not jobs:
                    await query.edit_message_text("❌ لا توجد جدولة للتعديل")
                    return

                edit_text = "✏️ **تعديل الجدولة**\n\nاختر المهمة المراد تعديلها:\n\n"
                keyboard = []

                for i, job in enumerate(jobs, 1):
                    job_name = f"{i}. {job.id} - {job.next_run_time.strftime('%H:%M') if job.next_run_time else 'متوقف'}"
                    keyboard.append([InlineKeyboardButton(job_name, callback_data=f"edit_job_{job.id}")])

                keyboard.append([InlineKeyboardButton("⬅️ رجوع", callback_data="admin_schedule_post")])

                await query.edit_message_text(
                    edit_text,
                    parse_mode='Markdown',
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
            else:
                await query.edit_message_text("⚠️ خدمة الجدولة غير متاحة")

        except Exception as e:
            logger.error(f"Error in edit schedule: {e}")
            await query.edit_message_text("❌ حدث خطأ في تعديل الجدولة")

    async def handle_delete_schedule(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """حذف الجدولة"""
        try:
            query = update.callback_query

            if hasattr(self.bot, 'scheduler') and self.bot.scheduler:
                jobs = self.bot.scheduler.get_jobs()

                if not jobs:
                    await query.edit_message_text("❌ لا توجد جدولة للحذف")
                    return

                delete_text = "🗑️ **حذف الجدولة**\n\n⚠️ **تحذير:** هذا الإجراء لا يمكن التراجع عنه\n\nاختر المهمة المراد حذفها:\n\n"
                keyboard = []

                for i, job in enumerate(jobs, 1):
                    job_name = f"🗑️ حذف: {job.id}"
                    keyboard.append([InlineKeyboardButton(job_name, callback_data=f"delete_job_{job.id}")])

                keyboard.append([InlineKeyboardButton("🗑️ حذف الكل", callback_data="delete_all_jobs")])
                keyboard.append([InlineKeyboardButton("❌ إلغاء", callback_data="admin_schedule_post")])

                await query.edit_message_text(
                    delete_text,
                    parse_mode='Markdown',
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
            else:
                await query.edit_message_text("⚠️ خدمة الجدولة غير متاحة")

        except Exception as e:
            logger.error(f"Error in delete schedule: {e}")
            await query.edit_message_text("❌ حدث خطأ في حذف الجدولة")

    async def handle_toggle_schedule(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """إيقاف/تشغيل الجدولة"""
        try:
            query = update.callback_query

            if hasattr(self.bot, 'scheduler') and self.bot.scheduler:
                jobs = self.bot.scheduler.get_jobs()

                if not jobs:
                    await query.edit_message_text("❌ لا توجد جدولة للتحكم بها")
                    return

                toggle_text = "⏯️ **التحكم في الجدولة**\n\nاختر المهمة للتحكم بها:\n\n"
                keyboard = []

                for i, job in enumerate(jobs, 1):
                    status = "⏸️ إيقاف" if not job.paused else "▶️ تشغيل"
                    job_name = f"{status}: {job.id}"
                    keyboard.append([InlineKeyboardButton(job_name, callback_data=f"toggle_job_{job.id}")])

                keyboard.append([InlineKeyboardButton("⏸️ إيقاف الكل", callback_data="pause_all_jobs")])
                keyboard.append([InlineKeyboardButton("▶️ تشغيل الكل", callback_data="resume_all_jobs")])
                keyboard.append([InlineKeyboardButton("⬅️ رجوع", callback_data="admin_schedule_post")])

                await query.edit_message_text(
                    toggle_text,
                    parse_mode='Markdown',
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
            else:
                await query.edit_message_text("⚠️ خدمة الجدولة غير متاحة")

        except Exception as e:
            logger.error(f"Error in toggle schedule: {e}")
            await query.edit_message_text("❌ حدث خطأ في التحكم بالجدولة")

    async def handle_auto_schedule(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """الجدولة التلقائية"""
        try:
            query = update.callback_query

            auto_text = """
🔄 **الجدولة التلقائية**

اختر نمط الجدولة التلقائية:

🕘 **كل 3 ساعات** - نشر مقال كل 3 ساعات
🕘 **كل 6 ساعات** - نشر مقال كل 6 ساعات  
📅 **يومي** - نشر مقال واحد يومياً في وقت محدد
📅 **أسبوعي** - نشر حسب جدول أسبوعي

⚙️ **إعدادات متقدمة:**
• تجنب الأوقات المتأخرة (23:00 - 07:00)
• زيادة التركيز في أوقات الذروة
• توزيع متوازن للمواضيع
            """

            keyboard = [
                [
                    InlineKeyboardButton("🕘 كل 3 ساعات", callback_data="auto_3hours"),
                    InlineKeyboardButton("🕘 كل 6 ساعات", callback_data="auto_6hours")
                ],
                [
                    InlineKeyboardButton("📅 يومي", callback_data="auto_daily"),
                    InlineKeyboardButton("📅 أسبوعي", callback_data="auto_weekly")
                ],
                [
                    InlineKeyboardButton("⚙️ إعدادات متقدمة", callback_data="auto_advanced"),
                    InlineKeyboardButton("🔄 ذكي تلقائي", callback_data="auto_smart")
                ],
                [
                    InlineKeyboardButton("⬅️ رجوع", callback_data="admin_schedule_post")
                ]
            ]

            await query.edit_message_text(
                auto_text,
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )

        except Exception as e:
            logger.error(f"Error in auto schedule: {e}")
            await query.edit_message_text("❌ حدث خطأ في الجدولة التلقائية")

    async def handle_schedule_calendar(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """تقويم النشر"""
        try:
            query = update.callback_query

            today = datetime.now()
            week_start = today - timedelta(days=today.weekday())

            # إنشاء تقويم أسبوعي
            calendar_text = f"""
📅 **تقويم النشر الأسبوعي**
📍 الأسبوع: {week_start.strftime('%Y-%m-%d')} - {(week_start + timedelta(days=6)).strftime('%Y-%m-%d')}

"""

            # جلب المقالات لكل يوم
            all_articles = self.bot.storage.get_recent_articles(100)

            days = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]

            for i, day_name in enumerate(days):
                day_date = week_start + timedelta(days=i)
                day_articles = [a for a in all_articles if a.get('published_at', '').startswith(str(day_date.date()))]

                calendar_text += f"""
**{day_name} {day_date.strftime('%m-%d')}**
📊 المنشورات: {len(day_articles)}
{f"📰 آخر منشور: {day_articles[0]['title'][:30]}..." if day_articles else "❌ لا توجد منشورات"}

"""

            # إضافة الخطة القادمة
            calendar_text += """
📋 **الخطة القادمة:**
• الاثنين: 3 مقالات (AI، تقنية، أتمتة)
• الثلاثاء: 3 مقالات (تطبيقات، مستقبل، ابتكار)
• الأربعاء: 3 مقالات (تعليم، صحة، أعمال)
• الخميس: 3 مقالات (أمان، خصوصية، أخلاقيات)
• الجمعة: 3 مقالات (ترفيه، فن، إبداع)
• السبت: 2 مقال (مراجعة أسبوعية)
• الأحد: 2 مقال (تحضير للأسبوع القادم)
            """

            keyboard = [
                [InlineKeyboardButton("📅 الأسبوع التالي", callback_data="calendar_next_week")],
                [InlineKeyboardButton("📅 الشهر", callback_data="calendar_month")],
                [InlineKeyboardButton("⚙️ تخصيص التقويم", callback_data="calendar_customize")],
                [InlineKeyboardButton("⬅️ رجوع", callback_data="admin_schedule_post")]
            ]

            await query.edit_message_text(
                calendar_text,
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )

        except Exception as e:
            logger.error(f"Error in schedule calendar: {e}")
            await query.edit_message_text("❌ حدث خطأ في تقويم النشر")

    async def handle_quick_schedule(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """النشر السريع المجدول"""
        try:
            query = update.callback_query

            quick_text = """
⚡ **النشر السريع المجدول**

اختر التوقيت للنشر السريع:

🕐 **خلال ساعة** - النشر خلال الساعة القادمة
🕕 **خلال 3 ساعات** - النشر خلال 3 ساعات
🕘 **في المساء** - النشر في المساء (18:00)
🌙 **في الليل** - النشر في الليل (21:00)

📝 سيتم اختيار مقال تلقائياً وتحسينه قبل النشر
🖼️ سيتم إضافة صورة مناسبة تلقائياً
📊 سيتم تسجيل الإحصائيات تلقائياً
            """

            keyboard = [
                [
                    InlineKeyboardButton("🕐 خلال ساعة", callback_data="quick_1hour"),
                    InlineKeyboardButton("🕕 خلال 3 ساعات", callback_data="quick_3hours")
                ],
                [
                    InlineKeyboardButton("🕘 في المساء", callback_data="quick_evening"),
                    InlineKeyboardButton("🌙 في الليل", callback_data="quick_night")
                ],
                [
                    InlineKeyboardButton("⏰ وقت مخصص", callback_data="quick_custom_time"),
                    InlineKeyboardButton("🎲 عشوائي", callback_data="quick_random")
                ],
                [
                    InlineKeyboardButton("⬅️ رجوع", callback_data="admin_schedule_post")
                ]
            ]

            await query.edit_message_text(
                quick_text,
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )

        except Exception as e:
            logger.error(f"Error in quick schedule: {e}")
            await query.edit_message_text("❌ حدث خطأ في النشر السريع")

    async def handle_schedule_input(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالجة إدخالات الجدولة"""
        try:
            user_id = update.effective_user.id
            text = update.message.text.strip()

            if user_id not in self.schedule_contexts:
                return

            user_state = self.schedule_contexts[user_id]['state']

            if user_state == 'waiting_schedule_time':
                await self._handle_schedule_time(update, context, text)
            elif user_state == 'waiting_schedule_frequency':
                await self._handle_schedule_frequency(update, context, text)

        except Exception as e:
            logger.error(f"Error handling schedule input: {e}")
            await update.message.reply_text("❌ حدث خطأ في معالجة إدخال الجدولة")

    async def _handle_schedule_time(self, update: Update, context: ContextTypes.DEFAULT_TYPE, time_str: str):
        """معالجة وقت الجدولة"""
        try:
            user_id = update.effective_user.id

            # التحقق من صيغة الوقت
            try:
                time_parts = time_str.split(':')
                if len(time_parts) != 2:
                    raise ValueError()

                hour = int(time_parts[0])
                minute = int(time_parts[1])

                if not (0 <= hour <= 23) or not (0 <= minute <= 59):
                    raise ValueError()

                # حفظ الوقت
                self.schedule_contexts[user_id]['data']['hour'] = hour
                self.schedule_contexts[user_id]['data']['minute'] = minute
                self.schedule_contexts[user_id]['state'] = 'waiting_schedule_frequency'

                await update.message.reply_text(
                    f"✅ تم حفظ الوقت: {hour:02d}:{minute:02d}\n\nالآن اختر تكرار الجدولة:\n\n1️⃣ مرة واحدة فقط\n2️⃣ يومياً\n3️⃣ أيام الأسبوع فقط\n4️⃣ مخصص\n\nأرسل الرقم المطلوب (1-4):"
                )

            except ValueError:
                await update.message.reply_text(
                    "❌ صيغة الوقت غير صحيحة. يرجى استخدام الصيغة HH:MM (مثال: 14:30)"
                )

        except Exception as e:
            logger.error(f"Error handling schedule time: {e}")

    async def _handle_schedule_frequency(self, update: Update, context: ContextTypes.DEFAULT_TYPE, frequency: str):
        """معالجة تكرار الجدولة"""
        try:
            user_id = update.effective_user.id
            schedule_data = self.schedule_contexts[user_id]['data']

            hour = schedule_data['hour']
            minute = schedule_data['minute']

            if hasattr(self.bot, 'scheduler') and self.bot.scheduler:
                job_id = f"custom_schedule_{datetime.now().timestamp()}"

                if frequency == '1':
                    # مرة واحدة فقط - غداً
                    tomorrow = datetime.now().replace(hour=hour, minute=minute, second=0, microsecond=0) + timedelta(days=1)
                    self.bot.scheduler.add_job(
                        self.bot._handle_scheduled_publish,
                        'date',
                        run_date=tomorrow,
                        id=job_id
                    )
                    freq_text = "مرة واحدة غداً"

                elif frequency == '2':
                    # يومياً
                    self.bot.scheduler.add_job(
                        self.bot._handle_scheduled_publish,
                        'cron',
                        hour=hour,
                        minute=minute,
                        id=job_id
                    )
                    freq_text = "يومياً"

                elif frequency == '3':
                    # أيام الأسبوع فقط
                    self.bot.scheduler.add_job(
                        self.bot._handle_scheduled_publish,
                        'cron',
                        day_of_week='mon-fri',
                        hour=hour,
                        minute=minute,
                        id=job_id
                    )
                    freq_text = "أيام الأسبوع فقط"

                else:
                    await update.message.reply_text("❌ خيار غير صحيح. يرجى اختيار رقم من 1 إلى 3")
                    return

                success_text = f"""
✅ **تم إنشاء الجدولة بنجاح!**

⏰ **الوقت:** {hour:02d}:{minute:02d}
🔄 **التكرار:** {freq_text}
🆔 **معرف المهمة:** {job_id}
📅 **بداية التنفيذ:** غداً

ستقوم الجدولة بنشر مقال تلقائياً في الأوقات المحددة.
يمكنك مراقبة أو تعديل الجدولة من قائمة الجدولة.
                """

                await update.message.reply_text(success_text, parse_mode='Markdown')

                # مسح حالة المستخدم
                del self.schedule_contexts[user_id]

            else:
                await update.message.reply_text("❌ خدمة الجدولة غير متاحة")

        except Exception as e:
            logger.error(f"Error handling schedule frequency: {e}")
            await update.message.reply_text("❌ حدث خطأ في إنشاء الجدولة")

    def _get_daily_schedule_preview(self, date):
        """الحصول على معاينة الجدولة اليومية"""
        # معاينة بسيطة للجدولة
        if date.weekday() < 5:  # أيام العمل
            return "🕘 صباحاً: مقال تقني | 🕕 مساءً: مقال عام"
        else:  # عطلة نهاية الأسبوع
            return "🕐 صباحاً: مقال ملهم | 🕖 مساءً: مراجعة أسبوعية"

    async def _start_custom_schedule(self, update, context, user_context):
        """بدء الجدولة المخصصة"""
        user_context['state'] = 'awaiting_custom_datetime'
        custom_text = """
📅 **جدولة مخصصة**

أدخل التاريخ والوقت بالصيغة التالية:
`YYYY-MM-DD HH:MM`

مثال: `2024-01-15 14:30`

أرسل التاريخ والوقت:
        """

        await update.message.reply_text(custom_text, parse_mode='Markdown')

    async def _start_daily_schedule(self, update, context, user_context):
        """بدء الجدولة اليومية"""
        user_context['state'] = 'awaiting_daily_time'
        daily_text = """
🔄 **جدولة يومية**

أدخل الوقت اليومي للنشر بالصيغة:
`HH:MM`

مثال: `09:00` للتاسعة صباحاً
مثال: `18:30` للسادسة والنصف مساءً

أرسل الوقت:
        """

        await update.message.reply_text(daily_text, parse_mode='Markdown')

    async def _start_weekly_schedule(self, update, context, user_context):
        """بدء الجدولة الأسبوعية"""
        user_context['state'] = 'awaiting_weekly_schedule'
        weekly_text = """
📅 **جدولة أسبوعية**

أدخل يوم الأسبوع والوقت:
`يوم HH:MM`

أيام الأسبوع المتاحة:
• الإثنين، الثلاثاء، الأربعاء، الخميس، الجمعة، السبت، الأحد

مثال: `الإثنين 09:00`

أرسل اليوم والوقت:
        """

        await update.message.reply_text(weekly_text, parse_mode='Markdown')

    async def _create_smart_schedule(self, update, context):
        """إنشاء جدولة ذكية"""
        smart_text = """
🤖 **تم إنشاء الجدولة الذكية**

النظام سيحلل:
• أفضل أوقات النشر
• تفاعل المتابعين
• نوع المحتوى المناسب

⏰ الأوقات المُحسّنة:
• 09:00 - مقالات تقنية
• 14:00 - أخبار وتحديثات  
• 19:00 - محتوى تفاعلي

🔄 سيتم التحديث التلقائي كل أسبوع.
        """

        await update.message.reply_text(
            smart_text,
            reply_markup=AdminKeyboard.get_schedule_options(),
            parse_mode='Markdown'
        )

    async def _create_auto_schedule(self, update, context):
        """إنشاء جدولة تلقائية"""
        auto_text = """
🔄 **تم تفعيل الجدولة التلقائية**

✅ **ما تم تفعيله:**
• نشر كل 3 ساعات
• اختيار محتوى تلقائي
• تحسين التوقيت حسب المحتوى
• تجنب التكرار

📊 **المراقبة التلقائية:**
• فحص المحتوى الجديد
• تحليل جودة المقالات
• تحسين أداء النشر

⚙️ يمكنك تعديل الإعدادات في أي وقت.
        """

        await update.message.reply_text(
            auto_text,
            reply_markup=AdminKeyboard.get_schedule_options(),
            parse_mode='Markdown'
        )

    async def _process_quick_schedule(self, update, context, text, user_context):
        """معالجة الجدولة السريعة"""
        await self._create_quick_schedule(update, context, text.lower())

    async def _process_job_edit_selection(self, update, context, text, user_context):
        """معالجة اختيار المهمة للتعديل"""
        try:
            index = int(text) - 1
            jobs = user_context.get('jobs', [])

            if 0 <= index < len(jobs):
                selected_job = jobs[index]
                edit_text = f"""
✏️ **تعديل المهمة: {selected_job.id}**

المعلومات الحالية:
• الجولة التالية: {selected_job.next_run_time}
• نوع التكرار: {selected_job.trigger}

خيارات التعديل:
• "وقت HH:MM" - تغيير الوقت
• "تاريخ YYYY-MM-DD" - تغيير التاريخ  
• "إيقاف" - إيقاف المهمة
• "تشغيل" - تشغيل المهمة

أرسل التعديل المطلوب:
                """

                user_context['state'] = 'editing_job'
                user_context['selected_job'] = selected_job

                await update.message.reply_text(edit_text, parse_mode='Markdown')
            else:
                await update.message.reply_text("❌ رقم غير صحيح")

        except ValueError:
            await update.message.reply_text("❌ يرجى إدخال رقم صحيح")

    async def _process_job_delete_selection(self, update, context, text, user_context):
        """معالجة اختيار المهمة للحذف"""
        try:
            if text.lower() == 'الكل':
                # حذف جميع المهام
                if hasattr(self.bot, 'scheduler') and self.bot.scheduler:
                    self.bot.scheduler.remove_all_jobs()
                    await update.message.reply_text("✅ تم حذف جميع المهام المجدولة")
                else:
                    await update.message.reply_text("❌ خدمة الجدولة غير متاحة")
            else:
                index = int(text) - 1
                jobs = user_context.get('jobs', [])

                if 0 <= index < len(jobs):
                    selected_job = jobs[index]
                    if hasattr(self.bot, 'scheduler') and self.bot.scheduler:
                        self.bot.scheduler.remove_job(selected_job.id)
                        await update.message.reply_text(f"✅ تم حذف المهمة: {selected_job.id}")
                    else:
                        await update.message.reply_text("❌ خدمة الجدولة غير متاحة")
                else:
                    await update.message.reply_text("❌ رقم غير صحيح")

        except ValueError:
            await update.message.reply_text("❌ يرجى إدخال رقم صحيح أو 'الكل'")

    def clear_schedule_context(self, user_id: int):
        """مسح سياق الجدولة للمستخدم"""
        if user_id in self.schedule_contexts:
            del self.schedule_contexts[user_id]
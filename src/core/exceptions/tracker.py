
import logging
import sqlite3
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import json
import traceback

class ErrorTracker:
    def __init__(self, db_path: str = "error_logs.db"):
        self.db_path = db_path
        self.logger = logging.getLogger(__name__)
        self._init_database()
        
        # إعداد logger مخصص للأخطاء
        self._setup_error_logger()
    
    def _init_database(self):
        """إنشاء جدول الأخطاء في قاعدة البيانات"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS error_logs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT NOT NULL,
                        error_type TEXT NOT NULL,
                        error_message TEXT NOT NULL,
                        error_details TEXT,
                        component TEXT NOT NULL,
                        severity TEXT NOT NULL DEFAULT 'ERROR',
                        resolved BOOLEAN DEFAULT FALSE,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS api_status (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        api_name TEXT NOT NULL,
                        status TEXT NOT NULL,
                        last_check TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        error_count INTEGER DEFAULT 0,
                        last_error TEXT
                    )
                ''')
                
                conn.commit()
                self.logger.info("Error tracking database initialized")
                
        except Exception as e:
            self.logger.error(f"Error initializing error tracking database: {e}")
    
    def _setup_error_logger(self):
        """إعداد logger مخصص لحفظ الأخطاء في ملف"""
        error_logger = logging.getLogger('error_tracker')
        error_logger.setLevel(logging.ERROR)
        
        # إنشاء handler للملف
        if not os.path.exists('logs'):
            os.makedirs('logs')
            
        file_handler = logging.FileHandler('logs/error_log.txt', encoding='utf-8')
        file_handler.setLevel(logging.ERROR)
        
        # تنسيق الرسائل
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        
        error_logger.addHandler(file_handler)
        self.error_logger = error_logger
    
    def log_error(self, error_type: str, error_message: str, component: str, 
                  severity: str = 'ERROR', error_details: str = None):
        """تسجيل خطأ جديد"""
        try:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # حفظ في قاعدة البيانات
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO error_logs 
                    (timestamp, error_type, error_message, error_details, component, severity)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (timestamp, error_type, error_message, error_details, component, severity))
                conn.commit()
            
            # حفظ في ملف الـ log
            log_message = f"[{component}] {error_type}: {error_message}"
            if error_details:
                log_message += f" | Details: {error_details}"
            
            if severity == 'CRITICAL':
                self.error_logger.critical(log_message)
            elif severity == 'ERROR':
                self.error_logger.error(log_message)
            elif severity == 'WARNING':
                self.error_logger.warning(log_message)
            
            print(f"🔴 Error logged: {error_type} in {component}")
            
        except Exception as e:
            print(f"Failed to log error: {e}")
    
    def log_api_status(self, api_name: str, status: str, error_message: str = None):
        """تسجيل حالة API"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # التحقق من وجود API في الجدول
                cursor.execute('SELECT id, error_count FROM api_status WHERE api_name = ?', (api_name,))
                result = cursor.fetchone()
                
                if result:
                    api_id, current_error_count = result
                    new_error_count = current_error_count + 1 if status == 'ERROR' else 0
                    
                    cursor.execute('''
                        UPDATE api_status 
                        SET status = ?, last_check = CURRENT_TIMESTAMP, 
                            error_count = ?, last_error = ?
                        WHERE id = ?
                    ''', (status, new_error_count, error_message, api_id))
                else:
                    error_count = 1 if status == 'ERROR' else 0
                    cursor.execute('''
                        INSERT INTO api_status (api_name, status, error_count, last_error)
                        VALUES (?, ?, ?, ?)
                    ''', (api_name, status, error_count, error_message))
                
                conn.commit()
                
        except Exception as e:
            print(f"Failed to log API status: {e}")
    
    def get_recent_errors(self, hours: int = 24) -> List[Dict]:
        """الحصول على الأخطاء الحديثة"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                since_time = (datetime.now() - timedelta(hours=hours)).strftime('%Y-%m-%d %H:%M:%S')
                
                cursor.execute('''
                    SELECT timestamp, error_type, error_message, component, severity
                    FROM error_logs 
                    WHERE timestamp >= ?
                    ORDER BY timestamp DESC
                    LIMIT 50
                ''', (since_time,))
                
                errors = []
                for row in cursor.fetchall():
                    errors.append({
                        'timestamp': row[0],
                        'error_type': row[1],
                        'error_message': row[2],
                        'component': row[3],
                        'severity': row[4]
                    })
                
                return errors
                
        except Exception as e:
            self.logger.error(f"Error getting recent errors: {e}")
            return []
    
    def get_api_status_report(self) -> Dict:
        """تقرير حالة جميع APIs"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT api_name, status, last_check, error_count, last_error
                    FROM api_status
                    ORDER BY last_check DESC
                ''')
                
                apis = {}
                for row in cursor.fetchall():
                    apis[row[0]] = {
                        'status': row[1],
                        'last_check': row[2],
                        'error_count': row[3],
                        'last_error': row[4]
                    }
                
                return apis
                
        except Exception as e:
            self.logger.error(f"Error getting API status: {e}")
            return {}
    
    def get_error_summary(self) -> Dict:
        """ملخص الأخطاء"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # إجمالي الأخطاء
                cursor.execute('SELECT COUNT(*) FROM error_logs')
                total_errors = cursor.fetchone()[0]
                
                # أخطاء اليوم
                today = datetime.now().strftime('%Y-%m-%d')
                cursor.execute('SELECT COUNT(*) FROM error_logs WHERE timestamp >= ?', (today,))
                today_errors = cursor.fetchone()[0]
                
                # أخطاء حسب النوع
                cursor.execute('''
                    SELECT component, COUNT(*) as count
                    FROM error_logs
                    WHERE timestamp >= ?
                    GROUP BY component
                    ORDER BY count DESC
                ''', (today,))
                
                component_errors = dict(cursor.fetchall())
                
                # أخطاء حسب الشدة
                cursor.execute('''
                    SELECT severity, COUNT(*) as count
                    FROM error_logs
                    WHERE timestamp >= ?
                    GROUP BY severity
                ''', (today,))
                
                severity_errors = dict(cursor.fetchall())
                
                return {
                    'total_errors': total_errors,
                    'today_errors': today_errors,
                    'component_errors': component_errors,
                    'severity_errors': severity_errors
                }
                
        except Exception as e:
            self.logger.error(f"Error getting error summary: {e}")
            return {}
    
    def generate_error_report(self) -> str:
        """إنشاء تقرير شامل للأخطاء"""
        try:
            summary = self.get_error_summary()
            recent_errors = self.get_recent_errors(24)
            api_status = self.get_api_status_report()
            
            report = f"""
📊 **تقرير الأخطاء - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}**

## ملخص الأخطاء:
- إجمالي الأخطاء: {summary.get('total_errors', 0)}
- أخطاء اليوم: {summary.get('today_errors', 0)}

## الأخطاء حسب المكون:
"""
            
            for component, count in summary.get('component_errors', {}).items():
                report += f"- {component}: {count} خطأ\n"
            
            report += "\n## الأخطاء حسب الشدة:\n"
            for severity, count in summary.get('severity_errors', {}).items():
                emoji = "🔴" if severity == "CRITICAL" else "🟠" if severity == "ERROR" else "🟡"
                report += f"- {emoji} {severity}: {count}\n"
            
            report += "\n## حالة APIs:\n"
            for api_name, status in api_status.items():
                status_emoji = "✅" if status['status'] == 'OK' else "❌"
                report += f"- {status_emoji} {api_name}: {status['status']} (أخطاء: {status['error_count']})\n"
            
            report += f"\n## آخر 10 أخطاء:\n"
            for error in recent_errors[:10]:
                timestamp = error['timestamp']
                severity_emoji = "🔴" if error['severity'] == "CRITICAL" else "🟠" if error['severity'] == "ERROR" else "🟡"
                report += f"- {severity_emoji} [{timestamp}] {error['component']}: {error['error_type']}\n"
            
            return report
            
        except Exception as e:
            return f"خطأ في إنشاء التقرير: {str(e)}"
    
    def test_apis(self) -> Dict:
        """اختبار حالة جميع APIs"""
        results = {}
        
        # اختبار NewsAPI
        try:
            import requests
            api_key = os.getenv('NEWSAPI_KEY')
            if api_key:
                response = requests.get(f"https://newsapi.org/v2/everything?q=test&apiKey={api_key}", timeout=10)
                if response.status_code == 200:
                    results['NewsAPI'] = 'OK'
                    self.log_api_status('NewsAPI', 'OK')
                else:
                    results['NewsAPI'] = f'ERROR: {response.status_code}'
                    self.log_api_status('NewsAPI', 'ERROR', f"HTTP {response.status_code}")
            else:
                results['NewsAPI'] = 'ERROR: No API key'
                self.log_api_status('NewsAPI', 'ERROR', 'No API key found')
        except Exception as e:
            results['NewsAPI'] = f'ERROR: {str(e)}'
            self.log_api_status('NewsAPI', 'ERROR', str(e))
        
        # اختبار Gemini API
        try:
            import requests
            api_key = os.getenv('GEMINI_API_KEY')
            if api_key:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
                payload = {
                    "contents": [{"parts": [{"text": "test"}]}]
                }
                response = requests.post(url, json=payload, timeout=10)
                if response.status_code == 200:
                    results['Gemini'] = 'OK'
                    self.log_api_status('Gemini', 'OK')
                else:
                    results['Gemini'] = f'ERROR: {response.status_code}'
                    self.log_api_status('Gemini', 'ERROR', f"HTTP {response.status_code}")
            else:
                results['Gemini'] = 'ERROR: No API key'
                self.log_api_status('Gemini', 'ERROR', 'No API key found')
        except Exception as e:
            results['Gemini'] = f'ERROR: {str(e)}'
            self.log_api_status('Gemini', 'ERROR', str(e))
        
        # اختبار Unsplash API
        try:
            import requests
            api_key = os.getenv('UNSPLASH_API_KEY')
            if api_key:
                headers = {'Authorization': f'Client-ID {api_key}'}
                response = requests.get("https://api.unsplash.com/photos/random", headers=headers, timeout=10)
                if response.status_code == 200:
                    results['Unsplash'] = 'OK'
                    self.log_api_status('Unsplash', 'OK')
                else:
                    results['Unsplash'] = f'ERROR: {response.status_code}'
                    self.log_api_status('Unsplash', 'ERROR', f"HTTP {response.status_code}")
            else:
                results['Unsplash'] = 'ERROR: No API key'
                self.log_api_status('Unsplash', 'ERROR', 'No API key found')
        except Exception as e:
            results['Unsplash'] = f'ERROR: {str(e)}'
            self.log_api_status('Unsplash', 'ERROR', str(e))
        
        # اختبار Telegram Bot API
        try:
            import requests
            bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
            if bot_token:
                response = requests.get(f"https://api.telegram.org/bot{bot_token}/getMe", timeout=10)
                if response.status_code == 200:
                    results['Telegram_Bot'] = 'OK'
                    self.log_api_status('Telegram_Bot', 'OK')
                else:
                    results['Telegram_Bot'] = f'ERROR: {response.status_code}'
                    self.log_api_status('Telegram_Bot', 'ERROR', f"HTTP {response.status_code}")
            else:
                results['Telegram_Bot'] = 'ERROR: No bot token'
                self.log_api_status('Telegram_Bot', 'ERROR', 'No bot token found')
        except Exception as e:
            results['Telegram_Bot'] = f'ERROR: {str(e)}'
            self.log_api_status('Telegram_Bot', 'ERROR', str(e))
        
        return results
    
    # Enhanced Telegram-specific Error Tracking
    def log_telegram_error(self, error_type: str, error_details: Dict, component: str = 'telegram'):
        """تسجيل أخطاء تليجرام المحددة"""
        try:
            error_message = error_details.get('message', 'Unknown Telegram error')
            error_code = error_details.get('error_code', 0)
            
            # تحديد شدة الخطأ بناءً على نوع خطأ تليجرام
            if error_code in [401, 403]:  # Unauthorized or Forbidden
                severity = 'CRITICAL'
            elif error_code in [429]:  # Rate limit
                severity = 'WARNING'
            elif error_code >= 500:  # Server errors
                severity = 'ERROR'
            else:
                severity = 'ERROR'
            
            detailed_message = f"Code: {error_code}, Message: {error_message}"
            
            self.log_error(
                error_type=error_type,
                error_message=detailed_message,
                component=component,
                severity=severity,
                error_details=json.dumps(error_details)
            )
            
        except Exception as e:
            print(f"Failed to log Telegram error: {e}")
    
    def log_channel_publish_error(self, post_data: Dict, error: Exception):
        """تسجيل أخطاء النشر على القناة"""
        try:
            error_details = {
                'post_title': post_data.get('title', 'Unknown'),
                'post_url': post_data.get('url', ''),
                'channel_id': os.getenv('TELEGRAM_CHANNEL_ID', 'Unknown'),
                'error': str(error),
                'error_type': type(error).__name__
            }
            
            self.log_telegram_error(
                error_type='channel_publish_failed',
                error_details=error_details,
                component='channel_publisher'
            )
            
        except Exception as e:
            print(f"Failed to log channel publish error: {e}")
    
    def log_bot_command_error(self, command: str, user_id: int, error: Exception):
        """تسجيل أخطاء أوامر البوت"""
        try:
            error_details = {
                'command': command,
                'user_id': user_id,
                'error': str(error),
                'error_type': type(error).__name__,
                'timestamp': datetime.now().isoformat()
            }
            
            self.log_telegram_error(
                error_type='bot_command_error',
                error_details=error_details,
                component='telegram_bot'
            )
            
        except Exception as e:
            print(f"Failed to log bot command error: {e}")
    
    def log_scheduler_error(self, job_id: str, error: Exception):
        """تسجيل أخطاء الجدولة"""
        try:
            error_details = {
                'job_id': job_id,
                'error': str(error),
                'error_type': type(error).__name__,
                'timestamp': datetime.now().isoformat()
            }
            
            self.log_error(
                error_type='scheduler_job_failed',
                error_message=str(error),
                component='scheduler',
                severity='ERROR',
                error_details=json.dumps(error_details)
            )
            
        except Exception as e:
            print(f"Failed to log scheduler error: {e}")
    
    def get_telegram_error_summary(self, hours: int = 24) -> Dict:
        """ملخص أخطاء تليجرام"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                since_time = (datetime.now() - timedelta(hours=hours)).strftime('%Y-%m-%d %H:%M:%S')
                
                # أخطاء تليجرام
                cursor.execute('''
                    SELECT error_type, COUNT(*) as count
                    FROM error_logs 
                    WHERE component IN ('telegram', 'telegram_bot', 'channel_publisher')
                    AND timestamp >= ?
                    GROUP BY error_type
                    ORDER BY count DESC
                ''', (since_time,))
                
                telegram_errors = dict(cursor.fetchall())
                
                # أخطاء الجدولة
                cursor.execute('''
                    SELECT COUNT(*) 
                    FROM error_logs 
                    WHERE component = 'scheduler' AND timestamp >= ?
                ''', (since_time,))
                
                scheduler_errors = cursor.fetchone()[0]
                
                # أخطاء API
                cursor.execute('''
                    SELECT api_name, error_count
                    FROM api_status
                    WHERE api_name IN ('Telegram_Bot', 'NewsAPI', 'Gemini', 'Unsplash')
                ''')
                
                api_errors = dict(cursor.fetchall())
                
                return {
                    'telegram_errors': telegram_errors,
                    'scheduler_errors': scheduler_errors,
                    'api_errors': api_errors,
                    'period_hours': hours,
                    'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
                
        except Exception as e:
            self.logger.error(f"Error getting Telegram error summary: {e}")
            return {}
    
    def generate_telegram_health_report(self) -> str:
        """تقرير صحة نظام تليجرام"""
        try:
            summary = self.get_telegram_error_summary(24)
            api_status = self.get_api_status_report()
            
            report = f"""
🤖 **تقرير صحة نظام تليجرام - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}**

## حالة APIs الأساسية:
"""
            
            # حالة APIs
            critical_apis = ['Telegram_Bot', 'NewsAPI', 'Gemini']
            for api in critical_apis:
                if api in api_status:
                    status = api_status[api]['status']
                    emoji = "✅" if status == 'OK' else "❌"
                    error_count = api_status[api]['error_count']
                    report += f"- {emoji} {api}: {status}"
                    if error_count > 0:
                        report += f" (🔴 {error_count} أخطاء)"
                    report += "\n"
                else:
                    report += f"- ⚠️ {api}: غير مختبر\n"
            
            # أخطاء تليجرام
            telegram_errors = summary.get('telegram_errors', {})
            if telegram_errors:
                report += "\n## أخطاء تليجرام (آخر 24 ساعة):\n"
                for error_type, count in telegram_errors.items():
                    report += f"- 🔴 {error_type}: {count} مرة\n"
            else:
                report += "\n✅ **لا توجد أخطاء تليجرام في آخر 24 ساعة**\n"
            
            # أخطاء الجدولة
            scheduler_errors = summary.get('scheduler_errors', 0)
            if scheduler_errors > 0:
                report += f"\n⚠️ **أخطاء الجدولة:** {scheduler_errors} خطأ\n"
            else:
                report += "\n✅ **الجدولة تعمل بدون أخطاء**\n"
            
            # توصيات
            report += "\n## التوصيات:\n"
            if any(api_status.get(api, {}).get('status') != 'OK' for api in critical_apis):
                report += "- 🔧 تحقق من مفاتيح APIs وصحة الاتصالات\n"
            
            if telegram_errors:
                report += "- 📝 راجع أخطاء تليجرام وحدث المعالجة حسب الحاجة\n"
            
            if scheduler_errors > 0:
                report += "- ⏰ تحقق من إعدادات الجدولة\n"
            
            if not telegram_errors and scheduler_errors == 0:
                report += "- 🎉 النظام يعمل بشكل مثالي، واصل المراقبة الدورية\n"
            
            return report
            
        except Exception as e:
            return f"خطأ في إنشاء تقرير صحة تليجرام: {str(e)}"
    
    def cleanup_old_errors(self, days: int = 30) -> int:
        """تنظيف الأخطاء القديمة"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cutoff_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d %H:%M:%S')
                
                cursor.execute('SELECT COUNT(*) FROM error_logs WHERE timestamp < ?', (cutoff_date,))
                count_before = cursor.fetchone()[0]
                
                cursor.execute('DELETE FROM error_logs WHERE timestamp < ?', (cutoff_date,))
                conn.commit()
                
                cleaned_count = count_before - cursor.rowcount
                self.logger.info(f"Cleaned {cleaned_count} old error records")
                return cleaned_count
                
        except Exception as e:
            self.logger.error(f"Error cleaning old errors: {e}")
            return 0

# مثيل عام لاستخدامه في التطبيق
error_tracker = ErrorTracker()

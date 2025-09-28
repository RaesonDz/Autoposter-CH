
import requests
import os
import logging
from typing import Optional, Dict
import json
from datetime import datetime
from src.services.content.strategy import ContentStrategy

logger = logging.getLogger(__name__)

class ContentTranslator:
    def __init__(self):
        self.api_key = os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("Gemini API key not found in environment variables")
        
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"
        self.content_strategy = ContentStrategy()
        
    def translate_to_arabic(self, text: str) -> Optional[str]:
        """Translate English text to Arabic using Gemini API via REST"""
        try:
            prompt = f"""
            قم بترجمة النص التالي من الإنجليزية إلى العربية مع مراعاة:
            1. الدقة في الترجمة والمعنى
            2. استخدام المصطلحات التقنية المناسبة في الذكاء الاصطناعي
            3. الحفاظ على الطابع الاحترافي والعلمي
            4. استخدام اللغة العربية الفصحى المبسطة
            
            النص المراد ترجمته:
            {text}
            
            قدم الترجمة العربية فقط بدون أي إضافات أو تفسيرات.
            """
            
            url = f"{self.base_url}/models/gemini-1.5-flash:generateContent"
            
            headers = {
                'Content-Type': 'application/json'
            }
            
            payload = {
                "contents": [
                    {
                        "parts": [
                            {
                                "text": prompt
                            }
                        ]
                    }
                ]
            }
            
            params = {
                'key': self.api_key
            }
            
            response = requests.post(url, 
                                   headers=headers, 
                                   json=payload, 
                                   params=params,
                                   timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                if 'candidates' in result and len(result['candidates']) > 0:
                    text_content = result['candidates'][0]['content']['parts'][0]['text']
                    logger.info("Successfully translated text to Arabic")
                    return text_content.strip()
                else:
                    logger.error("No content in Gemini API response")
                    return None
            else:
                logger.error(f"Gemini API error: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error translating to Arabic: {e}")
            return None
    
    def enhance_content(self, article_data: Dict) -> Optional[Dict]:
        """تحسين وإثراء محتوى المقال باستخدام استراتيجية المحتوى"""
        try:
            title = article_data.get('title', '')
            content = article_data.get('content', '')
            description = article_data.get('description', '')
            
            # الحصول على استراتيجية المحتوى لليوم
            today_content = self.content_strategy.get_daily_content(datetime.now())
            
            prompt = f"""
            أنت خبير في إنتاج المحتوى العربي حول الذكاء الاصطناعي والأتمتة. مهمتك تحسين المقال التالي ليكون:

            **السياق الموضوعي لليوم:**
            - الموضوع الأساسي: {today_content['topic']}
            - محور الأسبوع: {today_content['week_theme']}
            - التركيز الشهري: {today_content['month']}

            **المقال الأصلي:**
            العنوان: {title}
            الوصف: {description}
            المحتوى: {content[:1500]}...

            **المطلوب إنتاجه:**

            ## العنوان المحسّن:
            [اكتب عنواناً جذاباً ومهنياً باللغة العربية يربط بين المقال والموضوع اليومي]

            ## المحتوى المطوّر:

            ### الفقرة الافتتاحية:
            [فقرة جذابة تلخص أهمية الموضوع في سياق {today_content['week_theme']}]

            ### المحتوى الأساسي:
            [2-3 فقرات تشرح الموضوع بطريقة مبسطة ومفيدة، مع ربطه بـ {today_content['topic']}]

            ### الخلاصة والدعوة للعمل:
            [فقرة ختامية تلخص الفوائد وتشجع على التفاعل]

            ## الهاشتاغات:
            [10-12 هاشتاغ متنوع باللغتين العربية والإنجليزية]

            **ملاحظات مهمة:**
            - استخدم لغة عربية واضحة ومهنية
            - اربط المحتوى بالتطبيقات العملية
            - أضف إحصائيات أو حقائق مثيرة إذا أمكن
            - اجعل المحتوى مناسباً لمنصة فيسبوك
            - التزم بالطابع التعليمي والإلهامي
            """
            
            url = f"{self.base_url}/models/gemini-1.5-flash:generateContent"
            
            headers = {
                'Content-Type': 'application/json'
            }
            
            payload = {
                "contents": [
                    {
                        "parts": [
                            {
                                "text": prompt
                            }
                        ]
                    }
                ]
            }
            
            params = {
                'key': self.api_key
            }
            
            response = requests.post(url, 
                                   headers=headers, 
                                   json=payload, 
                                   params=params,
                                   timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                if 'candidates' in result and len(result['candidates']) > 0:
                    enhanced_text = result['candidates'][0]['content']['parts'][0]['text']
                    
                    enhanced_data = {
                        'original_title': title,
                        'original_content': content,
                        'enhanced_content': enhanced_text.strip(),
                        'hashtags': self._extract_hashtags(enhanced_text),
                        'content_strategy': today_content,
                        'generation_date': datetime.now().isoformat()
                    }
                    
                    logger.info(f"Successfully enhanced content for topic: {today_content['topic']}")
                    return enhanced_data
                else:
                    logger.error("No content in Gemini API response for enhancement")
                    return None
            else:
                logger.error(f"Gemini API error during enhancement: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error enhancing content: {e}")
            return None
    
    def create_specialized_content(self, topic_type: str, article_data: Dict) -> Optional[Dict]:
        """إنشاء محتوى متخصص حسب نوع الموضوع"""
        try:
            content_templates = {
                "tutorial": """
                أنشئ دليلاً تعليمياً خطوة بخطوة حول {topic} يتضمن:
                - مقدمة توضح أهمية الموضوع
                - خطوات عملية واضحة
                - نصائح للتطبيق
                - أمثلة واقعية
                """,
                "analysis": """
                اكتب تحليلاً عميقاً لـ {topic} يشمل:
                - الوضع الحالي والاتجاهات
                - التحديات والفرص
                - التأثير على المستقبل
                - التوصيات العملية
                """,
                "case_study": """
                اعرض دراسة حالة حول {topic} تحتوي على:
                - وصف المشكلة أو التحدي
                - الحل المطبق
                - النتائج والفوائد
                - الدروس المستفادة
                """,
                "innovation": """
                اكتب عن أحدث الابتكارات في {topic} مع التركيز على:
                - التقنيات الجديدة
                - التطبيقات المبتكرة
                - التأثير المتوقع
                - الفرص المستقبلية
                """
            }
            
            template = content_templates.get(topic_type, content_templates["analysis"])
            today_content = self.content_strategy.get_daily_content(datetime.now())
            
            specialized_prompt = template.format(topic=today_content['topic'])
            
            return self._generate_with_template(specialized_prompt, article_data, today_content)
            
        except Exception as e:
            logger.error(f"Error creating specialized content: {e}")
            return None
    
    def _generate_with_template(self, template: str, article_data: Dict, content_strategy: Dict) -> Optional[Dict]:
        """إنتاج المحتوى باستخدام قالب محدد"""
        try:
            full_prompt = f"""
            {template}
            
            استند إلى المعلومات التالية:
            {article_data.get('content', '')[:1000]}
            
            اكتب محتوى احترافياً باللغة العربية مناسب لفيسبوك.
            """
            
            # باقي كود إرسال الطلب لـ Gemini...
            # (نفس الطريقة المستخدمة في enhance_content)
            
        except Exception as e:
            logger.error(f"Error generating with template: {e}")
            return None
    
    def summarize_article(self, content: str, max_length: int = 300) -> Optional[str]:
        """إنشاء ملخص مختصر للمقال باللغة العربية"""
        try:
            today_content = self.content_strategy.get_daily_content(datetime.now())
            
            prompt = f"""
            أنشئ ملخصاً مختصراً وجذاباً للمقال التالي باللغة العربية:
            
            السياق: {today_content['topic']}
            المحتوى: {content}
            
            المطلوب:
            - ملخص لا يتجاوز {max_length} حرف
            - لغة عربية واضحة ومهنية
            - التركيز على النقاط الأساسية
            - مناسب لجمهور وسائل التواصل الاجتماعي
            
            الملخص:
            """
            
            url = f"{self.base_url}/models/gemini-1.5-flash:generateContent"
            
            headers = {
                'Content-Type': 'application/json'
            }
            
            payload = {
                "contents": [
                    {
                        "parts": [
                            {
                                "text": prompt
                            }
                        ]
                    }
                ]
            }
            
            params = {
                'key': self.api_key
            }
            
            response = requests.post(url, 
                                   headers=headers, 
                                   json=payload, 
                                   params=params,
                                   timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                if 'candidates' in result and len(result['candidates']) > 0:
                    summary = result['candidates'][0]['content']['parts'][0]['text'].strip()
                    
                    # التأكد من عدم تجاوز الحد الأقصى
                    if len(summary) > max_length:
                        summary = summary[:max_length-3] + "..."
                    
                    logger.info("Successfully created article summary")
                    return summary
                else:
                    logger.error("No content in Gemini API response for summarization")
                    return None
            else:
                logger.error(f"Gemini API error during summarization: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error creating summary: {e}")
            return None
    
    def generate_social_media_caption(self, article_data: Dict) -> Optional[str]:
        """إنتاج تعليق جذاب لوسائل التواصل الاجتماعي"""
        try:
            title = article_data.get('title', '')
            enhanced_content = article_data.get('enhanced_content', '')
            today_content = self.content_strategy.get_daily_content(datetime.now())
            
            prompt = f"""
            أنشئ منشوراً جذاباً لفيسبوك حول موضوع الذكاء الاصطناعي التالي:
            
            الموضوع اليومي: {today_content['topic']}
            العنوان: {title}
            المحتوى: {enhanced_content[:500]}
            
            المطلوب:
            - منشور جذاب لفيسبوك باللغة العربية
            - استخدام إيموجي مناسبة
            - دعوة واضحة للتفاعل
            - هاشتاغات مناسبة
            - لا يتجاوز 400 حرف
            - طابع تعليمي وملهم
            
            أنشئ منشوراً يشجع على التفاعل والمشاركة.
            """
            
            url = f"{self.base_url}/models/gemini-1.5-flash:generateContent"
            
            headers = {
                'Content-Type': 'application/json'
            }
            
            payload = {
                "contents": [
                    {
                        "parts": [
                            {
                                "text": prompt
                            }
                        ]
                    }
                ]
            }
            
            params = {
                'key': self.api_key
            }
            
            response = requests.post(url, 
                                   headers=headers, 
                                   json=payload, 
                                   params=params,
                                   timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                if 'candidates' in result and len(result['candidates']) > 0:
                    caption = result['candidates'][0]['content']['parts'][0]['text'].strip()
                    logger.info("Successfully generated social media caption")
                    return caption
                else:
                    logger.error("No content in Gemini API response for caption generation")
                    return None
            else:
                logger.error(f"Gemini API error during caption generation: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error generating social media caption: {e}")
            return None
    
    def _extract_hashtags(self, text: str) -> list:
        """استخراج الهاشتاغات من المحتوى المحسّن"""
        import re
        hashtags = re.findall(r'#[\w\u0600-\u06FF]+', text)
        return hashtags

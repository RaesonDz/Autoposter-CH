
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import random

class ContentStrategy:
    def __init__(self):
        # محتوى لثلاثة أشهر - 90 يوم تقريباً
        self.content_themes = {
            "Month1": {
                "name": "أساسيات الذكاء الاصطناعي والأتمتة",
                "weeks": {
                    "week1": {
                        "theme": "مقدمة في الذكاء الاصطناعي",
                        "topics": [
                            "ما هو الذكاء الاصطناعي وكيف يعمل؟",
                            "تاريخ وتطور الذكاء الاصطناعي",
                            "الفرق بين الذكاء الاصطناعي والتعلم الآلي",
                            "أنواع الذكاء الاصطناعي: الضعيف والقوي والعام",
                            "تطبيقات الذكاء الاصطناعي في حياتنا اليومية",
                            "مستقبل الذكاء الاصطناعي والتوقعات",
                            "أهمية الذكاء الاصطناعي في العصر الرقمي"
                        ],
                        "keywords": [
                            "artificial intelligence basics",
                            "AI fundamentals",
                            "machine learning introduction",
                            "AI history evolution",
                            "AI applications daily life",
                            "AI future predictions",
                            "AI technology overview"
                        ]
                    },
                    "week2": {
                        "theme": "التعلم الآلي والشبكات العصبية",
                        "topics": [
                            "أساسيات التعلم الآلي وأنواعه",
                            "الشبكات العصبية الاصطناعية وعملها",
                            "التعلم العميق وتطبيقاته",
                            "خوارزميات التعلم الآلي الأساسية",
                            "معالجة البيانات والتحليل الذكي",
                            "التعلم بالتعزيز وتطبيقاته",
                            "أدوات التعلم الآلي الشائعة"
                        ],
                        "keywords": [
                            "machine learning algorithms",
                            "neural networks",
                            "deep learning applications",
                            "data processing AI",
                            "reinforcement learning",
                            "ML tools frameworks",
                            "artificial neural networks"
                        ]
                    },
                    "week3": {
                        "theme": "الأتمتة الذكية والروبوتات",
                        "topics": [
                            "مفهوم الأتمتة الذكية وفوائدها",
                            "الروبوتات والذكاء الاصطناعي",
                            "أتمتة العمليات الصناعية",
                            "الأتمتة في الخدمات المصرفية",
                            "روبوتات الدردشة والمساعدات الذكية",
                            "الأتمتة في النقل والمواصلات",
                            "مستقبل الأتمتة والوظائف"
                        ],
                        "keywords": [
                            "intelligent automation",
                            "robotics AI integration",
                            "industrial automation",
                            "banking automation",
                            "chatbots AI assistants",
                            "transportation automation",
                            "automation future jobs"
                        ]
                    },
                    "week4": {
                        "theme": "رؤية الحاسوب ومعالجة الصور",
                        "topics": [
                            "تقنيات رؤية الحاسوب والتطبيقات",
                            "معالجة الصور بالذكاء الاصطناعي",
                            "التعرف على الوجوه والأشياء",
                            "الواقع المعزز والذكاء الاصطناعي",
                            "تطبيقات الرؤية الحاسوبية في الطب",
                            "الأمان والمراقبة الذكية",
                            "مستقبل تقنيات الرؤية الحاسوبية"
                        ],
                        "keywords": [
                            "computer vision applications",
                            "image processing AI",
                            "facial recognition technology",
                            "augmented reality AI",
                            "medical computer vision",
                            "smart surveillance systems",
                            "computer vision future"
                        ]
                    }
                }
            },
            "Month2": {
                "name": "تطبيقات الذكاء الاصطناعي المتقدمة",
                "weeks": {
                    "week5": {
                        "theme": "معالجة اللغات الطبيعية",
                        "topics": [
                            "أساسيات معالجة اللغات الطبيعية",
                            "نماذج اللغة الكبيرة مثل GPT",
                            "الترجمة الآلية والذكاء الاصطناعي",
                            "تحليل المشاعر والآراء",
                            "إنتاج النصوص بالذكاء الاصطناعي",
                            "المساعدات الصوتية الذكية",
                            "مستقبل التفاعل بين الإنسان والآلة"
                        ],
                        "keywords": [
                            "natural language processing",
                            "large language models GPT",
                            "machine translation AI",
                            "sentiment analysis",
                            "AI text generation",
                            "voice assistants",
                            "human computer interaction"
                        ]
                    },
                    "week6": {
                        "theme": "الذكاء الاصطناعي في الصحة",
                        "topics": [
                            "تشخيص الأمراض بالذكاء الاصطناعي",
                            "اكتشاف الأدوية والعلاجات الجديدة",
                            "الجراحة الروبوتية والطب الدقيق",
                            "مراقبة الصحة والأجهزة الذكية",
                            "الطب الشخصي والجينات",
                            "الذكاء الاصطناعي في الطب النفسي",
                            "أخلاقيات الذكاء الاصطناعي في الطب"
                        ],
                        "keywords": [
                            "AI medical diagnosis",
                            "drug discovery AI",
                            "robotic surgery",
                            "health monitoring devices",
                            "personalized medicine",
                            "AI mental health",
                            "medical AI ethics"
                        ]
                    },
                    "week7": {
                        "theme": "الذكاء الاصطناعي في التعليم",
                        "topics": [
                            "التعلم الشخصي والتكيفي",
                            "منصات التعليم الذكية",
                            "تقييم الطلاب بالذكاء الاصطناعي",
                            "الواقع الافتراضي في التعليم",
                            "مساعدة ذوي الاحتياجات الخاصة",
                            "تطوير المناهج بالذكاء الاصطناعي",
                            "مستقبل التعليم والتكنولوجيا"
                        ],
                        "keywords": [
                            "personalized learning AI",
                            "intelligent tutoring systems",
                            "AI student assessment",
                            "virtual reality education",
                            "AI accessibility education",
                            "AI curriculum development",
                            "future education technology"
                        ]
                    },
                    "week8": {
                        "theme": "الذكاء الاصطناعي في الأعمال",
                        "topics": [
                            "تحليل البيانات التجارية بالذكاء الاصطناعي",
                            "خدمة العملاء الذكية",
                            "التسويق الذكي والإعلانات المستهدفة",
                            "إدارة سلسلة التوريد بالذكاء الاصطناعي",
                            "الذكاء الاصطناعي في المحاسبة والمالية",
                            "اتخاذ القرارات الذكية في الأعمال",
                            "ريادة الأعمال والذكاء الاصطناعي"
                        ],
                        "keywords": [
                            "business intelligence AI",
                            "AI customer service",
                            "intelligent marketing",
                            "supply chain AI",
                            "AI finance accounting",
                            "AI decision making",
                            "AI entrepreneurship"
                        ]
                    }
                }
            },
            "Month3": {
                "name": "مستقبل الذكاء الاصطناعي والابتكار",
                "weeks": {
                    "week9": {
                        "theme": "الذكاء الاصطناعي والأمن السيبراني",
                        "topics": [
                            "حماية الأنظمة بالذكاء الاصطناعي",
                            "كشف التهديدات السيبرانية",
                            "الذكاء الاصطناعي في الأمن المعلوماتي",
                            "مكافحة الاحتيال والجرائم الإلكترونية",
                            "خصوصية البيانات والذكاء الاصطناعي",
                            "الأمن السيبراني للمؤسسات",
                            "مستقبل الأمن الرقمي"
                        ],
                        "keywords": [
                            "AI cybersecurity",
                            "threat detection AI",
                            "information security AI",
                            "fraud detection AI",
                            "AI data privacy",
                            "enterprise cybersecurity",
                            "digital security future"
                        ]
                    },
                    "week10": {
                        "theme": "المدن الذكية والبيئة",
                        "topics": [
                            "تطوير المدن الذكية بالذكاء الاصطناعي",
                            "إدارة الطاقة والموارد الذكية",
                            "النقل الذكي والمرور المُحسَّن",
                            "الذكاء الاصطناعي في حماية البيئة",
                            "مراقبة التلوث والمناخ",
                            "الزراعة الذكية والأمن الغذائي",
                            "الاستدامة والتكنولوجيا الخضراء"
                        ],
                        "keywords": [
                            "smart cities AI",
                            "intelligent energy management",
                            "smart transportation",
                            "AI environmental protection",
                            "pollution monitoring AI",
                            "smart agriculture",
                            "sustainable technology"
                        ]
                    },
                    "week11": {
                        "theme": "الابتكار والبحث العلمي",
                        "topics": [
                            "الذكاء الاصطناعي في البحث العلمي",
                            "اكتشاف المواد الجديدة",
                            "الذكاء الاصطناعي في الفيزياء والكيمياء",
                            "تطوير التقنيات الناشئة",
                            "الابتكار المُسرَّع بالذكاء الاصطناعي",
                            "مختبرات الذكاء الاصطناعي",
                            "الثورة العلمية الرقمية"
                        ],
                        "keywords": [
                            "AI scientific research",
                            "materials discovery AI",
                            "AI physics chemistry",
                            "emerging technologies",
                            "AI accelerated innovation",
                            "AI laboratories",
                            "digital scientific revolution"
                        ]
                    },
                    "week12": {
                        "theme": "أخلاقيات ومستقبل الذكاء الاصطناعي",
                        "topics": [
                            "أخلاقيات الذكاء الاصطناعي والمسؤولية",
                            "التحيز في خوارزميات الذكاء الاصطناعي",
                            "الذكاء الاصطناعي العام والتفرد التقني",
                            "سياسات وقوانين الذكاء الاصطناعي",
                            "تأثير الذكاء الاصطناعي على المجتمع",
                            "التعاون الدولي في الذكاء الاصطناعي",
                            "رؤية 2030 للذكاء الاصطناعي"
                        ],
                        "keywords": [
                            "AI ethics responsibility",
                            "AI bias algorithms",
                            "artificial general intelligence",
                            "AI policies regulations",
                            "AI social impact",
                            "international AI cooperation",
                            "AI vision 2030"
                        ]
                    }
                }
            }
        }
        
        # كلمات مفتاحية إضافية للصور
        self.image_keywords = {
            "technology": ["technology", "innovation", "digital", "futuristic"],
            "ai_robots": ["robot", "artificial intelligence", "automation", "machine"],
            "data_science": ["data visualization", "analytics", "big data", "statistics"],
            "medical_ai": ["medical technology", "healthcare innovation", "digital health"],
            "smart_city": ["smart city", "urban technology", "smart infrastructure"],
            "education_tech": ["educational technology", "e-learning", "digital classroom"],
            "business_ai": ["business technology", "digital transformation", "innovation"],
            "cybersecurity": ["cybersecurity", "digital security", "data protection"],
            "environment": ["environmental technology", "green innovation", "sustainability"],
            "research": ["scientific research", "laboratory", "innovation", "discovery"]
        }

    def get_daily_content(self, date: datetime) -> Dict:
        """الحصول على محتوى لليوم المحدد"""
        # حساب الأسبوع والشهر
        start_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        days_diff = (date - start_date).days
        
        month_num = (days_diff // 30) + 1
        week_in_month = ((days_diff % 30) // 7) + 1
        day_in_week = (days_diff % 7)
        
        month_key = f"Month{min(month_num, 3)}"
        week_key = f"week{min(week_in_month + ((month_num-1)*4), 12)}"
        
        if month_key in self.content_themes and week_key in self.content_themes[month_key]["weeks"]:
            week_data = self.content_themes[month_key]["weeks"][week_key]
            topic_index = day_in_week % len(week_data["topics"])
            
            return {
                "month": self.content_themes[month_key]["name"],
                "week_theme": week_data["theme"],
                "topic": week_data["topics"][topic_index],
                "keywords": week_data["keywords"],
                "image_category": self._get_image_category(week_data["theme"])
            }
        
        return self._get_fallback_content()
    
    def _get_image_category(self, theme: str) -> str:
        """تحديد فئة الصورة بناءً على الموضوع"""
        theme_lower = theme.lower()
        
        if "روبوت" in theme or "أتمتة" in theme:
            return "ai_robots"
        elif "طب" in theme or "صحة" in theme:
            return "medical_ai"
        elif "مدن" in theme or "بيئة" in theme:
            return "smart_city"
        elif "تعليم" in theme:
            return "education_tech"
        elif "أعمال" in theme:
            return "business_ai"
        elif "أمن" in theme:
            return "cybersecurity"
        elif "بحث" in theme or "ابتكار" in theme:
            return "research"
        else:
            return "technology"
    
    def _get_fallback_content(self) -> Dict:
        """محتوى احتياطي"""
        fallback_topics = [
            "تطورات جديدة في عالم الذكاء الاصطناعي",
            "ابتكارات تقنية حديثة في الأتمتة",
            "مستقبل التكنولوجيا والذكاء الاصطناعي"
        ]
        
        return {
            "month": "محتوى عام",
            "week_theme": "تطورات تقنية",
            "topic": random.choice(fallback_topics),
            "keywords": ["artificial intelligence", "technology", "innovation"],
            "image_category": "technology"
        }
    
    def get_enhanced_keywords(self, content_data: Dict) -> List[str]:
        """الحصول على كلمات مفتاحية محسّنة"""
        keywords = content_data["keywords"].copy()
        
        # إضافة كلمات مفتاحية للصور
        image_cat = content_data["image_category"]
        if image_cat in self.image_keywords:
            keywords.extend(self.image_keywords[image_cat])
        
        # إضافة كلمات عامة
        keywords.extend([
            "artificial intelligence news",
            "AI technology updates",
            "automation innovation",
            "tech trends 2024"
        ])
        
        return list(set(keywords))  # إزالة المكررات
    
    def get_week_summary(self, week_start_date: datetime) -> Dict:
        """الحصول على ملخص أسبوعي"""
        week_content = []
        for i in range(7):
            day_date = week_start_date + timedelta(days=i)
            daily_content = self.get_daily_content(day_date)
            week_content.append(daily_content)
        
        return {
            "week_start": week_start_date.strftime("%Y-%m-%d"),
            "theme": week_content[0]["week_theme"],
            "daily_topics": [content["topic"] for content in week_content],
            "all_keywords": list(set([kw for content in week_content for kw in content["keywords"]]))
        }

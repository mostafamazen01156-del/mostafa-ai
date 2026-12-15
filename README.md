# MOSTAFA AI Web

واجهة عربية مستقلة للدردشة، جاهزة للعمل في المتصفح وداخل Telegram Mini App.

## التشغيل
Python 3.10+

```bash
pip install -r requirements.txt
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

اضبط متغيرات الخادم `AI_API_KEY` و`AI_BASE_URL` و`AI_MODEL` لاختيار مزود الخدمة بنفسك. لم تتم إضافة أي مزود أو مفتاح API.

## الملفات
- `frontend/`: واجهة الموقع.
- `backend/`: خادم API.

المحادثات تحفظ محليًا في المتصفح. لا يوجد ربط ببوت Telegram أو تخزين مركزي.

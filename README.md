# NOVA YILBAŞI

## النشر
1. ارفع كل الملفات إلى جذر المستودع (بلا مجلدات).
2. في Render > Environment أضف: ADMIN_PASSWORD (قوية)، SECRET_KEY (نص عشوائي طويل)، DATABASE_URL (PostgreSQL)، PYTHON_VERSION=3.10.12.
3. Build: `pip install -r requirements.txt` ، Start: `gunicorn main:app`
4. UptimeRobot: المسار `/health`.

بدون DATABASE_URL يستخدم SQLite وتضيع البيانات عند إعادة النشر.

## النتائج
لا يوجد جلب تلقائي من المصدر الرسمي. ادخل `/admin` وارفع JSON بعد التحقق منه. الشكل (هذه ليست نتائج):

    {"draw_date":"2026-12-31","digits":رقم عدد خانات التذكرة,"published":false,"complete":false,
     "source_url":"رابط المصدر الرسمي",
     "prizes":[{"name":{"tr":"..","ar":"..","en":".."},"amount":مبلغ التذكرة الكاملة,"match":عدد الخانات الأخيرة,"numbers":[],"winners":null}]}

- match = digits يعني مطابقة الرقم كاملاً.
- اجعل complete=true فقط بعد إدخال كل الجوائز وأرقامها، وإلا لن يقول الموقع لأي تذكرة إنها خاسرة.
- حصص النصف والربع تُحسب 1/2 و1/4. راجع قواعد السحب الرسمية (الاقتطاعات أو عدم جمع الجوائز) قبل النشر.

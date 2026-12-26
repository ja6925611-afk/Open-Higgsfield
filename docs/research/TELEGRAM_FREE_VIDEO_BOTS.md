# تقرير بحثي: بوتات Telegram المجانية لتوليد الفيديو

> **تاريخ البحث:** 2026-12-26  
> **المستودع الحاضن:** `ja6925611-afk/Open-Higgsfield`  
> **الفرع:** `feat/arabic-free-video-workflow`  
> **النطاق:** بحث GitHub API وGitHub Code Search وفحص README وملفات الترخيص والاعتماديات ومسارات Telegram والتوليد وتسليم الفيديو.  
> **طبيعة التحقق:** مراجعة مصدرية فقط؛ لم يتم تثبيت أي مشروع أو تشغيل GPU أو تنفيذ توليد MP4 حي في هذه المرحلة.

## 1. الخلاصة التنفيذية

**أفضل مرشح مطابق حالياً: [agusrizal17/comfybot-studio](https://github.com/agusrizal17/comfybot-studio).**

هو أوضح مشروع وجدته يجمع في المستودع نفسه:
- بوت Telegram يستخدم مكتبة `python-telegram-bot` ويتلقى أمر `/video <prompt>`.
- توليد Text-to-Video محلي عبر ComfyUI باستخدام Wan 2.2 A14B GGUF، مع مسار HunyuanVideo 1.5 إضافي.
- جمع إطارات الفيديو وإنتاج MP4 بواسطة FFmpeg.
- إرسال الملف إلى محادثة Telegram باستخدام `reply_video`.
- ترخيص MIT لكود المشروع، ولا يظهر في مسار التوليد اعتماد إلزامي على API مدفوع.

**لكن المجانية مشروطة بامتلاك GPU مناسب.** يذكر README أن التشغيل المرجعي تم على Tesla V100 بذاكرة 32GB، وأن Wan 2.2 يحتاج تنزيل أوزان كبيرة (نحو 61GB ضمن حزمة إجمالية تقارب 79GB). ويذكر تكلفة CloudRift قدرها 0.28 دولار/ساعة للآلة التي استخدمها المؤلف؛ لذلك استئجار GPU ليس مجانياً. إذا شُغّل على GPU يملكه المستخدم، فلا يلزم دفع API للتوليد.

**لم أعثر على حل موثّق يقدّم GPU مستضافة مجانية دائمة وغير محدودة مع بوت Telegram جاهز.** لم أعتبر الحصص التجريبية أو رصيد التسجيل أو خدمات GPU المؤقتة دليلاً على تشغيل مجاني دائم.

## 2. منهجية البحث والتحقق

استُخدمت استعلامات GitHub Search وGitHub Repository API بعدة صيغ، منها:
- `telegram bot text to video`
- `telegram ai video generator bot`
- `telegram comfyui video generation bot`
- `telegram wan video bot`
- `telegram HunyuanVideo / LTX-Video / CogVideoX bot`
- البحث داخل المستودعات عن `getUpdates` و`sendVideo` و`sendDocument` و`/t2v` و`wan_t2v` وواجهات Replicate.

تمت مراجعة صفحات النتائج الأولى والصفحة الثانية للاستعلامات الأوسع؛ كانت الصفحة الثانية في بعض الاستعلامات مليئة بنتائج غير ذات صلة (مثل مستودعات تنزيل/تفريغ الفيديو)، لذلك لم تُعامل كثرة النتائج على أنها دليل جودة. ثم فُحصت ملفات محددة من المرشحين: README، LICENSE أو بيانات الترخيص، requirements.txt/package.json، معالجات الرسائل، دوال بناء workflow، استدعاء محرك الفيديو، ودوال إرسال MP4.

### معنى التصنيفات

- **A — بوت متكامل:** استقبال نص Telegram، توليد فيديو فعلي، وإرجاع الملف.
- **B — قابل للتحويل بتعديلات/إعدادات:** توجد أجزاء Telegram ومحرك فيديو، لكن يلزم توصيلهما أو إكمال مسار النص/النتيجة.
- **C — محرك فيديو أو مكوّن ربط:** لا يوفّر بوتاً متكاملاً، لكنه يصلح كجزء من الحل.
- **D — مستبعد:** لا يحقق شرطاً أساسياً، أو الترخيص/الكود غير مثبت، أو يعتمد إلزامياً على API مدفوع.

## 3. أفضل خمسة مستودعات — مرتبة حسب فرصة التشغيل دون API مدفوع

### 1) ComfyBot Studio — التصنيف A

- **GitHub:** https://github.com/agusrizal17/comfybot-studio
- **آخر تحديث للكود:** 2026-11-08 (آخر commit ظاهر في سجل GitHub).
- **الترخيص:** MIT؛ ملف [LICENSE](https://github.com/agusrizal17/comfybot-studio/blob/main/LICENSE) موجود. أوزان النماذج ومكوناتها تحت تراخيصها الخاصة، ولا يغطيها ترخيص كود البوت تلقائياً.
- **محرك الفيديو:** Wan 2.2 A14B بنسخة GGUF Q6_K (خبراء high/low noise) مع LoRA Lightning، إضافة إلى HunyuanVideo 1.5 480p. إعداد Wan في الكود يحدد T2V بدقة 832×480 ومدة تقارب 5 ثوانٍ.
- **Telegram:** مكتبة `python-telegram-bot`؛ الأمر `/video <prompt>` يصل إلى `cmd_video` ثم `submit_t2v`. التوليد متاح حالياً للمشرف فقط في وضع النشر العام، وليس لكل المستخدمين.
- **دليل مسار T2V:** [bot/bot.py — wan_t2v_graph وsubmit_t2v وcmd_video](https://github.com/agusrizal17/comfybot-studio/blob/main/bot/bot.py). دالة `wan_t2v_graph` تبني graph يحتوي نموذج Wan 2.2 ونص prompt، و`submit_t2v` تضعه في طابور الفيديو.
- **دليل MP4:** في [bot/bot.py](https://github.com/agusrizal17/comfybot-studio/blob/main/bot/bot.py)، الدالة `comfy_run` ترسل workflow إلى ComfyUI عبر `/prompt` وتتابع WebSocket؛ ثم `_fetch_frames` تجلب الإطارات من history، و`_stitch_mp4` تجمعها إلى MP4 H.264 باستخدام FFmpeg، وبعدها يرسل العامل النتيجة عبر `msg.reply_video`. هذا يثبت مساراً برمجياً للفيديو، لكنه لا يعني أنني شغّلت توليداً حياً في بيئة GPU.
- **هل يحتاج API مدفوعاً؟** لا يظهر مفتاح نموذج سحابي إلزامي. المطلوب Telegram Bot Token، وتشغيل ComfyUI والأوزان محلياً. استئجار GPU اختياري لكنه مدفوع.
- **متطلبات التشغيل المعلنة:** Ubuntu 24.04 موصى به، Python، ComfyUI، FFmpeg، PyTorch 2.8 مع CUDA 12.8، GPU مرجعي Tesla V100 32GB. README يذكر نحو 61GB لأوزان Wan 2.2 ونحو 79GB إجمالاً لحزمة النماذج.
- **الحدود والتكلفة:** يذكر المؤلف أن مقطع 5 ثوانٍ بدقة 480p يستغرق تقريباً 10–20 دقيقة على V100، وأن تشغيله المرجعي استخدم CloudRift بسعر 0.28 دولار/ساعة. لذلك: **مجاني من ناحية API عند امتلاك GPU؛ غير مجاني إذا استأجرت GPU**. طابور التنفيذ يعالج مهمة واحدة في كل مرة، وميزة الفيديو مقيدة بالمشرف في إعداد النشر العام.
- **العربية:** لم أجد تعريباً عربياً أصلياً؛ واجهة البوت إندونيسية. يمكن تعريب النصوص والأزرار، وقبول Unicode لا يثبت وحده جودة فهم Wan للـprompt العربي. الأفضل اختبار العربية أو إضافة ترجمة محلية اختيارية.
- **صعوبة الدمج:** منخفضة إلى متوسطة؛ هو أقرب مشروع جاهز إلى المتطلبات. يلزم أولاً التحقق من ملاءمة GPU، ثم تعريب الرسائل، ومراجعة صلاحية الفيديو للمستخدمين غير المشرفين إذا كان البوت عاماً.
- **الحكم:** **أفضل مرشح عملي لبناء بوت Telegram محلي مجاني من دون API فيديو مدفوع**، بشرط توفر GPU مناسب.

### 2) NodeTool + Wan2GP — التصنيف B

- **GitHub:** https://github.com/nodetool-ai/nodetool
- **آخر تحديث:** دفع إلى الفرع الافتراضي بتاريخ 2026-12-26.
- **الترخيص:** AGPL-3.0 للمستودع الأساسي؛ بعض الحزم الداخلية قد تعلن تراخيص مختلفة، لكن لا ينبغي افتراض أن التطبيق كله MIT. راجع [LICENSE.txt](https://github.com/nodetool-ai/nodetool/blob/main/LICENSE.txt).
- **محرك الفيديو:** تكامل Wan2GP محلي. توجد عقدة فعلية باسم `lib.wan2gp.TextToVideo` تستقبل prompt وتعيد مخرجاً من نوع video.
- **Telegram:** جسر Bot API مستقل داخل `packages/telegram`. [telegram-adapter.ts](https://github.com/nodetool-ai/nodetool/blob/main/packages/telegram/src/telegram-adapter.ts) يستخدم `getUpdates` ويحوّل الملفات المخرجة إلى `sendDocument` أو `sendPhoto`. تصميم البوت يدعم الرسائل الخاصة وربط حساب Telegram بحساب NodeTool.
- **دليل توليد الفيديو:** [عقدة Wan2GP TextToVideo](https://github.com/nodetool-ai/nodetool/blob/main/packages/integration-nodes/src/nodes/wan2gp.ts) تعلن صراحة أنها تولد فيديو من prompt على خادم Wan2GP الخاص بالمستخدم، وتعيد مرجع فيديو. [وثائق Wan2GP](https://github.com/nodetool-ai/nodetool/blob/main/docs/wan2gp.md) تؤكد أن العقدة تعمل محلياً فقط ولا تحتاج مفتاح API للنموذج.
- **طريقة ربط Telegram:** يرسل المستخدم رسالة أو يستدعي `/workflow <id> [params]` لتشغيل workflow محفوظ يمرر النص إلى عقدة Wan2GP؛ ثم يرسل NodeTool ملف الإخراج إلى Telegram كـDocument. هذه ليست تجربة جاهزة باسم `/video` بمجرد التثبيت؛ يجب إنشاء workflow وربط مدخل prompt بالعقدة وضبط مخرجات الملف.
- **هل يحتاج API مدفوعاً؟** مسار Wan2GP المحلي لا يحتاج مفتاح نموذج. يلزم Telegram Bot Token، وإعداد ربط/مصادقة NodeTool وتكامل Telegram. تشغيل workflow محفوظاً يمكن أن يتجنب استدعاء نموذج محادثة سحابي.
- **الحدود:** ملفات المخرجات حتى 50MB تُرسل كملفات؛ ما يتجاوز ذلك قد يُعاد كرابط خادم بدلاً من رفع MP4 مباشرة. يجب إعداد خادم NodeTool ومكوّن Wan2GP محليين، والتأكد من أن workflow يحفظ الفيديو كـasset.
- **متطلبات التشغيل:** NodeTool server + Telegram bridge + Wan2GP runtime + GPU مدعوم ومساحة للنماذج. وثائق NodeTool تذكر نحو 12GB مساحة قبل تنزيل النموذج؛ حجم الأوزان الفعلي يختلف حسب النموذج.
- **الترخيص الإضافي:** Wan2GP يستخدم [WanGP Community License 2.0](https://github.com/deepbeepmeep/WanGP/blob/main/LICENSE.txt)، وليس ترخيص MIT/Apache تقليدياً. الاستخدام المحلي الخاص مجاني، لكن إعادة بيع WanGP أو توفيره كخدمة استضافة/ API مدفوعة أو white-label يحتاج ترخيصاً منفصلاً. كما أن لكل نموذج وأوزان ترخيصاً خاصاً.
- **العربية:** يمكن تمرير النص العربي إلى prompt، لكن لم أجد توثيقاً لاختبار جودة T2V بالعربية أو واجهة Telegram عربية. يمكن تعريب رسائل الجسر والـworkflow.
- **صعوبة الدمج:** متوسطة إلى عالية؛ تحتاج إعداد workflow، ربط الهوية، إعداد الخادم، وضبط تسليم asset.
- **الحكم:** أفضل بديل مرن إذا أردنا فصل بوت Telegram عن محرك Wan2GP، مع الانتباه إلى AGPL وترخيص Wan2GP.

### 3) WanGP / Wan2GP — التصنيف C (محرك فقط)

- **GitHub:** https://github.com/deepbeepmeep/WanGP
- **آخر تحديث:** 2026-12-26 (آخر دفع ظاهر في بيانات GitHub).
- **الترخيص:** WanGP Community License 2.0؛ راجع [LICENSE.txt](https://github.com/deepbeepmeep/WanGP/blob/main/LICENSE.txt). هو مجاني للاستخدام المحلي الخاص وفق شروطه، لكنه ليس ترخيصاً مفتوحاً permissive مثل MIT، ويقيّد تقديم خدمة استضافة/API مدفوعة أو إعادة بيع البرنامج دون إذن منفصل.
- **محركات الفيديو:** Wan 2.1 وWan 2.2 ومشتقاتهما، Hunyuan Video 1/1.5، LTX-Video وLTX-2 وغيرها وفق README الحالي.
- **Telegram:** لا يوجد بوت Telegram Bot API جاهز ضمن المحرك نفسه.
- **MP4:** يولّد الفيديو محلياً عبر واجهته/طوابيره، لكنه لا يستقبل رسائل Telegram ولا يعيد ملفاتها إلى Telegram وحده.
- **هل يحتاج API مدفوعاً؟** لا يلزم API نموذج عند التشغيل المحلي. تكلفة GPU والطاقة والتخزين تقع على المشغّل.
- **متطلبات التشغيل:** GPU مدعوم، Python والاعتماديات والأوزان. يذكر README أن بعض النماذج المحددة يمكن أن تعمل على ذاكرة VRAM منخفضة تصل إلى 6GB؛ **هذا لا يعني أن كل إصدارات Wan 2.2 A14B تعمل على 6GB**. يجب اختيار model preset مطابق لذاكرة البطاقة.
- **العربية:** واجهة المحرك يمكن تعريبها، لكن جودة prompt العربي تختلف حسب النموذج والـtext encoder.
- **صعوبة الدمج:** عالية إذا بدأنا من الصفر؛ يحتاج بوت Bot API يستقبل النص، يضع المهمة في queue، يستدعي واجهة WanGP/MCP، ينتظر الناتج، ثم يرسله.
- **الحكم:** أفضل محرك مستقل لربطه ببوت موجود، وليس بوتاً مكتملاً.

### 4) ComfyUI — التصنيف C (محرك وworkflow)

- **GitHub:** https://github.com/Comfy-Org/ComfyUI
- **آخر تحديث:** 2026-12-25 (آخر دفع ظاهر في بيانات GitHub).
- **الترخيص:** GPL-3.0.
- **محرك الفيديو:** ComfyUI يوفر واجهة workflow محلية يمكن إعدادها لتوليد الفيديو باستخدام عقد Wan 2.1/2.2 أو HunyuanVideo أو LTX أو غيرها بحسب العقد والنماذج المثبتة.
- **Telegram:** لا يتضمن بوت Telegram نصياً جاهزاً في المستودع الأساسي.
- **MP4:** يمكن أن ينتج workflow ملف MP4 عبر عقد الفيديو/الدمج المناسبة، لكن إرسال الملف إلى Telegram يتطلب جسر إضافياً.
- **هل يحتاج API مدفوعاً؟** لا، عند استخدام نماذج وأوزان محلية؛ يلزم GPU ومساحة تخزين.
- **متطلبات التشغيل:** Python وPyTorch/CUDA أو backend متوافق، ComfyUI custom nodes المناسبة، أوزان النموذج، وFFmpeg لبعض مسارات تجميع الفيديو. الذاكرة والتخزين يعتمدان على النموذج المختار.
- **العربية:** يمكن تمرير prompt عربي إلى العقد، لكن جودة النموذج تحتاج اختباراً. تعريب البوت سيكون في طبقة منفصلة.
- **صعوبة الدمج:** متوسطة إلى عالية؛ نحتاج listener Telegram، queue، استدعاء ComfyUI `/prompt`، polling للـhistory، استخراج الفيديو، ثم `sendVideo`.
- **الحكم:** محرك قوي ومفتوح المصدر، لكنه يحتاج بناء طبقة Telegram كاملة أو استخدام مشروع Bot قائم.

### 5) ClipForge — التصنيف A وظيفياً، لكنه غير مجاني

- **GitHub:** https://github.com/progresak/clipforge
- **آخر تحديث للكود:** 2026-03-04 (آخر commit ظاهر؛ تحديثات metadata اللاحقة لا تعني بالضرورة وجود commit كود أحدث).
- **الترخيص:** MIT؛ موضح في [package.json](https://github.com/progresak/clipforge/blob/main/package.json).
- **محرك الفيديو:** Kling AI API فقط في مسار التوليد الموثق؛ لا يوجد محرك Wan/Hunyuan محلي في هذا المستودع.
- **Telegram:** يستقبل الرسائل النصية مباشرة، يستدعي `createTextToVideo`، ينتظر النتيجة، ينزّل MP4 ثم يرسله عبر `bot.sendVideo`. الأدلة: [src/index.ts](https://github.com/progresak/clipforge/blob/main/src/index.ts) و[src/kling-api.ts](https://github.com/progresak/clipforge/blob/main/src/kling-api.ts).
- **هل يحتاج API مدفوعاً؟** نعم؛ `KLING_ACCESS_KEY` و`KLING_SECRET_KEY` إلزاميان في الإعداد. README يذكر سعراً قدره 0.33 دولار لمقطع 5 ثوانٍ Pro و0.66 دولار لـ10 ثوانٍ Pro. تحسين prompt عبر Claude اختياري ومدفوع، لكن Kling إلزامي.
- **متطلبات التشغيل:** Node.js 18+ وFFmpeg وTelegram Bot Token ومفاتيح Kling. لا يحتاج GPU محلياً.
- **العربية:** يمكن للبوت استقبال Unicode، لكن الواجهة/التعليمات إنجليزية ولا يوجد دعم عربي موثق. يمكن تعريب الرسائل بسهولة نسبياً.
- **صعوبة الدمج:** منخفضة من الناحية البرمجية، لكنها لا تحقق شرط المجانية بسبب تكلفة Kling.
- **الحكم:** مثال جيد لتصميم تدفق Telegram وتسليم MP4، لكنه مستبعد من الحل المجاني.

## 4. نتائج أخرى مهمة وتصنيف الاستبعاد

### B — مرشح محلي لكنه غير مطابق بالكامل

**KLIPI — https://github.com/xondell/klipi-ai-video-bot**
- آخر commit: 2026-12-05. لا يوجد ملف LICENSE أو ترخيص محدد في بيانات المستودع التي فُحصت؛ لذلك لا أستطيع تأكيد أنه مفتوح المصدر قانونياً لمجرد أن الكود ظاهر.
- يستخدم aiogram وWan 2.1 T2V 1.3B عبر WanGP، ويعلن MP4 نهائياً داخل Telegram، ويذكر profile مستهدفاً يقارب 6GB VRAM.
- لكنه مصمم أساساً لتحويل ملف صوت/أغنية إلى فيديو؛ لم أجد مساراً مكتملاً يتيح إرسال prompt نصي عادي بوصفه طلب T2V مستقلاً.
- `app/main.py` يرفض التشغيل إذا غاب `GEMINI_API_KEY`، ويهيئ GoogleClient وGeminiAudioAnalyzer؛ لذلك المسار الكامل لا يعمل دون مفتاح Gemini حتى لو كان مولد الفيديو المحلي نفسه لا يفرض رسوم API. ملف [requirements.txt](https://github.com/xondell/klipi-ai-video-bot/blob/main/requirements.txt) يتضمن `google-genai`.
- تقرير [VERIFICATION.md](https://github.com/xondell/klipi-ai-video-bot/blob/main/VERIFICATION.md) يوضح أن اختبارات الوحدات نجحت، لكن المؤلف لم يدّعِ تشغيل WanGP CUDA فعلياً في بيئة الاختبار؛ لا يوجد إثبات مستقل على MP4 حي.
- **القرار:** لا يُعتمد كبوت نص إلى فيديو مجاني قبل إضافة text-only route، وإزالة إلزام Gemini أو استبداله بخيار محلي، وحسم الترخيص.

### C — مكوّن إرسال فقط

**ComfyUI Telegram Bridge — https://github.com/blkot/ComfyUI-tgBridge**
- آخر دفع: 2026-07-01. يضيف عقد ComfyUI ترسل الملفات الناتجة إلى Telegram Bot API، بما فيها ملفات الفيديو الخارجة من VideoHelperSuite Video Combine.
- لا يستقبل أوامر نصية من المستخدم ولا يشغّل T2V من Telegram؛ هو مكوّن إرسال نتيجة فقط.
- لم يظهر ملف LICENSE أو ترخيص في بيانات GitHub التي فُحصت؛ لا أعتبره معتمداً لإعادة الاستخدام قبل حسم ذلك.
- مناسب كفكرة تقنية لإرسال ملف workflow، وليس بوتاً متكاملاً.

### D — مشاريع مستبعدة

| المستودع | ما ثبت | سبب الاستبعاد |
|---|---|---|
| [alivsch-ai-code/flux-bot-azamat](https://github.com/alivsch-ai-code/flux-bot-azamat) | بوت Telegram فعلي، يدعم نماذج فيديو منها Wan وHunyuanVideo، وملف التسليم يستعمل `send_video`؛ الترخيص MIT، آخر تحديث 2026-06-10. | مسار النماذج عبر Replicate؛ يتطلب API token ورصيد/دفع لكل عملية، وليس توليداً محلياً مجانياً. |
| [progresak/clipforge](https://github.com/progresak/clipforge) | بوت T2V حقيقي ويرسل MP4، MIT. | Kling API ومفاتيح مدفوعة إلزامية؛ التفاصيل في المركز رقم 5. |
| [caoyek/comfyui-telegram-bot](https://github.com/caoyek/comfyui-telegram-bot) | الكود يحتوي `/t2v` وworkflow Wan 2.2 AIO T2V و`send_video`. | لا يوجد LICENSE أو ترخيص GitHub مؤكد، وREADME يطلب clone من `Kpowered/comfyui-telegram-bot` وهو مسار غير متاح، بينما المستودع الموجود تحت caoyek. لا أستطيع اعتماد إعادة استخدامه قانونياً قبل توضيح المصدر والترخيص. |
| [djkzn/comfyui-telegram-bot](https://github.com/djkzn/comfyui-telegram-bot) | Bot API + ComfyUI محلي + إرسال فيديو في مسار Image-to-Video عبر Wan 2.2 VACE. | لا يوجد T2V نصي؛ المسار هو صورة/فيديو مرجعي إلى فيديو. لا يوجد ملف LICENSE مؤكد رغم وجود شارة MIT في README. |
| [Koongrizzly/MiniMax_H3_Standalone_app](https://github.com/Koongrizzly/MiniMax_H3_Standalone_app) | كود `helpers/minimax_telegram_remote.py` يطبق Bot API و`/t2v` و`sendVideo`؛ ومحرك MiniMax H3 محلي. | لا يوجد ملف ترخيص للمستودع؛ Windows فقط ويتطلب NVIDIA RTX، وREADME يوصي بـ32GB RAM ويدعم GPU من 6GB مع تنازلات. لا يمكن وصفه بمشروع مفتوح المصدر مرخص قبل حسم الترخيص. |
| [MDR-AI-su/mdr-ai](https://github.com/MDR-AI-su/mdr-ai) | README يصف خدمة Telegram-first مع رصيد مجاني أولي ثم top-up. | المستودع الذي تمت مراجعته لا يقدم كوداً قابلاً للفحص لمسار Bot API أو توليد الفيديو، ولا LICENSE؛ الوصف وحده لا يثبت التنفيذ أو المجانية. |
| [DefinitelyN0tMe/neuralforge](https://github.com/DefinitelyN0tMe/neuralforge) | منصة محلية فيها Wan2GP/Wan 2.2 وLTX وTelegram integration، وترخيص MIT معلن. | تكامل Telegram المعلن يستخدم Telethon/Telegram User API وليس Telegram Bot API في مسار البوت؛ كما لم أجد ربطاً مثبتاً من نص Telegram إلى T2V ثم إرسال MP4 عبر Bot API. |
| [russhurduk-bit/motiongen](https://github.com/russhurduk-bit/motiongen) | بوت aiogram يرسل ملف فيديو، ويستعمل Wan 2.2 Animate عبر Vast.ai. | المهمة هي نقل الحركة من صورة + فيديو مرجعي (I2V/motion transfer)، وليست Text-to-Video؛ كما أن Vast.ai GPU مستأجرة ومدفوعة. |
| [patrickopodev/telegram-ai-video-bot](https://github.com/patrickopodev/telegram-ai-video-bot) | ظهرت صفحة/مذكرة تخطيطية تشرح Telegram → Agent → ComfyUI. | لم أتمكن من التحقق من مستودع تنفيذي مكتمل وملفات كود فعلية؛ لا يُعتمد على مخطط أو فيديو تعليمي كدليل تشغيل. |

## 5. القرار والتوصية

1. **الاختيار الأول:** ابدأ من ComfyBot Studio إذا توفر جهاز Linux/GPU مناسب. فهو أقل مسافة بين الحالة الحالية والهدف: `/video <prompt>` → Wan 2.2 محلي → MP4 → Telegram.
2. **الاختيار الثاني عند الحاجة إلى فصل الخدمات:** NodeTool + Wan2GP. هذا يعطي Telegram bridge قابلاً للاستخدام مع workflows، لكنه يحتاج إعداد workflow وربط الحسابات ومراجعة AGPL وWanGP Community License.
3. **إذا كان المطلوب محركاً فقط:** WanGP هو الخيار الأقوى لتعدد نماذج الفيديو؛ أما ComfyUI فهو خيار workflow عام ومرن.
4. **لا أنصح باعتماد AZAMAT أو ClipForge كحل مجاني**؛ كلاهما بوت كامل لكن API الفيديو مدفوع.
5. **لا يوجد في النتائج حل يثبت توليد WAN مجانياً من هاتف Android وحده أو من GPU مستضافة مجانية بلا حدود.** الهاتف يستطيع إرسال الطلب واستلام الملف فقط؛ يجب أن تعمل عملية inference على GPU منفصلة. إن لم تتوفر GPU مملوكة أو خدمة مجانية متاحة فعلياً، فلا يوجد مسار تشغيل مجاني مستمر مثبت في هذا البحث.

### خطة اختبار قبول قبل اعتماد أي مشروع

- تشغيل bot مع قائمة سماح Telegram user IDs، وحفظ الأسرار خارج Git.
- إرسال prompt إنجليزي ثم عربي من Telegram.
- إثبات أن handler يمرر النص إلى T2V model وليس إلى image generator.
- حفظ الناتج كملف MP4 حقيقي.
- فحصه بـ`ffprobe`، ثم فك كل الإطارات بـFFmpeg للتأكد من عدم تلف الملف.
- التحقق من وصول MP4 إلى المحادثة عبر Bot API، لا مجرد إرسال رابط أو رسالة نجاح.
- تسجيل VRAM/RAM والتخزين ووقت التوليد، والتأكد من عدم وجود مفتاح API أو رصيد مدفوع مطلوب في المسار المحلي.
- تكرار الاختبار بعد إعادة تشغيل العامل للتحقق من استعادة المهام وعدم تكرار التوليد.

**حالة البحث:** تم تحديد مرشح A واحد واضح للتشغيل المحلي دون API فيديو مدفوع (ComfyBot Studio)، ومرشح B قوي قابل للتركيب (NodeTool + Wan2GP)، مع محركات C وبدائل مدفوعة أو غير مرخصة مستبعدة. لم يتم تثبيت أي مشروع أو تعديل أي ملف تطبيق أو تغيير أي محرك حالي.

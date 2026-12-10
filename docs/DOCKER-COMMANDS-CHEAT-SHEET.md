# Docker — مرجع الأوامر المفصل بالعربي

[English version](DOCKER-COMMANDS-CHEAT-SHEET.en.md) · [README](../README.md)

مرجع للمذاكرة والتطبيق مبني على مراحل مشروع TaskFlow والشات الأصلي والكود الحالي.
يشمل أوامر التهيئة وتجارب الحاويات اليدوية ثم Compose والأمان والنشر وGitHub،
مع شرح وظيفة كل أمر وخياراته ونتيجته المتوقعة. أوامر مكمّلة للفحص أو جهاز جديد
موضّحة في سياقها؛ وجود أمر هنا لا يعني أن تنفيذه مطلوب الآن أو أن كل فحص اختياري نجح.

## طريقة استخدام الدليل

- البيئة الافتراضية هي Bash داخل Ubuntu/WSL؛ أقسام PowerShell وpsql وRedis CLI موضّحة.
- **التشغيل الحالي:** صور Docker Hub بإصدار `1.0.1`، عبر ملفي Compose معًا.
- **Source:** الملف الأساسي يبني صورًا محلية تحمل `4.0`؛ هذا مسار تشغيل مختلف مقصود.
- **سجل التدريب:** أسماء مثل `nginx-background` و`taskflow-custom` وTags `1.0/2.0/3.0` توثق المراحل القديمة.
- لا تنفّذ الدليل كله بالترتيب على التطبيق العامل. تجارب الأعطال والحذف وإعادة تهيئة الملفات لها أثر فعلي.
- مسار المشروع: `/home/altarek/projects/docker-task-manager`. شغّل أوامر المشروع من جذره.

| الخدمة | المنفذ داخل Docker | الوصول من الجهاز حاليًا |
| --- | --- | --- |
| Frontend/Nginx | 8080 | http://localhost:8080 |
| Backend/Gunicorn | 5000 | عبر Nginx فقط |
| PostgreSQL | 5432 | غير منشور |
| Redis | 6379 | غير منشور |

## الوصول السريع

- [01 — تجهيز Windows وWSL وDocker](#environment)
- [02 — مكان المشروع وتجهيز الملفات](#workspace)
- [03 — التأكد من المحرك وفهم الصور والحاويات](#verify)
- [04 — إنشاء الحاويات ودورة حياتها](#lifecycle)
- [05 — Logs وInspect وExec ونسخ الملفات](#inspect)
- [06 — Nginx وBind Mounts](#binds)
- [07 — بناء الصور وDockerfile والإصدارات](#images)
- [08 — الشبكات وDNS والعزل](#networks)
- [09 — تشغيل Flask وPostgreSQL وRedis يدويًا: سجل التدريب](#manual)
- [10 — التخزين وpsql والنسخ الاحتياطي](#storage)
- [11 — فحص Redis والكاش](#redis)
- [12 — Compose: التشغيل الحالي والصيانة](#compose)
- [13 — Compose من المصدر وأوامر الانتقال التاريخية](#source)
- [14 — كل أوامر الـREST API ومعاني curl](#api)
- [15 — الأمان وRead-only وترويسات HTTP](#security)
- [16 — الموارد وأحجام الصور وفحص الثغرات](#resources)
- [17 — اختبارات الأعطال والاختبارات الآلية](#failures)
- [18 — Docker Hub: Login وTag وPush والتحقق](#registry)
- [19 — نشر 1.0.1 من Registry وترقية آمنة](#deploy)
- [20 — Git وGitHub وأوامر الرفع](#git)
- [21 — الحذف والتنظيف: مرجع تأثير كل أمر](#cleanup)
- [22 — قاموس الخيارات والرموز](#flags)

## أسرع مسار للتشغيل الحالي

بعد وجود .env الصحيح والـVolume الحالي، أو بعد إعدادهما لجهاز جديد حسب القسمين 02 و10:

```bash
cd ~/projects/docker-task-manager
docker compose -f compose.yaml -f compose.release.yaml config --quiet
docker compose -f compose.yaml -f compose.release.yaml pull frontend backend
docker compose -f compose.yaml -f compose.release.yaml up -d --no-build --wait --wait-timeout 240
docker compose -f compose.yaml -f compose.release.yaml ps
curl -fsS http://localhost:8080/health
```

شرح كل أمر وخياراته في القسمين 12 و19. للتحديث احتفظ ببياناتك وخذ Backup قبل إعادة الإنشاء.

<a id="environment"></a>

## 01 — تجهيز Windows وWSL وDocker

أوامر هذا القسم PowerShell على Windows، وليست أوامر داخل الحاوية. أوامر التثبيت والتحويل تُستخدم عند الحاجة فقط؛ البيئة الحالية جاهزة.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `wsl --status` | يعرض إعداد WSL الافتراضي والنواة والتوزيعة الافتراضية؛ يساعد في تشخيص إعداد Windows. |
| `wsl --version` | يعرض إصدارات مكونات WSL؛ يختلف عن إصدار التوزيعة أو Docker. |
| `wsl -l -v` | يعرض التوزيعات وحالتها وعمود VERSION؛ المطلوب أن تكون Ubuntu على WSL 2. |
| `wsl --install -d Ubuntu` | يثبت WSL وتوزيعة Ubuntu عند عدم وجودهما؛ يُنفذ من PowerShell بصلاحية Administrator وقد يتطلب إعادة تشغيل. |
| `wsl --update` | يحدّث مكونات WSL؛ استخدمه لمعالجة إصدار قديم حسب إرشادات Microsoft. |
| `wsl --set-default-version 2` | يضبط WSL 2 للتوزيعات الجديدة؛ لا يحوّل توزيعة موجودة تلقائيًا. |
| `wsl --set-version Ubuntu 2` | يحوّل Ubuntu الموجودة إلى WSL 2 عند الحاجة؛ انتظر انتهاء التحويل. |
| `wsl -d Ubuntu` | يفتح جلسة Ubuntu. الأوامر اللاحقة في الدليل تُنفذ هناك إلا إذا ذُكر غير ذلك. |

ثبّت Docker Desktop من موقع Docker الرسمي، وشغّله، وفعّل Use WSL 2 based engine إن كان الخيار ظاهرًا، ثم Settings → Resources → WSL Integration → Ubuntu.

على نفس بيئة Docker Desktop لا تثبّت Docker Engine آخر داخل Ubuntu؛ هذا مسار مختلف وقد يسبب تعارضًا. استخدم VS Code مع إضافة WSL ثم افتح المشروع من Ubuntu.

مرجع التجهيز: [Microsoft WSL](https://learn.microsoft.com/en-us/windows/wsl/install) و[Docker Desktop WSL](https://docs.docker.com/desktop/features/wsl/).

<a id="workspace"></a>

## 02 — مكان المشروع وتجهيز الملفات

داخل Ubuntu. الأوامر التي تنشئ الهيكل كانت لأول المشروع؛ لا تعيد إنشاء المشروع أو استبدال ملفاتك الحالية.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `pwd` | يعرض المسار الحالي. مسار المشروع الأصلي هو /home/altarek/projects/docker-task-manager. |
| `mkdir -p ~/projects` | ينشئ مجلد projects؛ الخيار -p ينشئ الآباء ويقبل وجود المجلد مسبقًا. |
| `cd ~/projects` | ينتقل إلى مجلد المشروعات داخل Home الخاص بمستخدم Ubuntu. |
| `mkdir docker-task-manager` | ينشئ مجلد المشروع لأول مرة؛ سيبلغك إن كان موجودًا. |
| `cd ~/projects/docker-task-manager` | يدخل جذر المشروع؛ منه تُحل مسارات Compose وDockerfile وأوامر Git. |
| `code .` | يفتح المجلد الحالي في VS Code، مع جلسة WSL عند إعداد الإضافة. |
| `explorer.exe .` | يفتح المجلد الحالي في Windows File Explorer من داخل Ubuntu. |
| `ls` | يعرض أسماء الملفات العادية في المسار الحالي. |
| `ls -la` | يعرض الملفات المخفية مثل .env مع الصلاحيات والمالك؛ لا يطبع محتواها. |
| `ls -l` | يعرض قائمة مفصلة بالملفات غير المخفية والصلاحيات والأحجام. |
| `mkdir -p frontend backend nginx docs screenshots` | هيكل التدريب الأصلي. إعداد Nginx النهائي موجود الآن في frontend/default.conf، وليس nginx/default.conf. |
| `touch frontend/index.html frontend/style.css frontend/app.js` | ينشئ ملفات الواجهة الفارغة إن غابت؛ touch لا يكتب كود الواجهة. |
| `touch README.md .gitignore .env.example` | ينشئ ملفات تعريف المشروع واستبعاد Git ومثال الإعداد لأول مرة. |
| `touch backend/app.py backend/requirements.txt backend/Dockerfile backend/.dockerignore` | ينشئ ملفات الخلفية أثناء مرحلة كتابتها. لا يعيد بناء الصور أو تشغيلها. |
| `touch frontend/Dockerfile frontend/.dockerignore` | ينشئ تعريف صورة الواجهة وملف استبعاد Build Context أثناء مرحلة البناء الأولى. |
| `touch backend/database.py backend/init.sql backend/cache.py compose.yaml compose.release.yaml` | يسجل ملفات التخزين والكاش وCompose التي أُضيفت تدريجيًا؛ الملفات الحالية تحتوي محتوى فعليًا. |
| `mv nginx/default.conf frontend/default.conf` | أمر النقل التاريخي عند نقل إعداد Nginx إلى Build Context الخاص بالواجهة؛ لا تكرره إذا غاب المصدر. |
| `cp .env.example .env` | لأول تشغيل فقط: ينسخ مثال الإعداد إلى ملف الجهاز. لا تنفذه فوق .env قائم؛ سيفقدك إعداداته. |
| `chmod 600 .env` | يجعل قراءة وكتابة .env للمالك فقط على Linux؛ لا يغير كلمة مرور قاعدة موجودة. |
| `git check-ignore .env backups/` | يتحقق أن الأسرار والنسخ الاحتياطية مستبعدة من Git. ظهور المسارات يعني أنها متجاهلة. |
| `touch compose.release.yaml` | أمر إنشاء ملف Release في البداية؛ الملف الحالي يحتوي Overlay جاهزًا، فلا تستبدل محتواه. |
| `touch compose.yaml` | أمر إنشاء ملف Compose الأساسي؛ touch لا يكتب تعريف الخدمات. |
| `touch nginx/default.conf` | مسار التدريب قبل نقل الملف إلى frontend/default.conf؛ لا تعِد إنشاء نسخة إعداد قديمة الآن. |
| `touch backend/init.sql` | إنشاء ملف تهيئة الجداول أثناء مرحلة PostgreSQL؛ لا ينفّذ SQL داخل القاعدة. |
| `touch backend/cache.py` | إنشاء وحدة الكاش أثناء مرحلة Redis؛ لا يشغّل Redis. |
| `touch backend/requirements.txt` | إنشاء قائمة المكتبات أثناء التجهيز؛ pip يثبت محتواها عند البناء. |
| `touch backend/Dockerfile` | إنشاء وصف صورة الخلفية؛ docker build هو من يقرأه لاحقًا. |
| `touch backend/.dockerignore` | إنشاء قواعد استبعاد Build Context للخلفية. |
| `touch frontend/.dockerignore` | إنشاء قواعد استبعاد Build Context للواجهة. |

أمر إنشاء ملفات الشرح الأصلي. Bash brace expansion يولد الأسماء الثمانية عشر؛ touch ينشئ الملف الغائب أو يحدّث توقيته، ولا يملأ المحتوى. الملفات الحالية مكتوبة بالفعل، فلا تحتاج تكراره.

```bash
mkdir -p docs screenshots
touch docs/{00-environment-setup,01-docker-fundamentals,02-nginx-bind-mounts,03-dockerfile-images,04-docker-networking,05-backend-containerization,06-docker-storage-postgresql,07-redis-caching,08-docker-compose,09-nginx-reverse-proxy,10-docker-registry,11-docker-optimization,12-security,13-troubleshooting,14-interview-questions,15-api-documentation,16-deployment-guide,DOCKER-COMMANDS-CHEAT-SHEET}.md
```

للفتح من Windows: `\\wsl.localhost\Ubuntu\home\altarek\projects\docker-task-manager`.

أنشأنا ملفات docs ثم كتبنا محتواها؛ أسماء الأدلة وفهرسها موجودة في [README](../README.md). لا تستخدم touch كبديل لكتابة المحتوى.

<a id="verify"></a>

## 03 — التأكد من المحرك وفهم الصور والحاويات

الصورة Image قالب، والحاوية Container عملية تعمل منه. تنزيل الصورة لا يعني تشغيل حاوية.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `docker --version` | يتحقق من وجود Docker CLI ويعرض نسخته فقط؛ لا يثبت أن المحرك يعمل. |
| `docker version` | يعرض Client وServer. غياب Server مع خطأ اتصال يعني مراجعة Docker Desktop وWSL Integration. |
| `docker compose version` | يتحقق من Compose plugin. نستخدم docker compose وليس docker-compose القديم. |
| `git --version` | يتحقق من Git المطلوب لاستنساخ المشروع ورفع التعديلات. |
| `python3 --version` | يتحقق من Python 3 على الجهاز لتشغيل scripts/smoke-test.py؛ تشغيل التطبيق نفسه داخل صورة Python. |
| `docker run hello-world` | ينزّل الصورة إن غابت، وينشئ حاوية تطبع رسالة ثم تنتهي؛ بقاء الحاوية المتوقفة طبيعي. |
| `docker run --rm hello-world` | نفس الاختبار، مع حذف الحاوية تلقائيًا بعد خروجها؛ الصورة تبقى. |
| `docker pull nginx:alpine` | ينزّل صورة Nginx ذات Tag alpine أو يحدّث النسخة المحلية المشار إليها بذلك Tag. |
| `docker pull alpine:latest` | ينزّل Alpine للتجارب؛ latest اسم Tag وليس ضمانًا بإصدار ثابت. |
| `docker images` | يعرض الصور المحلية وأسماءها وTags وأحجامها؛ استخدمناه لمقارنة إصدارات التدريب. |
| `docker image ls` | صيغة مكافئة لعرض الصور، ضمن مجموعة أوامر image. |
| `docker ps` | يعرض الحاويات العاملة فقط، وليس الصور. |
| `docker ps -a` | يضيف الحاويات المتوقفة والمنتهية؛ مهم لفهم hello-world أو فشل تشغيل حاوية. |

<a id="lifecycle"></a>

## 04 — إنشاء الحاويات ودورة حياتها

هذه أسماء تجارب قديمة قبل Compose. task-manager-web يستخدم 8080 الذي يشغله التطبيق الحالي؛ لا تشغّل التجربة بجانبه على نفس المنفذ.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `docker create --name task-manager-web -p 127.0.0.1:8080:80 nginx:alpine` | ينشئ حاوية متوقفة؛ --name يسميها، و-p يربط منفذ الجهاز 8080 بمنفذ Nginx الداخلي 80 على loopback. |
| `docker start task-manager-web` | يشغّل الحاوية الموجودة دون إنشاء واحدة جديدة أو تغيير صورتها. |
| `docker run --name nginx-foreground -p 127.0.0.1:8081:80 nginx:alpine` | ينشئ ويشغّل تجربة في الواجهة الأمامية؛ الـTerminal مرتبط بالعملية وCtrl+C قد يوقفها. |
| `docker run -d --name nginx-background -p 127.0.0.1:8082:80 nginx:alpine` | ينشئ ويشغّل Nginx بالخلفية على 8082؛ -d يفصل الجلسة عن عملية الحاوية. |
| `docker run -d --name nginx-conflict -p 127.0.0.1:8082:80 nginx:alpine` | تجربة تعارض منفذ: تفشل إذا nginx-background يحتجز 8082، وقد تترك حاوية Created للتنظيف. |
| `docker stop nginx-background` | يطلب إيقافًا منظمًا للعملية؛ يبقي الحاوية وإعداداتها. |
| `docker start nginx-background` | يعيد تشغيل نفس الحاوية المتوقفة. |
| `docker restart nginx-background` | يوقف ويعيد تشغيل الحاوية؛ لا يحمّل تغييرات Dockerfile أو صورة جديدة. |
| `docker pause nginx-background` | يجمّد عمليات الحاوية مؤقتًا؛ لا تستخدمه لإدارة التطبيق الحالي دون قصد. |
| `docker unpause nginx-background` | يفك التجميد بعد pause. |
| `docker run -it --name ubuntu-lab ubuntu bash` | ينشئ جلسة Bash تفاعلية داخل Ubuntu؛ -i يحافظ على stdin و-t يخصص TTY. |
| `docker attach ubuntu-lab` | يرتبط بالعملية الأساسية لجلسة Ubuntu الموجودة؛ لا ينشئ Shell جديدة مثل exec. |
| `exit` | داخل Shell الحاوية يخرج منها؛ إذا كانت Bash العملية الأساسية تنتهي الحاوية، أما exec فيغلق جلسة exec فقط. |

صيغة run العامة: `docker run [OPTIONS] IMAGE [COMMAND] [ARG...]`؛ الجزء بعد اسم الصورة يغيّر الأمر الافتراضي.

Ctrl+P ثم Ctrl+Q يفصل جلسة تفاعلية دون إيقافها عندما تكون الجلسة مناسبة للفصل. Ctrl+C مع logs -f يوقف متابعة السجلات فقط.

<a id="inspect"></a>

## 05 — Logs وInspect وExec ونسخ الملفات

أوامر الحاويات اليدوية تستخدم أسماء مثل nginx-background؛ في النسخة الحالية استخدم أسماء خدمات Compose: frontend وbackend وpostgres وredis.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `docker logs nginx-background` | يعرض stdout/stderr للحاوية؛ لا يعرض كل ملفات Log الموجودة داخلها. |
| `docker logs -f nginx-background` | يتابع السجلات الجديدة؛ -f يعني follow. |
| `docker logs --tail 10 --timestamps -f nginx-background` | يبدأ بآخر 10 أسطر ويضيف التوقيت ثم يتابع، بدل طباعة كل التاريخ. |
| `docker logs --tail 5 taskflow-frontend` | أمر التدريب لآخر خمسة أسطر من حاوية الواجهة اليدوية؛ ليس اسم خدمة Compose الحالية. |
| `docker inspect nginx-background` | يعرض Metadata كاملة: الشبكات والـMounts والإعدادات والحالة؛ قد يكشف متغيرات سرية في حاويات أخرى. |
| `docker inspect --format '{{.State.Status}}' nginx-background` | يستخدم Go template لطباعة الحالة فقط بدل Metadata كاملة. |
| `docker inspect --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' nginx-background` | يعرض عناوين الحاوية داخل شبكات Docker؛ لا تستخدم IP ثابتًا بدل DNS الخدمات. |
| `docker port nginx-background` | يعرض ربط المنافذ المنشورة بين الجهاز والحاوية. |
| `docker exec -it nginx-background sh` | يفتح Shell جديدة داخل حاوية عاملة؛ لا يشغّل حاوية متوقفة. |
| `whoami` | داخل Shell يطبع اسم المستخدم الحالي؛ يختلف مستخدم المضيف عن مستخدم الحاوية. |
| `cat /etc/os-release` | يعرض توزيع Linux داخل البيئة التي نُفذ فيها، وليس بالضرورة Ubuntu المضيف. |
| `cd /usr/share/nginx/html` | داخل حاوية Nginx: ينتقل إلى مجلد الملفات الثابتة. |
| `cat index.html` | يعرض محتوى ملف الصفحة في مجلد العمل الحالي. |
| `echo '<h1>Hello Tarek! My First Docker Website</h1>' > index.html` | تعديل التدريب داخل حاوية Nginx القديمة؛ > يستبدل الملف. التغيير داخل طبقة الحاوية ولا يصبح جزءًا من الصورة. |
| `docker exec nginx-background cat /usr/share/nginx/html/index.html` | يقرأ ملفًا داخل الحاوية دون جلسة Shell تفاعلية. |
| `docker cp nginx-background:/usr/share/nginx/html/index.html ./nginx-backup.html` | ينسخ ملفًا من الحاوية إلى الجهاز؛ المسار ذو container: هو المصدر هنا. |
| `docker cp practice.html nginx-background:/usr/share/nginx/html/index.html` | ينسخ ملف التدريب من الجهاز إلى الحاوية ويستبدل الصفحة؛ غير مناسب لحاوية الواجهة الحالية Read-only. |
| `docker diff nginx-background` | يعرض تغييرات طبقة الحاوية: A إضافة وC تعديل وD حذف؛ ليس git diff. |
| `docker top nginx-background` | يعرض عمليات الحاوية من منظور Docker؛ يختلف عن إحصائيات الموارد. |
| `docker stats` | يتابع CPU والذاكرة والشبكات وBlock I/O للحاويات العاملة. |
| `docker stats --no-stream nginx-background` | لقطة واحدة لموارد حاوية محددة؛ --no-stream يمنع المتابعة المستمرة. |

<a id="binds"></a>

## 06 — Nginx وBind Mounts

مثال التدريب كان nginx:alpine على المنفذ الداخلي 80. الصورة النهائية nginx-unprivileged تستخدم 8080؛ لا تخلط المنافذ.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `curl -I http://localhost:3000` | يفحص ترويسات صفحة التدريب؛ -I يرسل HEAD دون جسم الصفحة. |
| `docker exec taskflow-custom wget -qO- http://taskflow-backend:5000/health` | اختبار تاريخي من واجهة التدريب للخلفية على نفس الشبكة؛ -q يخفي التقدم و-O- يطبع المحتوى إلى stdout. |
| `curl -I http://localhost:3001` | فحص HTTP لصورة التدريب المخصصة على 3001؛ التطبيق النهائي على 8080. |

أمر الـBind Mount الذي بدأنا به: $(pwd)/frontend مصدر على الجهاز، والمسار الآخر داخل الحاوية؛ :ro يمنع الكتابة عبر الربط. تغييرات ملفات الجهاز تظهر فورًا دون Build. هذا يعرض ملفات ثابتة ولا يركّب إعداد Reverse Proxy الحالي.

```bash
docker run -d \
  --name taskflow-frontend \
  -p 127.0.0.1:3000:80 \
  -v "$(pwd)/frontend:/usr/share/nginx/html:ro" \
  nginx:alpine
```

Bind Mount يربط مسار جهاز محدد؛ COPY يضع نسخة داخل الصورة؛ Named Volume تخزين مستقل تديره Docker.

التعديل داخل حاوية تدريب قابلة للكتابة يضيع عند حذفها. الملف المركب من الجهاز يبقى على الجهاز. مجلد أو ملف COPY يتطلب إعادة بناء الصورة لتوزيع تعديله.

<a id="images"></a>

## 07 — بناء الصور وDockerfile والإصدارات

أرقام 1.0 و2.0 و3.0 و4.0 كانت Tags تدريب محلية. الإصدار المنشور الحالي 1.0.1 مختلف عنها؛ أوامر البناء القديمة توثق الرحلة ولا تستعيد كودًا قديمًا تلقائيًا.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `docker build -t taskflow-frontend:1.0 ./frontend` | يبني الصورة من frontend؛ -t يحدد الاسم والـTag، وآخر وسيط هو Build Context الذي تقرأ منه COPY. |
| `docker build -t taskflow-frontend:2.0 ./frontend` | نفس البناء بعد تعديل الصفحة في مرحلة التدريب؛ يعيد استخدام الطبقات التي لم تتغير عند توفر الكاش. |
| `docker build -t taskflow-backend:1.0 ./backend` | أول بناء للخلفية وقت كانت أبسط؛ تشغيل ذلك اليوم يستخدم الكود الحالي وليس النسخة القديمة. |
| `docker build -t taskflow-backend:2.0 ./backend` | Tag مرحلة إضافة PostgreSQL؛ تعريف الصورة يأتي من backend/Dockerfile. |
| `docker build -t taskflow-backend:3.0 ./backend` | Tag مرحلة إضافة Redis؛ تحديث الصورة لا يحدّث حاوية عاملة تلقائيًا. |
| `docker history taskflow-frontend:1.0` | يعرض طبقات صورة التدريب وأوامرها وأحجامها. |
| `docker history taskflow-backend:3.0` | يفحص طبقات الخلفية قبل تحسينات المرحلة الأخيرة. |
| `docker history taskflow-backend:4.0` | يفحص صورة البناء المحلي الحالية؛ Multi-stage لا يضمن وحده حجمًا أصغر. |
| `docker image inspect altarek0attallah/taskflow-backend:1.0.1 --format '{{.Id}}'` | يعرض معرّف الصورة محليًا. قد تتضمن صورة OCI Index ملفات attestations، فلا تخلط index digest مع config digest. |
| `docker image inspect altarek0attallah/taskflow-backend:1.0.1 --format '{{json .RepoDigests}}'` | يعرض مراجع المستودع المثبتة ببصمة sha256 بعد Pull/Push؛ نستخدمها للتحقق من الإصدار. |
| `docker image inspect taskflow-frontend:4.0 --format '{{.Config.User}}'` | يفحص مستخدم التشغيل المعرّف في الصورة؛ لا يثبت وحده كل إعدادات الأمان للحاوية. |

تشغيل صورة الواجهة التاريخية بدون Bind Mount. الملفات كانت داخل الصورة؛ تعديل ملفات الجهاز لا يغير هذه الحاوية. صورة المشروع النهائية تستخدم 8080 داخليًا، لذلك هذا الربط خاص بصورة التدريب القديمة.

```bash
docker run -d \
  --name taskflow-custom \
  -p 127.0.0.1:3001:80 \
  taskflow-frontend:1.0
```

تسلسل التدريب: stop يوقف الحاوية القديمة، rm يحذفها، وrun ينشئ واحدة تستخدم Tag الجديد. حذف هذه الحاوية قد يفقد تعديلات طبقتها؛ لا تطبقه على حاوية بيانات.

```bash
docker stop taskflow-custom
docker rm taskflow-custom
docker run -d --name taskflow-custom -p 127.0.0.1:3001:80 taskflow-frontend:2.0
```

FROM يختار الأساس، WORKDIR يحدد مسار العمل، COPY ينسخ من السياق، RUN يعمل وقت البناء، ENV يضع إعدادًا افتراضيًا، USER يحدد المستخدم، EXPOSE يوثق منفذًا، وCMD يحدد أمر التشغيل.

ملفات .dockerignore تستبعد الأسرار والملفات غير المطلوبة من سياق البناء. EXPOSE لا ينشر المنفذ؛ -p أو ports هي التي تفعل.

ظهور CACHED يعني إعادة استخدام خطوة بناء. تغيير requirements.txt يعيد تثبيت المكتبات؛ تغيير app.py وحده يمكن أن يحافظ على كاش المكتبات.

<a id="networks"></a>

## 08 — الشبكات وDNS والعزل

taskflow-network كانت شبكة التدريب اليدوي. التشغيل الحالي يستخدم taskflow_frontend-network وtaskflow_data-network، والأخيرة internal.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `docker network ls` | يعرض الشبكات المتاحة وأنواعها مثل bridge وhost وnone والشبكات المخصصة. |
| `docker network create taskflow-network` | ينشئ شبكة Bridge مخصصة لتجارب الحاويات اليدوية مع DNS بالأسماء. |
| `docker network inspect taskflow-network` | يعرض تفاصيل شبكة التدريب والحاويات المتصلة بها. |
| `docker network connect taskflow-network taskflow-custom` | يضيف حاوية التدريب الموجودة إلى الشبكة؛ لا ينشئ حاوية جديدة. |
| `docker network disconnect bridge taskflow-custom` | يفصل الحاوية عن default bridge بعد ربطها بالشبكة المخصصة. |
| `docker run --rm -it --network taskflow-network alpine sh` | يفتح Shell في Alpine مؤقتة داخل شبكة التدريب؛ تحذف بعد exit بسبب --rm. |
| `ping -c 4 taskflow-custom` | داخل Alpine على نفس الشبكة: يختبر DNS وICMP أربع مرات؛ ليس فحص HTTP. |
| `wget -qO- http://taskflow-custom:80` | داخل شبكة التدريب: يقرأ HTML من منفذ الحاوية 80، وليس منفذ المضيف 3001. |
| `docker run --rm alpine ping -c 2 taskflow-custom` | تجربة متوقع فشل حل الاسم فيها لغياب شبكة التدريب عن الحاوية المؤقتة. |
| `docker run --rm --network taskflow-network alpine ping -c 2 taskflow-custom` | نفس التجربة على الشبكة الصحيحة؛ متوقع نجاحها إن كانت حاوية التدريب موجودة وتعمل. |
| `docker run --rm --network none alpine ip addr` | يعرض واجهات حاوية بلا شبكة خارجية؛ تتوقع loopback فقط عادةً. |
| `docker network inspect taskflow_frontend-network` | يفحص شبكة Nginx وFlask الحالية. |
| `docker network inspect taskflow_data-network` | يفحص شبكة البيانات الحالية؛ internal:true يعزلها عن الشبكات الخارجية الافتراضية. |
| `docker compose exec backend python -c "import socket; print(socket.gethostbyname('postgres'))"` | اختبار DNS الحالي: الخلفية تحل اسم خدمة postgres إلى IP داخل Docker. |
| `docker compose exec frontend wget -qO- http://backend:5000/health` | اختبار HTTP داخلي من Nginx للخلفية باستخدام اسم الخدمة. |
| `docker compose exec frontend nc -z -w 3 postgres 5432` | اختبار عزل تاريخي متوقع فشله لأن الواجهة ليست على شبكة البيانات؛ يحتاج وجود nc داخل الصورة. |
| `docker network rm taskflow-network` | يحذف شبكة التدريب اليدوية إذا لم تعد مستخدمة؛ لا يشمل شبكات Compose الحالية. |

داخل الحاوية localhost يشير لنفس الحاوية. استخدم backend:5000 وpostgres:5432 وredis:6379 داخليًا، وlocalhost:8080 من المتصفح.

الـBackend عضو في الشبكتين، والـFrontend لا يصل مباشرةً إلى PostgreSQL/Redis. أسماء الشبكات تتغير إذا غيرت اسم مشروع Compose.

شبكة host ليست جزءًا من تشغيل المشروع. لا تستخدم IP حاوية محفوظًا لأنه قد يتغير عند إعادة الإنشاء.

<a id="manual"></a>

## 09 — تشغيل Flask وPostgreSQL وRedis يدويًا: سجل التدريب

هذه الأوامر توثق ما سبق Compose. ليست بديلًا لتشغيل النسخة الحالية. لا تشغّل قاعدة أخرى على نفس Volume المستخدم حاليًا؛ قاعدة واحدة فقط يجوز أن تكتب إليه في نفس الوقت.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `docker logs taskflow-backend` | كان يفحص بدء Flask/Gunicorn للحاوية اليدوية؛ الآن استخدم compose logs backend. |
| `docker exec taskflow-postgres pg_isready -U taskflow_user -d taskflow` | يفحص استعداد PostgreSQL في حاوية التدريب؛ -U يحدد المستخدم و-d القاعدة. |
| `docker exec -it taskflow-postgres psql -U taskflow_user -d taskflow` | يفتح عميل SQL التفاعلي في حاوية التدريب. |
| `docker exec -i taskflow-postgres psql -U taskflow_user -d taskflow -v ON_ERROR_STOP=1 < backend/init.sql` | أدخلنا ملف التهيئة يدويًا في مرحلة التدريب؛ -i يمرر stdin و< يقرأ الملف وON_ERROR_STOP يوقف التنفيذ عند خطأ SQL. |
| `docker exec taskflow-postgres psql -U taskflow_user -d taskflow -c "SELECT * FROM tasks;"` | يعرض سجلات التدريب مباشرةً؛ قد يحتوي عناوين شخصية فلا تشارك المخرجات بلا مراجعة. |
| `docker exec -it taskflow-redis redis-cli` | يدخل CLI الخاص بكاش التدريب؛ لا تستخدم FLUSHALL على بيانات غير مستهدفة. |
| `docker exec taskflow-redis redis-cli GET taskflow:tasks` | يقرأ قيمة قائمة المهام المخزنة في كاش التدريب. |
| `docker exec taskflow-redis redis-cli TTL taskflow:tasks` | يعرض ثواني العمر المتبقية؛ -2 يعني المفتاح غير موجود و-1 يعني بلا انتهاء صلاحية. |
| `docker stop taskflow-backend` | إيقاف حاوية التدريب اليدوية قبل استبدال Tag؛ ليس docker compose stop backend. |
| `docker restart taskflow-backend` | اختبار التدريب الذي أوضح أن ذاكرة أول Backend لا تستمر بعد Restart؛ النسخة الحالية تستخدم PostgreSQL. |
| `docker stop taskflow-postgres` | إيقاف قاعدة التدريب اليدوية قبل تجربة إعادة الإنشاء؛ لا ينفذ على قاعدة العمل الحالية تلقائيًا. |
| `docker logs taskflow-postgres` | أمر فحص Logs PostgreSQL اليدوي قبل Compose، بما فيها تهيئة القاعدة الأولى. |

تشغيل أول خلفية وقت كانت تعتمد على ذاكرة العملية. -e يمرر متغيرًا واحدًا، و5000 كان منشورًا محليًا للتجربة. تلك النسخة لا تمثل متطلبات PostgreSQL الحالية.

```bash
docker run -d \
  --name taskflow-backend \
  --network taskflow-network \
  -p 127.0.0.1:5000:5000 \
  -e APP_ENV=development \
  taskflow-backend:1.0
```

أمر قاعدة البيانات اليدوية القديم: env-file يمرر المتغيرات و-v يربط Named Volume ببيانات PostgreSQL 16. لا تعِد تشغيله على الـVolume الحالي بجانب قاعدة Compose؛ نسخة Compose تتولى init.sql تلقائيًا عند تهيئة قاعدة فارغة.

```bash
docker run -d \
  --name taskflow-postgres \
  --network taskflow-network \
  --env-file .env \
  -v taskflow-postgres-data:/var/lib/postgresql/data \
  postgres:16-alpine
```

أمر مرحلة PostgreSQL، ثم استُبدل Tag بـ3.0 عند إضافة Redis. كانت .env آنذاك تحتوي DB_HOST=taskflow-postgres وREDIS_HOST=taskflow-redis. المثال الحالي لـ.env لا يوفر كل إعدادات هذا التشغيل اليدوي؛ Compose يضبطها الآن على أسماء الخدمات.

```bash
docker run -d \
  --name taskflow-backend \
  --network taskflow-network \
  --env-file .env \
  -p 127.0.0.1:5000:5000 \
  taskflow-backend:2.0
```

تشغيل كاش التدريب: ذاكرة الحاوية 128MiB وحد بيانات Redis 64MB، وallkeys-lru يسمح بإخلاء المفاتيح. --save "" و--appendonly no يعطلان Snapshot وAOF؛ PostgreSQL هو مصدر البيانات الدائم.

```bash
docker run -d \
  --name taskflow-redis \
  --network taskflow-network \
  --memory=128m \
  redis:7-alpine \
  redis-server --maxmemory 64mb \
  --maxmemory-policy allkeys-lru \
  --save "" --appendonly no
```

النسخة الحرفية لأمر تشغيل مرحلة Redis؛ نفس إعداد 2.0 مع Tag جديد وكود cache.py وقتها. يتطلب إعدادات .env التاريخية ولا يستبدل أمر Compose الحالي.

```bash
docker run -d \
  --name taskflow-backend \
  --network taskflow-network \
  --env-file .env \
  -p 127.0.0.1:5000:5000 \
  taskflow-backend:3.0
```

للاختبارات القديمة استخدمنا http://localhost:5000/health وhttp://localhost:5000/api/tasks. الآن استخدم 8080 لأن Backend لا ينشر 5000 على الجهاز.

عند اختبار استمرار البيانات أوقفنا وحذفنا حاوية PostgreSQL اليدوية ثم أعدنا إنشاءها على نفس Named Volume. هذا تسلسل يوقف الخدمة؛ استعمله في المختبر فقط، ولا تحذف الـVolume.

<a id="storage"></a>

## 10 — التخزين وpsql والنسخ الاحتياطي

الـVolume الحالي خارجي: taskflow-postgres-data. لا يُحذف مع compose down، ولا تغيّر اسمه عند ترقية صور التطبيق.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `docker volume create taskflow-postgres-data` | ينشئ Named Volume إذا غاب؛ لا يفرغ بيانات Volume موجود ولا ينشئ جداول SQL. |
| `docker volume ls` | يعرض وحدات التخزين المحلية على Docker daemon الحالي. |
| `docker volume inspect taskflow-postgres-data` | يعرض Metadata ومسار Volume من منظور Docker؛ على Docker Desktop ليس بالضرورة مسارًا مباشرًا على Windows. |
| `docker compose exec postgres sh -c 'pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB" -h 127.0.0.1'` | يفحص جاهزية PostgreSQL الحالية عبر TCP باستخدام متغيرات داخل الحاوية، دون كتابة كلمة المرور في الأمر. |
| `docker compose exec postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'` | يدخل psql التفاعلي باستخدام إعداد الحاوية الحالي؛ أنهيه بـ\q. |
| `\dt` | داخل psql فقط: يعرض الجداول؛ ليس أمر Bash. |
| `SELECT COUNT(*) FROM tasks;` | داخل psql: يعدّ المهام دون عرض عناوينها. |
| `SELECT id, title, completed FROM tasks ORDER BY id;` | داخل psql: يفحص البيانات؛ احمِ المخرجات إذا كانت المهام شخصية. |
| `\q` | داخل psql: يخرج من العميل دون إيقاف PostgreSQL. |
| `mkdir -p backups` | ينشئ مجلد النسخ الاحتياطية المحلي المستبعد من Git. |
| `umask 077` | يقيّد صلاحيات الملفات الجديدة في جلسة Shell الحالية؛ يُستخدم قبل كتابة Backup خاص. |

نسخة منطقية بصيغة SQL: -T يلغي TTY ليناسب التصدير، و> يكتب على المضيف. أنشئ backups ونفّذ umask 077 أولًا، واستخدم اسمًا جديدًا حتى لا تستبدل Backup قديمًا. افحص نجاح الأمر وحجم الملف؛ النسخة قد تحتوي بيانات حساسة.

```bash
docker compose -f compose.yaml -f compose.release.yaml exec -T postgres \
  sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB"' \
  > backups/taskflow-before-upgrade.sql
```

مرجع استعادة فقط: يمرر SQL من المضيف عبر stdin. نفّذه على قاعدة جديدة/بيئة استعادة مقصودة، لا فوق قاعدة العمل؛ الملف قد ينشئ جداول ويكتب بيانات أو يتعارض مع الموجود.

```bash
docker compose exec -T postgres \
  sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' \
  < backups/taskflow-before-upgrade.sql
```

backend/init.sql يعمل تلقائيًا عند تهيئة مجلد بيانات فارغ فقط. تغيير POSTGRES_PASSWORD في .env لا يغير كلمة مرور مستخدم قاعدة قائمة.

External تعني أن Compose لا يدير دورة حياة الـVolume؛ لا تعني أنها محمية من docker volume rm أو volume prune -a عند عدم وجود حاوية تشير إليها.

في فحص الترقية حسبنا بصمة SHA-256 لسجلات المهام قبل الاختبار وبعده وتأكدنا من تطابقها، بدل طباعة بيانات المستخدم.

<a id="redis"></a>

## 11 — فحص Redis والكاش

الكاش لقائمة المهام فقط، وليس مصدر البيانات. CACHE_TTL الافتراضي 60 ثانية. GET لمهمة واحدة لا يستخدم الكاش.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `docker compose exec redis redis-cli PING` | يختبر اتصال Redis؛ الرد المتوقع PONG. |
| `docker compose exec redis redis-cli GET taskflow:tasks` | يعرض JSON قائمة المهام المخزنة مؤقتًا؛ قد يتضمن بيانات شخصية. |
| `docker compose exec redis redis-cli TTL taskflow:tasks` | الثواني المتبقية للمفتاح؛ -2 غائب و-1 بلا TTL. |
| `docker compose exec redis redis-cli INFO memory` | يفحص ذاكرة Redis؛ ليس قياس ذاكرة Docker Desktop بالكامل. |
| `docker compose exec redis redis-cli` | يفتح Redis CLI تفاعليًا؛ يمكنك تنفيذ PING وGET taskflow:tasks وTTL taskflow:tasks ثم exit. |
| `curl -i http://localhost:8080/api/tasks` | يعرض الجسم والترويسات؛ X-Cache يوضح HIT أو MISS. |
| `curl -sD - http://localhost:8080/api/tasks -o /dev/null` | يطبع الترويسات فقط عمليًا: -s يخفي التقدم و-D - يكتب Headers إلى stdout و-o /dev/null يتجاهل الجسم. |

كرر طلب القائمة: الأول قد يكون HIT لو المفتاح موجود بالفعل. بعد تعديل مهمة ناجح يبطل الكاش، فالطلب التالي عادةً MISS ثم HIT.

Redis Maxmemory=64mb يختلف عن mem_limit=128m للحاوية. fallback الحالي يبقي CRUD شغالًا أثناء عطل Redis، مع احتمال بيانات قديمة حتى TTL في بعض حالات التزامن أو الاستعادة.

<a id="compose"></a>

## 12 — Compose: التشغيل الحالي والصيانة

لتجنب التحويل بالخطأ إلى الصور المحلية 4.0، استخدم ملفي Compose معًا للتشغيل الحالي. يمكن تعريف الاختصار التالي في جلسة Bash الحالية؛ dc ليس برنامجًا مستقلًا.

تعريف دالة Bash. "$@" يمرر كل الوسائط كما هي؛ ترتيب -f يجعل ملف Release يطبّق فوق الأساسي. أعد تعريفها في كل Terminal جديد قبل استخدام dc.

```bash
dc() { docker compose -f compose.yaml -f compose.release.yaml "$@"; }
```

| الأمر | الشرح والنتيجة |
| --- | --- |
| `dc config --quiet` | يفحص صحة إعداد Release دون طباعة الإعداد الكامل الذي قد يحتوي كلمة مرور. |
| `dc config --images` | يعرض الصور المختارة؛ يجب أن ترى Frontend وBackend بإصدار 1.0.1، مع الصور الرسمية للبيانات. |
| `dc pull frontend backend` | ينزّل صور التطبيق من Registry؛ لا يبني Source ولا يحدّث الحاويات العاملة وحده. |
| `dc up -d --no-build --wait --wait-timeout 240` | ينشئ/يحدّث الخدمات بالخلفية من الصور الجاهزة وينتظر Running/Healthy حتى 240 ثانية؛ لا يحتاج down مسبقًا. |
| `dc ps` | يعرض حالة خدمات المشروع الحالية والصور والمنافذ والـHealth. |
| `dc images` | يعرض الصور المستخدمة بواسطة حاويات المشروع. |
| `dc logs --tail 20` | آخر عشرين سطرًا من Logs كل الخدمات، بدل كل السجل. |
| `dc logs --no-color --tail 80 backend` | فحص خلفية مناسب للحفظ أو القراءة دون ألوان؛ راجع المحتوى قبل مشاركته. |
| `dc logs -f backend` | يتابع Backend فقط؛ Ctrl+C يغلق المتابعة دون إيقاف الخدمة. |
| `dc exec backend sh` | جلسة Shell داخل الخلفية العاملة؛ exit يغلق الجلسة. |
| `dc exec -T backend id` | ينفذ أمرًا دون TTY، مناسبًا للسكريبتات أو إعادة توجيه المخرجات. |
| `dc restart backend` | يعيد تشغيل الحاوية الموجودة؛ لا يطبّق تعديل Image أو Environment من ملف Compose. |
| `dc stop` | يوقف الخدمات مع الاحتفاظ بالحاويات والشبكات والبيانات. |
| `dc start` | يشغّل الحاويات الموجودة المتوقفة؛ ليس بديلًا لـup عند غياب الحاويات. |
| `dc down` | يوقف ويحذف حاويات وشبكات المشروع؛ يحتفظ بالـExternal Volume والمهام. |
| `dc down --volumes` | مرجع فقط: يحذف Volumes يديرها Compose والـAnonymous Volumes المرتبطة؛ لا يحذف External Volume. ليس أمر التحديث المعتاد. |

الشكل الكامل إذا لم تستخدم dc: `docker compose -f compose.yaml -f compose.release.yaml ps`، وغيّر ps إلى الأمر المطلوب.

بالرغم من تغيّر أسماء الصور، استمرر على نفس ملف .env واسم Volume. backend/init.sql مطلوب محليًا حتى مع صور Docker Hub.

الـRelease يستخدم !reset لإزالة build؛ استخدم Compose حديثًا، ودليل المشروع يعتمد 2.24.4 أو أحدث. restart: unless-stopped لا يعيد تشغيل حاوية لمجرد أنها unhealthy.

depends_on مع service_healthy يرتب الإقلاع؛ ليس مراقبًا يعيد تشغيل كل المستهلكين عند كل عطل لاحق.

<a id="source"></a>

## 13 — Compose من المصدر وأوامر الانتقال التاريخية

أوامر up في هذا القسم خاصة بالبناء من Source؛ قد تستبدل تشغيل Docker Hub بصور محلية 4.0. هي موثقة للتعلم، وليست خطوات مطلوبة بعد تحديث 1.0.1.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `docker compose config --quiet` | يفحص الملف الأساسي ومتغيراته قبل البناء، دون طباعة الأسرار. |
| `docker compose build` | يبني Frontend وBackend من Dockerfiles؛ لا يشغّل الحاويات وحده. |
| `docker compose up -d --build` | أمرنا الأول لتشغيل الخدمات بعد بناء الصور؛ -d للخلفية و--build للبناء قبل التشغيل. |
| `docker compose up -d --build --wait` | تشغيل من المصدر مع انتظار Health Checks؛ يستخدم Tags المحلية 4.0. |
| `docker compose up -d` | ينشئ/يشغّل حسب الملف الأساسي؛ قد يبني صورة غائبة لكنه ليس طلب إعادة بناء إلزامي. |
| `docker compose up -d --wait` | يشغّل من الإعداد الأساسي وينتظر Running/Healthy؛ ليس أمر Release إذا غاب ملفه. |
| `docker compose ps` | أمر الحالة الأصلي؛ لا يعيد إنشاء الخدمات ولذلك يصلح للقراءة أيضًا في المشروع الحالي. |
| `docker compose logs --tail 20` | صيغة Logs الأصلية لجميع الخدمات في المشروع. |
| `docker compose logs -f backend` | صيغة متابعة Backend الأصلية. |
| `docker compose exec backend sh` | صيغة الدخول للخلفية الأصلية؛ تعمل على الحاوية العاملة الحالية. |
| `docker compose exec postgres psql -U taskflow_user -d taskflow` | العميل التفاعلي بأسماء التدريب الافتراضية؛ استخدم صيغة المتغيرات في قسم التخزين إن غيرتها. |
| `docker compose exec frontend nginx -t` | يفحص صياغة إعداد Nginx؛ لا يحمّل تلقائيًا ملفات جديدة من الجهاز لأنها منسوخة في الصورة. |
| `docker compose stats --no-stream` | لقطة واحدة لموارد خدمات المشروع. |
| `docker compose restart backend` | إعادة تشغيل Backend دون إعادة بناء أو إعادة إنشاء. |
| `docker compose stop` | إيقاف الخدمات الموجودة؛ يبقي الحاويات. |
| `docker compose start` | استئناف الحاويات المتوقفة الموجودة. |
| `docker compose down` | حذف الحاويات والشبكات مع الحفاظ على الـExternal Volume الحالي. |
| `docker stop taskflow-frontend taskflow-custom taskflow-backend taskflow-postgres taskflow-redis` | تسلسل الانتقال من الحاويات اليدوية إلى Compose؛ الأسماء القديمة قد لا توجد الآن، ولا تمس حاويات Compose الحالية بهذه الأسماء. |
| `docker stop task-manager-web` | أوقفنا تجربة Nginx القديمة لتحرير منفذ 8080 قبل تشغيل التطبيق. |

<a id="api"></a>

## 14 — كل أوامر الـREST API ومعاني curl

المنفذ الحالي 8080. أمثلة 5000 كانت مرحلة التدريب السابقة. الأوامر التالية تنشئ وتعدّل بيانات؛ استخدم مهمة اختبار تخصك فقط، ولا تنفذ Delete على ID تخميني.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `curl http://localhost:8080/health` | يعرض حالة القاعدة وRedis والبيئة؛ يطبع الجسم ولا يعتبر HTTP 503 فشل Shell تلقائيًا. |
| `curl -fsS http://localhost:8080/health` | -f يجعل HTTP >=400 فشلًا، و-s يخفي التقدم، و-S يبقي رسائل الخطأ؛ مناسب للفحوص الآلية. |
| `curl -i http://localhost:8080/health` | يعرض Status Line والترويسات والجسم لتشخيص 200 أو 503. |
| `curl -I http://localhost:8080` | HEAD لترويسات الواجهة؛ تحقق من Content-Type وترويسات الأمان. |
| `curl http://localhost:8080/api/tasks` | يعيد قائمة المهام مرتبة بالـid؛ الفلترة والإحصائيات تُحسب في المتصفح. |
| `curl http://localhost:8080/api/tasks/ID` | استبدل ID بمعرّف المهمة من الرد؛ ليس النص ID مسارًا صالحًا للتجربة. |
| `curl http://localhost:5000/health` | فحص Health في مرحلة نشر Backend مباشرة على 5000؛ لا تتوقعه في تشغيل Compose الحالي. |
| `curl http://localhost:5000/api/tasks` | قراءة القائمة من الخلفية اليدوية القديمة، قبل Nginx Reverse Proxy. |
| `curl -i http://localhost:5000/api/tasks` | فحص X-Cache في مرحلة Redis اليدوية مع Status والترويسات والجسم. |
| `curl -X POST http://localhost:5000/api/tasks -H "Content-Type: application/json" -d '{"title":"Learn PostgreSQL with Docker"}'` | طلب الإنشاء الأصلي لمرحلة PostgreSQL؛ الشرح الحالي لـ-X/-H/-d أعلاه، والنسخة الحالية تستخدم 8080. |
| `curl -X POST http://localhost:5000/api/tasks -H "Content-Type: application/json" -d '{"title":"Learn Backend Containerization"}'` | طلب الإنشاء الأصلي لأول Backend. يفترض حاوية مرحلة التدريب التي كانت تنشر 5000. |
| `curl -X PUT http://localhost:5000/api/tasks/5 -H "Content-Type: application/json" -d '{"title":"Complete Backend Containerization"}'` | سجل تاريخي فقط: 5 كان مثالًا. لا تنفذ التعديل إلا إذا كان هذا ID لمهمة تدريب تخصك؛ البديل الحالي يستخدم TASK_ID. |
| `curl -X PATCH http://localhost:5000/api/tasks/5/toggle` | سجل تجربة Toggle القديمة؛ يفترض ID=5 للبيانات التدريبية، وليس رقمًا صالحًا للحذف أو التعديل الآن تلقائيًا. |
| `curl -i -X DELETE http://localhost:5000/api/tasks/5` | مرجع حذف التدريب فقط؛ يغيّر البيانات فعليًا إذا كان الهدف موجودًا. استخدم مهمة معروفة تخصك بدل نسخ ID=5. |
| `curl -X POST http://localhost:5000/api/tasks -H "Content-Type: application/json" -d '{"title":"Test Persistence"}'` | طلب تجربة الاستمرار قبل وبعد Restart؛ أول Backend كان يفقد ذاكرة العملية، بينما PostgreSQL يحفظ المهام. |

ينشئ مهمة. -X يحدد POST و-H يحدد نوع الجسم و-d يمرر JSON. المتوقع 201 مع id وtitle وcompleted. احفظ id المعاد؛ لا تفترض أنه 1 أو 5.

```bash
curl -i -X POST http://localhost:8080/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Learn Docker"}'
```

عيّن TASK_ID إلى معرّف مهمة الاختبار التي أنشأتها بدل 123. PUT هنا يحدّث title فقط، وليس completed؛ المتوقع 200، أو 404 إذا غابت المهمة.

```bash
TASK_ID=123
curl -i -X PUT "http://localhost:8080/api/tasks/$TASK_ID" \
  -H "Content-Type: application/json" \
  -d '{"title":"Complete Docker practice"}'
```

يفترض TASK_ID من المثال السابق؛ يعكس completed من false إلى true أو العكس، ولا يحتاج جسم JSON.

```bash
curl -i -X PATCH "http://localhost:8080/api/tasks/$TASK_ID/toggle"
```

يحذف مهمة الاختبار المعروفة فقط. المتوقع 204 وجسم فارغ؛ حذف نفس ID مرة أخرى يعيد 404.

```bash
curl -i -X DELETE "http://localhost:8080/api/tasks/$TASK_ID"
```

اختبار مدخلات: عنوان فارغ بعد Trim مرفوض ويعيد 400 دون إنشاء مهمة. النص يجب أن يكون من 1 إلى 200 حرف بعد إزالة المسافات.

```bash
curl -i -X POST http://localhost:8080/api/tasks \
  -H "Content-Type: application/json" -d '{"title":"   "}'
```

في شات التدريب استخدمنا نفس POST وPUT وPATCH وDELETE على localhost:5000، مع مثال ID=5. لا تستخدم 5 دون التأكد من أنه مهمتك.

HTTP 200 قراءة/تعديل، 201 إنشاء، 204 حذف، 400 مدخلات غير صالحة، 404 غير موجود، 413 حجم طلب أكبر من حد Nginx 1MB، و503 قاعدة غير متاحة.

Health مع Redis غير متاح يعيد 200 وstatus=degraded، بينما انقطاع PostgreSQL يعيد 503. لا توجد Authentication أو Pagination حاليًا.

<a id="security"></a>

## 15 — الأمان وRead-only وترويسات HTTP

فحوص القراءة مناسبة للنسخة الحالية. تجارب touch تغيّر ملفات مؤقتة، وهي موضحة للتعلم فقط.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `docker compose exec backend whoami` | يظهر اسم مستخدم Backend المتوقع appuser. |
| `docker compose exec backend id` | يعرض UID/GID المتوقعين 10001؛ يؤكد أن API لا يعمل كـroot. |
| `docker compose exec frontend id` | يعرض مستخدم Nginx المتوقع UID 101. |
| `docker compose exec backend touch /app/security-test.txt` | اختبار تاريخي متوقع فشله بسبب Read-only أو صلاحيات المستخدم؛ الفشل المتوقع ليس عطل التطبيق. |
| `docker compose exec backend touch /tmp/security-test.txt` | متوقع نجاحه لأن /tmp هو tmpfs قابل للكتابة؛ الملف مؤقت ويزول مع الحاوية. |
| `docker compose exec backend rm -f /tmp/security-test.txt` | ينظف ملف اختبار /tmp المحدد فقط بعد التجربة. |
| `docker inspect taskflow-backend-1 --format '{{.HostConfig.ReadonlyRootfs}}'` | يتحقق من Read-only للحاوية الحالية؛ غيّر الاسم إذا غيّرت اسم مشروع Compose. |
| `docker inspect taskflow-backend-1 --format '{{json .HostConfig.CapDrop}}'` | متوقع قائمة تحتوي ALL، أي إسقاط Linux capabilities من Backend. |
| `docker inspect taskflow-backend-1 --format '{{json .HostConfig.SecurityOpt}}'` | يتحقق من وجود no-new-privileges:true ضمن إعداد الحاوية. |
| `curl -sD - http://localhost:8080/ -o /dev/null` | يفحص ترويسات صفحة الواجهة، منها nosniff وDENY وCSP. |
| `curl -sD - http://localhost:8080/api/tasks -o /dev/null` | يفحص الأمان وCache-Control للـAPI أيضًا؛ ترويسات Nginx لا تُورث دائمًا مع add_header داخل location. |
| `docker run --rm -e APP_NAME='Task Manager' -e APP_ENV=development alpine printenv APP_NAME APP_ENV` | شرح -e ببيانات غير سرية، مع طباعة المتغيرين المقصودين فقط. |
| `docker run --rm --env-file .env alpine printenv APP_ENV` | يوضح تحميل ملف الإعداد، مع طباعة APP_ENV وحده بدل كشف كلمة مرور القاعدة. |

الصيغتان التاريخيتان `docker run --rm -e APP_NAME="Task Manager" -e APP_ENV=development alpine printenv` و`docker run --rm --env-file .env alpine printenv` تطبعان كل البيئة. الثانية قد تكشف الأسرار؛ لا تستخدم مخرجاتها في Screenshots.

الضبط الحالي يشمل read_only وtmpfs وcap_drop ALL وno-new-privileges وحدود CPU/Memory/PIDs وشبكة داخلية وربط 127.0.0.1.

هذا ليس Audit شاملًا: لا Authentication أو HTTPS أو Rate Limiting. حماية الحاويات لا تضيف تلك الوظائف للتطبيق.

<a id="resources"></a>

## 16 — الموارد وأحجام الصور وفحص الثغرات

قراءاتنا السابقة: Frontend انخفضت من 102MB إلى 91.1MB، وBackend زادت من 211MB إلى 228MB. هذه ملاحظات محلية تاريخية وليست ضمان حجم أو Load Test.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `docker system df` | ملخص قرص الصور والحاويات والـVolumes وكاش البناء؛ لا يحذف شيئًا. |
| `docker system df -v` | تفاصيل الاستهلاك؛ -v هنا verbose، ولا يعني volume أو version. |
| `docker stats --no-stream nginx-limited` | لقطة لتجربة حد الذاكرة وCPU؛ ليست كل استهلاكات Windows أو Docker Desktop. |
| `docker compose stats --no-stream` | يقيس خدمات المشروع في لحظة؛ لا يثبت أداء النظام تحت حمل. |
| `docker scout version` | يتحقق من توفر إضافة Docker Scout؛ قد لا تكون مثبتة. |
| `docker scout quickview taskflow-backend:4.0` | ملخص فحص صورة Source المحلية إن كان Scout متاحًا. |
| `docker scout cves taskflow-backend:4.0` | يفحص CVEs المعروفة في صورة الخلفية المحلية؛ قد يحتاج تسجيل دخول/وصول للشبكة. |
| `docker scout cves taskflow-frontend:4.0` | نفس الفحص لصورة الواجهة المحلية؛ لا يعني مجرد ذكر الأمر أننا نفذنا Audit ناجحًا. |
| `docker scout cves altarek0attallah/taskflow-backend:1.0.1` | صيغة محدثة لفحص Tag المنشور بدل صورة التدريب. |

تجربة قيود الموارد: --memory حد ذاكرة الحاوية و--cpus نصف CPU تقريبًا كحصة زمنية. منفذ 8083 يتجنب منفذ التطبيق 8080؛ تأكد أنه غير مشغول.

```bash
docker run -d \
  --name nginx-limited \
  --memory=128m \
  --cpus=0.5 \
  -p 127.0.0.1:8083:80 \
  nginx:alpine
```

حدود المشروع: Frontend 128m/0.5CPU، Backend 256m/1CPU، PostgreSQL 512m/1CPU، Redis 128m/0.5CPU؛ هناك pids_limit لكل خدمة.

Multi-stage يفصل بيئة تجهيز المكتبات عن Runtime، لكنه لا يضمن حجمًا أصغر. تثبيت Python dependencies لا يثبت Base Image mutable tags إلى الأبد.

<a id="failures"></a>

## 17 — اختبارات الأعطال والاختبارات الآلية

نفذ تجارب stop التالية على بيئة تدريب مستقلة فقط؛ فهي توقف خدمات فعلًا. ليست أوامر مطلوبة لإثبات نجاح كل تحديث على بيانات المستخدم.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `docker compose stop redis` | اختبار الكاش: يوقف Redis، وتتوقع استمرار CRUD من PostgreSQL وحالة degraded. |
| `curl http://localhost:8080/health` | أثناء عطل Redis تتوقع HTTP 200 مع redis=unavailable؛ لا يكفي status code وحده لفهم التدهور. |
| `curl http://localhost:8080/api/tasks` | يتحقق من الرجوع للقاعدة أثناء عطل الكاش. |
| `docker compose start redis` | يعيد تشغيل Redis الموجود؛ انتظر رجوع الصحة. |
| `docker compose stop postgres` | اختبار عطل القاعدة؛ يقطع Backend عن التخزين حتى إعادتها. |
| `curl -i http://localhost:8080/health` | أثناء عطل PostgreSQL تتوقع 503؛ فحص قائم من GET /api/tasks وحده قد يخدعك إن وُجد كاش صالح. |
| `docker compose start postgres` | يعيد PostgreSQL على نفس Volume؛ لا ينشئ قاعدة فارغة بديلة. |
| `docker compose stop backend` | اختبار Reverse Proxy: يوقف API؛ تتوقع 502 أو 504 عند /api/ بينما الملفات الثابتة قد تستمر. |
| `docker compose start backend` | يعيد API بعد تجربة العطل؛ تحقق من /health مجددًا. |
| `python3 scripts/smoke-test.py` | يختبر CRUD والمدخلات و404 والكاش والملفات الثابتة والأمان؛ ينشئ مهمة تخص الاختبار ويحذفها. أفضل نتيجة على بيئة معزولة دون تغييرات متزامنة. |
| `BASE_URL=http://127.0.0.1:18081 python3 scripts/smoke-test.py` | يوجه الاختبار لبورت بيئة أخرى عبر متغير لهذه العملية فقط. |

مثال بيئة مستقلة مضافة للتكرار: export يضبط المنفذ والـVolume في الجلسة، و-p يغير اسم مشروع Compose. غيّر الثلاثة معًا؛ -p وحده لا يعزل External Volume ثابت الاسم. لا تستخدم Volume موجودًا يخص قاعدة أخرى.

```bash
export HOST_PORT=18081
export POSTGRES_VOLUME_NAME=taskflow-lab-data
docker volume create "$POSTGRES_VOLUME_NAME"
docker compose -p taskflow-lab -f compose.yaml -f compose.release.yaml up -d --no-build --wait --wait-timeout 240
```

تنظيف المختبر المقصود فقط بعد التأكد أن بياناته مؤقتة: down يزيل موارده المدارة، ثم volume rm يحذف قاعدة المختبر صراحة، وunset يعيد الجلسة للمتغيرات من .env. لا تستبدل اسم الـVolume باسم بيانات المشروع.

```bash
docker compose -p taskflow-lab -f compose.yaml -f compose.release.yaml down --volumes
docker volume rm taskflow-lab-data
unset HOST_PORT POSTGRES_VOLUME_NAME
```

عند تجربة الأعطال على المختبر استخدم نفس -p وملفي -f في كل أمر، وBASE_URL الصحيح؛ الأوامر المختصرة أعلاه تستهدف المشروع الافتراضي.

GitHub Actions ينشئ بيانات اختبار مؤقتة، يبني الصور، ينتظر Health، يشغّل Smoke Test ثم ينظفها. لا ينشر الصور ولا يحتاج Docker Hub Token.

الاختبارات التي نفذناها شملت عطل Redis، و503 مع عطل PostgreSQL، ورجوع البيانات بعده. فحص Scout وLoad Test وMulti-architecture ليست نتائج مؤكدة من تلك الاختبارات.

<a id="registry"></a>

## 18 — Docker Hub: Login وTag وPush والتحقق

الحساب altarek0attallah. الإصدار 1.0.1 منشور بالفعل. أمثلة 1.0.2 التالية لإصدار مستقبلي تختاره بعد تعديل الكود واختباره؛ ليست ادعاء أنه منشور.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `docker login` | يسجل CLI/daemon للوصول إلى Docker Hub حسب مسار تسجيل الدخول المعروض. لا تكتب Token داخل Git أو README. |
| `docker tag taskflow-frontend:4.0 altarek0attallah/taskflow-frontend:1.0.2` | يضيف اسم Registry/Tag إلى صورة محلية مقصودة؛ لا يرفعها ولا يعيد بناءها. تأكد أن المصدر هو ما اختبرته. |
| `docker tag taskflow-backend:4.0 altarek0attallah/taskflow-backend:1.0.2` | نفس Tagging للخلفية؛ نقل الاسم ليس تحويلًا لمعمارية أخرى. |
| `docker push altarek0attallah/taskflow-frontend:1.0.2` | ينشر Tag الواجهة فعليًا بعد تجهيزها وتسجيل الدخول الصحيح؛ لا تنفذه قبل قرار إصدار جديد. |
| `docker push altarek0attallah/taskflow-backend:1.0.2` | ينشر Tag الخلفية. النشرين ليسا Transaction واحدة؛ افحص نجاح الاثنين. |
| `bash scripts/release.sh build altarek0attallah 1.0.2` | المسار المفضل للبناء: يبني الصورتين مباشرة بأسماء Registry المطلوبة دون Push؛ السكربت يتحقق من الاسم والـTag. |
| `bash scripts/release.sh push altarek0attallah 1.0.2` | ينشر الصورتين الموجودتين محليًا؛ لا يبنيهما في هذا الوضع. |
| `docker pull altarek0attallah/taskflow-frontend:1.0.1` | يسحب إصدار الواجهة المنشور إلى الجهاز؛ لا يغيّر حاوية تعمل بإصدار آخر. |
| `docker pull altarek0attallah/taskflow-backend:1.0.1` | يسحب Backend المنشور بنفس Tag المتفق عليه. |
| `docker image ls --filter reference='altarek0attallah/taskflow-*:1.0.1'` | يعرض صور الإصدار المحدد فقط؛ wildcard يرشّح الاسم ولا ينفّذ Push. |
| `docker manifest inspect altarek0attallah/taskflow-backend:1.0.1` | أمر فحص إضافي لقراءة Manifest من Registry والتحقق من المنصات؛ لا يبني صورة متعددة المعماريات. |

النشر الفعلي الذي نفذناه كان `bash scripts/release.sh push altarek0attallah 1.0.1` بعد بناء واختبار نفس الصورتين. لا تكرر Push لنفس Tag إذا كان الكود مختلفًا.

الصور الحالية linux/amd64. PostgreSQL وRedis صور رسمية ولا نعيد نشرهما. .env وبيانات الـVolume ليست جزءًا من عملية Push.

استخدام latest لم يكن خطوة نشر 1.0.1؛ سكربت الإصدار لا يحدثه تلقائيًا. اعتمد Tag صريحًا ويمكن تثبيت digest لمزيد من الدقة.

التأكد من وجود الاسمين على Docker Hub ثم مقارنة RepoDigests بالبصمات المنشورة أقوى من الاكتفاء بصورة محلية تحمل الاسم.

[Frontend tags](https://hub.docker.com/r/altarek0attallah/taskflow-frontend/tags) — [Backend tags](https://hub.docker.com/r/altarek0attallah/taskflow-backend/tags).

<a id="deploy"></a>

## 19 — نشر 1.0.1 من Registry وترقية آمنة

هذا مسار التشغيل الحالي. إن كنت على جهاز قائم، احتفظ بملف .env وكلمة المرور والـVolume. إن كان جهازًا جديدًا، انسخ .env.example مرة واحدة واضبط كلمة قوية ثم أنشئ Volume.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `docker compose -f compose.yaml -f compose.release.yaml config --quiet` | يتحقق من الإعداد بعد الدمج؛ يحافظ على ترتيب الملفات الأساسي ثم Release. |
| `docker compose -f compose.yaml -f compose.release.yaml config --images` | يفحص Tags التي ستعمل قبل التنزيل/التحديث، دون طباعة كلمات المرور. |
| `docker compose -f compose.yaml -f compose.release.yaml pull frontend backend` | يسحب Frontend وBackend فقط من Docker Hub؛ لا يحدّث صور البيانات الرسمية ضمن هذا الأمر. |
| `docker compose -f compose.yaml -f compose.release.yaml up -d --no-build --wait --wait-timeout 240` | يطبّق الإعداد ويعيد إنشاء الخدمات التي تغيرت وينتظر الصحة. الـVolume الخارجي يبقى كما هو. |
| `docker compose -f compose.yaml -f compose.release.yaml ps` | تأكد من ظهور 1.0.1 للصورتين وHealthy للخدمات الأربع. |
| `docker compose -f compose.yaml -f compose.release.yaml images` | يفحص الصور الفعلية المرتبطة بالحاويات بعد التحديث. |
| `docker compose -f compose.yaml -f compose.release.yaml up -d --no-build --pull never --wait` | صيغة اختبار صور محلية جاهزة دون اتصال Pull. استخدمناها قبل النشر؛ لا تثبت وحدها أن Tag متاح على Hub. |
| `docker inspect taskflow-backend-1 --format '{{.Config.Image}}'` | يتأكد من مرجع الصورة الذي شُغّلت به حاوية Backend، لا مجرد وجود صورة محلية. |
| `docker inspect taskflow-backend-1 --format '{{.RestartCount}}'` | يفحص هل هناك إعادة تشغيل تلقائية متكررة رغم ظهور الحاوية Running. |
| `docker compose -f compose.yaml -f compose.release.yaml pull` | صيغة التدريب التي تسحب كل الخدمات، بما فيها صور PostgreSQL وRedis ذات Tags متحركة؛ استخدم pull frontend backend إذا قصدت تحديث التطبيق فقط. |

هذان سطران داخل .env، وليس مطلوبًا استبدال باقي الملف. .env.example وfallback في compose.release.yaml يشيران الآن أيضًا إلى 1.0.1.

```dotenv
DOCKERHUB_USERNAME=altarek0attallah
IMAGE_TAG=1.0.1
```

قبل الترقية خذ Backup من قسم التخزين. بعد التشغيل تحقق من /health والواجهة والبيانات، وشغّل Smoke Test عند ملاءمة البيئة؛ السكربت يحذف فقط المهمة التي أنشأها.

لا تستخدم down -v أو volume rm في الترقية. لا حاجة إلى حذف PostgreSQL أو إعادة init.sql. لا تشغّل plain docker compose up بعدها إلا إذا أردت الرجوع لمسار Source.

الرجوع لإصدار سابق يحتاج صورة قديمة متاحة وضبط IMAGE_TAG إلى النسخة المقصودة ثم pull/up بنفس الملفين. توافق البيانات/Schema يجب مراجعته؛ لم نغيّر Schema في ترقية 1.0.1.

<a id="git"></a>

## 20 — Git وGitHub وأوامر الرفع

هذه أوامر مستودع الكود، وليست نشر صور Docker. الـRemote الحالي موجود بالفعل؛ لا تعِد remote add على نفس الاسم.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `git init` | يهيّئ مستودعًا محليًا في مجلد المشروع؛ لا ينشئ Repository على GitHub. |
| `git init -b main` | يهيّئ مستودعًا جديدًا مع فرع main مباشرة؛ هذه الصيغة استخدمت في التجهيز المحلي. |
| `git branch -M main` | يعيد تسمية الفرع الحالي إلى main؛ -M يسمح بإعادة تسمية إجبارية، فلا تستخدمه لإعادة ترتيب فروع قائمة عشوائيًا. |
| `git config user.name Tarekattallah` | يضبط اسم Author للمستودع الحالي فقط؛ ليس تسجيل دخول إلى GitHub. |
| `git config user.email 114825429+Tarekattallah@users.noreply.github.com` | يضبط عنوان noreply العام لهذا الحساب في Commits بدل نشر بريد شخصي. |
| `git status --short` | ملخص Modified وUntracked وStaged؛ راجعه قبل add/commit. |
| `git status --short --branch` | يضيف علاقة الفرع المحلي بـorigin/main: ahead/behind إن وُجدت. |
| `git diff` | يعرض تغييرات الملفات المتتبعة غير المضافة إلى Staging؛ لا يعرض محتوى Untracked تلقائيًا. |
| `git diff --check` | يفحص مشاكل Whitespace في التعديلات غير المضافة. |
| `git add README.md docs/` | يضيف تعديلات التوثيق المقصودة إلى Staging؛ لا ينفذ Commit أو Push. |
| `git add .env.example compose.release.yaml README.md docs/10-docker-registry.md docs/16-deployment-guide.md` | أمر تحديث إعدادات 1.0.1 الذي استخدمناه؛ إضافة مسارات صريحة تجعل النطاق قابلًا للمراجعة. |
| `git add frontend/ .gitignore README.md .env.example` | أمر Staging القديم للواجهة وملفات الأساس أثناء التدريب. |
| `git diff --cached` | يعرض المحتوى الذي سيدخل الـCommit فعلًا. |
| `git diff --cached --check` | يفحص Whitespace في النسخة staged، وليس تعديلات أخرى لم تضفها. |
| `git diff --cached --stat` | ملخص عدد الملفات والأسطر في الـCommit المقبل. |
| `git commit -m "docs: expand Docker command guides in Arabic and English"` | يسجل Snapshot محليًا برسالة واضحة؛ لا يرفع شيئًا إلى الإنترنت. |
| `git remote add origin https://github.com/Tarekattallah/docker-task-manager.git` | ربط المستودع المحلي مرة واحدة بعنوان GitHub؛ لا تستخدمه إذا origin موجود. |
| `git remote -v` | يعرض عناوين Fetch وPush؛ راجع أنها تشير للمستودع المقصود. |
| `git fetch origin main` | ينزّل تاريخ main ومرجع origin/main دون دمج التغييرات في ملفات عملك. |
| `git merge-base --is-ancestor origin/main HEAD` | فحص آلي: Exit 0 يعني Remote main سلف للـHEAD المحلي، فيمكن Push عادي من ناحية التاريخ. |
| `git push -u origin main` | يرفع Commits ويربط الفرع بـorigin/main ليعرف Git upstream للمرات التالية. |
| `git push origin main` | يرفع Commits إلى main دون Force؛ يُستخدم بعد الربط الأول. |
| `git log -1 --oneline` | يعرض آخر Commit باختصار للتحقق مما رفعته. |
| `git log -1 --format='%H %s'` | يعرض SHA الكامل ورسالة Commit للمقارنة مع GitHub Actions. |
| `git ls-remote origin refs/heads/main` | يقرأ SHA الخاص بـmain على GitHub دون تعديل الفرع المحلي. |
| `git clone https://github.com/Tarekattallah/docker-task-manager.git` | على جهاز/مسار جديد ينزّل المشروع وتاريخه؛ لا تنفذه داخل مجلد المشروع القائم. |
| `git pull --ff-only` | يجلب ويدمج فقط إذا أمكن Fast-forward؛ قد يرفض إذا تفرع التاريخ أو تعارضت الملفات. راجع حالة العمل أولًا. |
| `git check-ignore .env practice.html nginx-backup.html backups/taskflow.sql` | يتحقق من استبعاد الأسرار وملفات التدريب والـBackups؛ .env.example مسموح نسخه لأنه لا يحتوي أسرار الجهاز. |
| `git commit -m "feat: build frontend and deploy with nginx bind mount"` | رسالة Commit المقترحة في الشات وقت الواجهة؛ تأجل التنفيذ وقتها للنهاية، وليست ادعاء بوجود Commit بهذه الرسالة في التاريخ الحالي. |

حل الجهاز الذي استخدمناه من WSL عند وجود حساب Tarekattallah محفوظ في Git Credential Manager على Windows. -c يطبق الإعداد لهذه العملية فقط، والأول يفرغ قائمة helpers الموروثة، ثم يستدعي GCM عبر WSL. المسار خاص بتثبيت Git for Windows؛ لا تستخدمه على Linux خالص أو إذا لم يوجد الملف. لا يطبع Token.

```bash
git -c credential.helper= \
  -c 'credential.helper=!"/mnt/c/Program Files/Git/mingw64/bin/git-credential-manager.exe"' \
  -c credential.https://github.com.username=Tarekattallah \
  push origin main
```

على Windows PowerShell مع Git for Windows وGCM: يعرض أسماء حسابات GitHub المسجلة فقط. اسم Author من git config لا يمنح صلاحية Push؛ تحتاج حسابًا يملك صلاحية المستودع.

```powershell
git credential-manager github list
```

لعمل Repository فارغ من واجهة GitHub استخدم [New repository](https://github.com/new). عند رفع مشروع محلي موجود لا تضف README/.gitignore/License تلقائيًا أثناء الإنشاء.

إذا رُفض Push كـnon-fast-forward: نفّذ fetch وراجع الفرق والتاريخ؛ لا تعالج الموقف بـpush --force أو reset --hard تلقائيًا.

الأتمتة استخدمت `GIT_TERMINAL_PROMPT=0` و`GCM_INTERACTIVE=Never` كي تفشل بدل تعليق جلسة بانتظار تسجيل دخول؛ لا تضبطهما إذا احتجت تسجيل دخول تفاعليًا.

راجع Actions على GitHub وتأكد أن head SHA هو نفس Commit الذي رفعته، وأن النتيجة completed/success، لا مجرد بدء Workflow.

[Repository](https://github.com/Tarekattallah/docker-task-manager) — [Actions](https://github.com/Tarekattallah/docker-task-manager/actions) — [GitHub push reference](https://docs.github.com/en/get-started/using-git/pushing-commits-to-a-remote-repository).

<a id="cleanup"></a>

## 21 — الحذف والتنظيف: مرجع تأثير كل أمر

هذه أوامر ناقشناها في التدريب، وليست خطوات تشغيل أو ترقية. اقرأ الهدف والنطاق أولًا؛ prune يعمل على Docker daemon كله وقد يؤثر على مشروعات أخرى. لا ننفذها ضمن تحديث التوثيق.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `docker run -d --name cleanup-test nginx:alpine` | ينشئ حاوية مختبر مخصصة للحذف دون نشر منافذ. |
| `docker rm cleanup-test` | يحذف الحاوية إذا كانت متوقفة؛ عادةً يرفض حذف حاوية عاملة دون Force. |
| `docker stop cleanup-test` | يوقفها أولًا حتى يمكن حذفها بشكل منظم. |
| `docker rm -f cleanup-test` | يحذف حاوية المختبر حتى لو تعمل باستخدام إيقاف إجباري؛ يفقد طبقتها القابلة للكتابة. |
| `docker rm nginx-conflict` | ينظف حاوية تجربة تعارض المنفذ المتروكة بحالة Created/Stopped. |
| `docker rm taskflow-backend` | أمر الاستبدال التاريخي لحاوية Backend اليدوية بعد إيقافها؛ ليس اسم حاوية Compose الحالية. |
| `docker rm taskflow-postgres` | أمر تجربة استمرار البيانات لحاوية DB اليدوية بعد stop؛ يحتفظ بالـNamed Volume ما لم تحذفه مستقلًا. |
| `docker rmi IMAGE` | صيغة عامة: استبدل IMAGE بصورة مقصودة؛ rmi يحذف مرجع صورة وليس حاوية. قد يرفض إذا الصورة مستخدمة. |
| `docker image rm IMAGE` | صيغة مكافئة لـrmi ضمن مجموعة image. |
| `docker rmi alpine:latest` | مثال حذف Tag Alpine المحلي؛ لن تحتاجه إذا الحاويات تشير إليه وسيمنع Docker حالات الاستخدام المعتادة. |
| `docker images --filter dangling=true` | يعرض الصور dangling للقراءة فقط قبل التفكير في تنظيفها. |
| `docker container prune` | يحذف جميع الحاويات المتوقفة المؤهلة على المحرك، لا حاويات هذا المشروع وحده. |
| `docker image prune` | يحذف صور dangling المؤهلة؛ لا يساوي image prune -a. |
| `docker image prune -a` | يوسع الحذف إلى الصور غير المستخدمة بواسطة حاويات؛ قد يحذف صور مشروعات تحتاجها لاحقًا. |
| `docker network prune` | يحذف الشبكات غير المستخدمة المؤهلة على المحرك. |
| `docker volume prune` | في CLI الحديث يحذف Anonymous Volumes غير المشار إليها من أي حاوية؛ لا يشمل Named Volumes افتراضيًا. |
| `docker volume prune -a` | يشمل Named Volumes غير المستخدمة أيضًا؛ قد يحذف External Volume بعد down لأن External حماية Compose فقط. |
| `docker builder prune` | يحذف كاش بناء مؤهل؛ يجعل البناء اللاحق أبطأ وقد يحتاج تنزيل/تثبيت من جديد. |
| `docker system prune` | يجمع تنظيف الحاويات المتوقفة والشبكات غير المستخدمة والصور dangling وكاش البناء؛ لا يحذف Volumes افتراضيًا. |
| `docker system prune -a --volumes` | نطاق واسع: يضيف كل الصور غير المستخدمة وAnonymous Volumes المؤهلة. لا يعني تنظيفًا خاصًا بـTaskFlow ولا يشمل Named Volumes بنفس معنى volume prune -a. |
| `docker volume rm VOLUME_NAME` | حذف صريح لا رجعة تلقائية له لبيانات Volume غير مستخدم؛ استبدل الاسم فقط بمختبر مؤكد قابل للحذف، وليس taskflow-postgres-data. |

لا تضف -f لإخفاء أسئلة الحذف، ولا تستخدم prune كعلاج عام لخطأ اتصال أو كلمة مرور.

down -v لا يحذف External Volume الخاص بالمشروع، لكن هذا لا يبرر تشغيل أوامر حذف أخرى عليه.

مراجع النطاق الحالي: [system prune](https://docs.docker.com/reference/cli/docker/system/prune/) و[volume prune](https://docs.docker.com/reference/cli/docker/volume/prune/).

<a id="flags"></a>

## 22 — قاموس الخيارات والرموز

معنى الخيار يعتمد على الأمر؛ مثلًا -v قد يكون Volume في run أو verbose في system df، و-d قد يكون detach أو اسم قاعدة في psql.

| الأمر | الشرح والنتيجة |
| --- | --- |
| `--name NAME` | اسم حاوية run/create؛ يختلف عن اسم خدمة Compose. |
| `-d / --detach` | تشغيل خلفية في run/up؛ لا يعني استمرارية البيانات. |
| `-p 127.0.0.1:8080:8080` | في run: host IP ثم host port ثم container port. في compose، -p NAME يعني اسم المشروع لا ربط منفذ. |
| `-v SOURCE:TARGET:ro` | في run: ربط مسار أو Volume؛ ro للقراءة فقط. لا يعني جعل الجذر كله Read-only. |
| `-e KEY=value / --env-file FILE` | يمرر إعدادات إلى الحاوية؛ لا تطبع البيئة كاملة إذا احتوت أسرارًا. |
| `--network NAME` | يحدد شبكة حاوية run؛ انضمام الشبكة لا ينشر منفذًا على المضيف. |
| `-i / -t / -T` | i يبقي stdin، وt يخصص TTY في run/exec. Compose exec يخصص TTY افتراضيًا و-T يلغيه للسكريبتات. |
| `--rm` | في run يحذف الحاوية بعد خروجها، وليس الصورة أو Named Volume المرتبط. |
| `-t IMAGE:TAG` | في build يعني اسم الصورة والـTag، وليس TTY كما في exec. |
| `-f FILE` | في Compose يختار ملف إعداد ويمكن تكراره؛ في logs يعني follow؛ في curl يعني fail على أخطاء HTTP؛ في rm/prune قد يعني Force. |
| `--build / --no-build` | في up: اطلب بناء الصور أو امنعه. Pull وBuild عمليتان مختلفتان. |
| `--wait / --wait-timeout 240` | في up: ينتظر Running/Healthy حسب تعريف كل خدمة ويضع مهلة بالثواني؛ لا يثبت نجاح فحص وظيفي شامل. |
| `--pull never` | في up يمنع سحب الصور؛ يصلح لفحص Local Images، ولا يثبت وجود Tag على Registry. |
| `--tail N / --timestamps / --no-stream` | آخر N أسطر Logs، إضافة توقيت Logs، أو لقطة stats واحدة بالترتيب. |
| `$PWD / $(pwd) / ~/` | مسار Shell الحالي، أو ناتج أمر pwd، أو Home المستخدم. ليست قيمًا داخل الصورة إلا إذا مررتها أو ركبتها. |
| `\` | آخر السطر في Bash يصل الأمر بالسطر التالي؛ لا تضع مسافة بعده. |
| `> FILE / < FILE` | إعادة توجيه stdout إلى ملف مع استبداله، أو قراءة stdin من ملف. >> يضيف بدل الاستبدال. |
| `\|` | يربط stdout لأمر بـstdin للأمر التالي. لا يضمن أن كل أوامر Pipeline نجحت دون فحص أو pipefail. |
| `$${POSTGRES_USER}` | داخل YAML الخاص بـCompose: $$ يؤخر توسعة الدولار ليصل المتغير إلى Shell الحاوية بدل Compose. |
| `${IMAGE_TAG:-1.0.1}` | استبدال Compose بقيمة المتغير أو الافتراضي إذا غاب/فرغ؛ ${VAR:?message} يرفض القيمة الغائبة أو الفارغة. |

اقتبس JSON بـsingle quotes في Bash لتبقى علامات double quotes داخله سليمة. أمثلة Bash ليست قابلة للنسخ كما هي إلى PowerShell.

القيم ID وIMAGE وVOLUME_NAME أمثلة بديلة وليست أسماء حقيقية. استبدلها فقط بالهدف المقصود قبل أي كتابة أو حذف.

## حل المشكلات بسرعة

| العرض | افحص أولًا | التفسير |
| --- | --- | --- |
| Docker Server غير متاح | docker version وWSL Integration | CLI مثبت لكن المحرك غير جاهز أو غير متصل |
| Port already allocated | docker ps وdocker port | تجربة قديمة تحتجز منفذ الجهاز |
| Image pull denied | اسم الحساب وTag وdocker login | صلاحية أو اسم خاطئ، وليس سببًا لحذف البيانات |
| Password authentication failed | إعداد القاعدة الأصلية وLogs | تغيير .env لا يغيّر مستخدم قاعدة قائمة |
| tasks لا يوجد | حالة Volume وinit.sql | ملف التهيئة لا يعاد على قاعدة موجودة تلقائيًا |
| Nginx 502/504 | Logs Backend وDNS و/health | الخلفية غير متاحة أو انتهت مهلة Proxy |
| كاش MISS دائم | /health وRedis TTL | عطل اتصال أو مفتاح منتهٍ |
| Backend يفشل عند البداية | PostgreSQL Health وLogs | أول تهيئة قد تحتاج وقتًا؛ start_period الحالي 90s |
| خطأ CRLF في Bash | .gitattributes وLF | لا تنسخ أوامر PowerShell كأنها Bash |
| Push مرفوض | حساب Git وRemote والتاريخ | هوية Commit ليست صلاحية تسجيل دخول |

## المراجع ونطاق التحقق

الأوامر مأخوذة من رحلة المشروع، وتم تصحيح تفاصيل المنافذ وأسماء الخدمات وسلوك
التخزين بحسب الملفات الحالية. فحصنا بناء المشروع وCRUD والكاش والأمان الأساسي
واستمرار البيانات محليًا، مع فحوص البناء والـAPI والكاش والترويسات على CI. لم ننفذ كل أوامر الحذف أو التثبيت أو الفحوص
الاختيارية كجزء من إعداد هذا المرجع.

- [WSL install](https://learn.microsoft.com/en-us/windows/wsl/install)
- [Docker Desktop WSL](https://docs.docker.com/desktop/features/wsl/)
- [Compose up](https://docs.docker.com/reference/cli/docker/compose/up/)
- [Compose down](https://docs.docker.com/reference/cli/docker/compose/down/)
- [Compose merge و!reset](https://docs.docker.com/reference/compose-file/merge/)
- [Docker CLI reference](https://docs.docker.com/reference/cli/docker/)
- [GitHub push](https://docs.github.com/en/get-started/using-git/pushing-commits-to-a-remote-repository)

# 01 — أساسيات Docker

- **Image**: ملفات التطبيق وبيئة تشغيله في طبقات، مع اسم وTag.
- **Container**: عملية معزولة تعمل من Image، ولها طبقة كتابة مؤقتة.
- **Registry**: مكان تخزين الصور وتوزيعها، مثل Docker Hub.
- **Volume**: تخزين مستقل عن عمر الحاوية.
- **Network**: اتصال بين الحاويات، مع DNS داخلي في الشبكات المخصصة.

## أوامر استكشاف

```bash
docker version
docker image ls
docker ps
docker ps -a
docker compose ps
docker compose logs --tail 50 backend
docker compose exec backend id
docker system df
```

`docker ps` يعرض الحاويات العاملة، و`-a` يضيف المتوقفة.
`stop` يوقف العملية مع الاحتفاظ بالحاوية، و`rm` يحذف الحاوية.
`docker compose down` يحذف حاويات وشبكات المشروع.

## تطبيق على TaskFlow

أربع خدمات: Nginx للواجهة، Flask للـAPI، PostgreSQL للتخزين، وRedis للكاش.
التواصل الداخلي يستخدم أسماء الخدمات ومنافذها الداخلية، وليس منفذ Windows.

`EXPOSE` في Dockerfile يوثّق المنفذ؛ نشره على الجهاز يتم عبر `ports`.
لا تشغّل أوامر `prune` كخطوة إصلاح عامة؛ قد تحذف موارد مشروعات أخرى.

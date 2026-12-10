# 04 — شبكات المشروع

| الشبكة | الخدمات | الهدف |
| --- | --- | --- |
| frontend-network | frontend وbackend | طلبات Nginx إلى Flask |
| data-network | backend وpostgres وredis | وصول الخلفية للبيانات |

`data-network` معرّفة بـ`internal: true`.
الخلفية عضو في الشبكتين؛ الواجهة لا تتصل مباشرة بقاعدة البيانات.
المنفذ الوحيد المنشور على الجهاز هو `127.0.0.1:8080`.

```bash
docker network ls
docker network inspect taskflow_data-network
docker compose exec backend python -c "import socket; print(socket.gethostbyname('postgres'))"
docker compose exec frontend wget -qO- http://backend:5000/health
```

## قواعد الاتصال

- داخل Nginx: `backend:5000`.
- داخل Backend: `postgres:5432` و`redis:6379`.
- من المتصفح: `localhost:8080`، والـAPI على نفس الأصل.
- `localhost` داخل حاوية يشير للحاوية نفسها.

DNS في شبكة Compose يربط اسم الخدمة بعنوانها. إعداد Nginx يستخدم resolver
الخاص بـDocker لإعادة حل اسم Backend عند إعادة إنشاء الحاوية.

شبكة `none` تعزل الحاوية عن الشبكات. شبكة `host` تشارك شبكة المضيف
ودعمها على Docker Desktop يعتمد على الإعدادات؛ لا يستخدمها هذا المشروع.

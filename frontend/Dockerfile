FROM nginx/nginx-unprivileged:alpine

WORKDIR /usr/share/nginx/html

COPY index.html style.css app.js ./

COPY default.conf /etc/nginx/conf.d/default.conf

EXPOSE 8080

USER 101
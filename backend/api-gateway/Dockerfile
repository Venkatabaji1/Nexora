FROM nginx:alpine

COPY infrastructure/docker/nginx.conf /etc/nginx/nginx.conf

EXPOSE 8000

CMD ["nginx", "-g", "daemon off;"]

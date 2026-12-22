# Stage 1: production build of the Angular app.
FROM node:24-alpine AS build
WORKDIR /app
ENV NG_CLI_ANALYTICS=false
# Cap Node's heap so the build fits on a 2 GB server (with swap).
ENV NODE_OPTIONS=--max-old-space-size=1024
COPY package*.json ./
RUN npm ci --no-audit --no-fund --fetch-retries=5 --fetch-retry-mintimeout=2000
COPY . .
RUN npx ng build --configuration production

# Stage 2: static files served by nginx, with /api proxied to backend-php.
FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist/frontend/browser /usr/share/nginx/html
EXPOSE 80
HEALTHCHECK --interval=15s --timeout=5s --retries=5 CMD wget -qO- http://127.0.0.1/ >/dev/null || exit 1

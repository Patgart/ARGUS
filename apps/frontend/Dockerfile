# SPDX-License-Identifier: AGPL-3.0-only
FROM node:24.23.0-alpine@sha256:c20202e30389495313c0525dea9595a486ff2b09dda6bdf40bf95706e2498a54 AS dependencies
WORKDIR /app
COPY --chown=node:node apps/frontend/package*.json ./
RUN chown node:node /app
USER node
RUN npm ci
COPY --chown=node:node apps/frontend/ ./

FROM dependencies AS development
CMD ["node", "node_modules/vite/bin/vite.js", "--host", "0.0.0.0", "--port", "5173", "--strictPort", "--configLoader", "runner"]

FROM dependencies AS build
RUN npm run build

FROM nginx:1.30.8-alpine@sha256:8eb04fe3b385090e9aa02961f77398ad09b6bf33ab07f6669a5bb7acce22c0d3 AS nginx-runtime
RUN apk add --no-cache --upgrade \
    busybox=1.37.0-r32 \
    busybox-binsh=1.37.0-r32 \
    libcrypto3=3.5.10-r0 \
    libssl3=3.5.10-r0 \
    libxml2=2.13.9-r5 \
    ssl_client=1.37.0-r32 \
    xz-libs=5.8.5-r0 \
    zlib=1.4-r0

FROM nginx-runtime AS production
COPY deployment/nginx/frontend.conf /etc/nginx/argus.conf
COPY --from=build /app/dist /usr/share/nginx/html
COPY LICENSE /usr/share/nginx/html/LICENSE
USER nginx
ENTRYPOINT ["nginx", "-g", "daemon off;", "-c", "/etc/nginx/argus.conf"]

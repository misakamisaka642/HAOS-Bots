FROM node:24-alpine

# 使用与 HA 应用版本一致的官方发行版。
ARG LLBOT_VERSION=9.2.2
RUN apk add --no-cache python3 ffmpeg tzdata unzip wget ca-certificates tini
ENV LLBOT_VERSION=${LLBOT_VERSION} \
    TZ=Asia/Tokyo \
    LLBOT_CONTAINER=1 \
    LLBOT_DATA_DIR=/data/llbot \
    LLBOT_WEBUI_HOST=0.0.0.0 \
    LLBOT_WEBUI_PORT=1003

WORKDIR /app/llbot
# Upstream renamed LLBot.zip to LuckyLillia.zip.
RUN wget "https://github.com/LuckyLilliaDev/LuckyLilliaBot/releases/download/v${LLBOT_VERSION}/LuckyLillia.zip" -O /tmp/llbot.zip \
 && unzip /tmp/llbot.zip -d /app/llbot \
 && test -f /app/llbot/llbot.js \
 && rm /tmp/llbot.zip
COPY run.sh /run.sh
RUN chmod 0755 /run.sh

# Do NOT declare a separate VOLUME for /app/llbot/data. HA persists /data.
ENTRYPOINT ["/sbin/tini","--","/run.sh"]

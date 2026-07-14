# Real-time WebSocket server (Centrifugo).
#
# The upstream Centrifugo binary is not vendored in this repository; we run the
# official image and layer in our channel/namespace configuration. This keeps the
# repo small and always pulls a patched, up-to-date server.
FROM centrifugo/centrifugo:v4

COPY centrifugo_app/config.json /centrifugo/config.json

EXPOSE 80
ENTRYPOINT ["centrifugo", "-c", "config.json"]

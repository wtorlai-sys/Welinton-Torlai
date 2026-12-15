#!/usr/bin/env bash
# uso: dl.sh NN arquivo.mp4  -> baixa clipe gerado do CDN do Higgsfield para clips/NN.mp4
B=https://d8j0ntlcm91z4.cloudfront.net/user_3MwJzIYgDVgMqEA0b6V56PbZU9t
cd "$(dirname "$0")"; while [ $# -ge 2 ]; do curl -sf -o clips/$1.mp4 "$B/$2" && echo "ok $1" || echo "FAIL $1"; shift 2; done

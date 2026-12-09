FROM docker.io/library/debian:trixie-slim

ARG BUILD_ARCH
ARG BUILD_VERSION=0.0.0-dev
# Pins written by scripts/native_pin.py from ftw-native-release.json.
ARG FTW_VERSION=v0.186.0-beta.1

# ca-certificates/curl fetch the package; tzdata keeps plan windows right;
# wget is what healthcheck.sh uses; setpriv (util-linux) drops to uid 100;
# jq reads Supervisor's MQTT broker in mqtt-service.sh.
RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl tzdata wget util-linux jq \
    && rm -rf /var/lib/apt/lists/*

# Packages downloaded from the verified fork build, placed locally before build.
COPY packages/ /tmp/ftw-packages/
RUN set -eu; \
    case "${BUILD_ARCH:-$(dpkg --print-architecture)}" in \
      amd64) arch=amd64 ;; \
      aarch64|arm64) arch=arm64 ;; \
      *) exit 1 ;; \
    esac; \
    cd /tmp/ftw-packages; \
    pkg="ftw-linux-${arch}.tar.gz"; \
    sha256sum -c "${pkg}.sha256"; \
    mkdir -p /app; \
    tar -xzf "${pkg}" -C /app; \
    rm -rf /tmp/ftw-packages; \
    rm -f /app/ftw-launcher; \
    ln -s /app/ftw-cli /usr/local/bin/ftw; \
    chown -R 0:0 /app

COPY run.sh healthcheck.sh mqtt-service.sh /usr/local/bin/
RUN chmod 0755 /usr/local/bin/run.sh /usr/local/bin/healthcheck.sh \
    && chmod 0644 /usr/local/bin/mqtt-service.sh

ENV HOME=/data \
    FTW_HA_INGRESS=1 \
    FTW_SELFUPDATE_ENABLED=0 \
    FTW_BUNDLE=home_assistant_addon \
    FTW_BUNDLE_VERSION=${BUILD_VERSION} \
    FTW_IMAGE_TAG=${FTW_VERSION}

LABEL io.hass.type="app" \
    io.hass.arch="${BUILD_ARCH}" \
    io.hass.version="${BUILD_VERSION}" \
    org.opencontainers.image.title="FTW Diagnostics" \
    org.opencontainers.image.source="https://github.com/Heddan76/home-assistant-addons" \
    org.opencontainers.image.licenses="Apache-2.0" \
    com.sourceful.ftw.core.version="${FTW_VERSION}" \
    com.sourceful.ftw.update-owner="home_assistant_supervisor"

WORKDIR /data
EXPOSE 18099
HEALTHCHECK --interval=15s --timeout=5s --start-period=30s --retries=8 \
    CMD ["/usr/local/bin/healthcheck.sh"]
ENTRYPOINT ["/usr/local/bin/run.sh"]

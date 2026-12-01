# Base digest captured from the existing deployment; no implicit upstream upgrade.
ARG LDR_BASE_IMAGE=localdeepresearch/local-deep-research@sha256:ce95481a35d3eebc2c1ae7bd34fad426108c3fb8d1a22f66c9e772276869c2f0
FROM ${LDR_BASE_IMAGE}
USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends chromium chromium-sandbox xvfb xauth x11-utils fonts-noto-cjk iptables \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*
# Discover site-packages through the application interpreter, not a Python minor version.
RUN /usr/local/bin/pip3 install --no-cache-dir --no-input \
      --target="$(/install/.venv/bin/python -c 'import sysconfig; print(sysconfig.get_path("purelib"))')" \
      "ddgs==9.16.0"
# Keep dependency installation cached across verifier-only edits.
COPY local_deep_research/ /tmp/astro-dra/overlays/
COPY deployment/install_overlays.py deployment/overlay-manifest.json deployment/install_accounts.py deployment/retire_headless.py /tmp/astro-dra/
RUN /install/.venv/bin/python /tmp/astro-dra/install_overlays.py \
      --source /tmp/astro-dra/overlays --manifest /tmp/astro-dra/overlay-manifest.json \
    && /install/.venv/bin/python /tmp/astro-dra/install_accounts.py --source /tmp/astro-dra/overlays \
    && /install/.venv/bin/python -c "import ddgs, research_verify; from research_verify.doi_validator import DoiValidator; from research_verify.constraint_matcher import ConstraintMatcher; from research_verify.citation_qc import CitationQc; from research_verify.publication import Publication" \
    && /install/.venv/bin/python /tmp/astro-dra/retire_headless.py \
    && rm -rf /tmp/astro-dra
COPY deployment/start_x11.sh /usr/local/bin/dra-start-x11
COPY deployment/start_public_browser.sh /usr/local/bin/dra-start-public-browser
COPY deployment/browser_proxy.py deployment/proxy_relay.py /opt/dra/transport/
# Inherit entrypoint, command, healthcheck and its switch to ldruser.

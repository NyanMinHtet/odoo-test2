# syntax=docker/dockerfile:1
ARG ODOO_TAG=19.0
FROM odoo:${ODOO_TAG}

USER root

# System packages useful for Odoo development/deployment
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    less \
    && rm -rf /var/lib/apt/lists/*

# Python dependencies required by the custom addons
COPY --chown=odoo:odoo ./odoo/requirements.txt /tmp/requirements.txt
RUN python3 -m pip install --no-cache-dir --break-system-packages -r /tmp/requirements.txt \
    && rm /tmp/requirements.txt

# Copy custom addons into the image
COPY --chown=odoo:odoo ./odoo/custom-addons /mnt/extra-addons

# Odoo configuration
COPY --chown=odoo:odoo ./odoo/odoo.conf /etc/odoo/odoo.conf

USER odoo
CMD ["odoo", "-c", "/etc/odoo/odoo.conf"]

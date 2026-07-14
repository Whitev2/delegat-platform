# Separate build image to keep the final image small
FROM python:3.11 as compile-image
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
COPY app/requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
 && pip install --no-cache-dir -r requirements.txt

# Final runtime image
FROM python:3.11
COPY --from=compile-image /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
WORKDIR /delegat

COPY app ./app
COPY app/starter.sh .

# Configuration is injected at runtime via environment variables (see docker-compose env_file),
# never baked into the image.

ENTRYPOINT ["bash", "starter.sh"]

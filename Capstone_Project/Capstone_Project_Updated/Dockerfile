FROM python:3.14.0-slim-bookworm@sha256:d13fa0424035d290decef3d575cea23d1b7d5952cdf429df8f5542c71e961576
ARG RELEASE_ID=capstone-a
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/src CAPSTONE_RELEASE_ID=${RELEASE_ID}
WORKDIR /app
COPY src /app/src
COPY contracts /app/contracts
COPY scripts/healthcheck.py /app/healthcheck.py
COPY scripts/smoke.py /app/smoke.py
RUN mkdir -p /outputs /snapshot /catalog /authority && chown -R 10001:10001 /outputs
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=2s --start-period=10s --retries=3 CMD ["python", "/app/healthcheck.py"]
CMD ["python", "-B", "-m", "survey_agent.api", "--database", "/snapshot/synthetic.sqlite", "--catalog", "/catalog", "--output", "/outputs", "--host", "0.0.0.0"]

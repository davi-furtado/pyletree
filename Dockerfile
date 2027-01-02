# Run it on the current folder:
#   docker run --rm -v "${PWD}:/data:ro" pyletree

FROM python:3.15-slim
COPY pyproject.toml README.md LICENSE /src/
COPY src /src/src
RUN pip install --no-cache-dir /src && rm -rf /src
WORKDIR /data
ENTRYPOINT ["pyletree"]

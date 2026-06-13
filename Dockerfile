# MoodTale API — Hugging Face Docker Space
# Docs: https://huggingface.co/docs/hub/spaces-sdks-docker

FROM python:3.12-slim

RUN useradd -m -u 1000 user

WORKDIR /app

COPY --chown=user requirements.txt requirements.txt
RUN pip install --no-cache-dir --upgrade -r requirements.txt

COPY --chown=user . /app

RUN mkdir -p /data && chown user:user /data

ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    DATABASE_URL=sqlite:////data/moodtale.db \
    PORT=7860

USER user

EXPOSE 7860

CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT}"]

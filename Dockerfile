FROM python:3.13-slim
WORKDIR /app
COPY redirect_rescue ./redirect_rescue
COPY tests ./tests
USER 65534:65534
CMD ["python", "-m", "unittest", "discover", "-s", "tests", "-v"]

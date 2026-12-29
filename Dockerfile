# KP26 World Ledger reproducibility image. Author: KEYUR SHAILESHKUMAR PATEL
# Pins the runtime only; upstream data vintages may revise (see
# docs/ADVERSARIAL_AUDIT.md). Private, unreleased. OSF HELD.
FROM python:3.12-slim
WORKDIR /ledger
COPY . /ledger
RUN python3 -m compileall -q src tools tests
CMD ["python3", "-m", "unittest", "discover", "-s", "tests"]

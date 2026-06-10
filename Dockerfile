# LigandDock-AutoPipe Docker image
# Prepared and maintained by Dr. Kartikay Prasad
# GitHub: https://github.com/kartikayprasad
# Reference: https://www.udemy.com/course/molecular-docking-course-leading-from-beginner-to-advance/

FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        software-properties-common \
        ca-certificates \
    && add-apt-repository universe \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
        python3 \
        python3-pip \
        openbabel \
        autodock-vina \
        bash \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY docking_pipeline.py /app/docking_pipeline.py
COPY requirements.txt /app/requirements.txt
COPY README.md /app/README.md
COPY TUTORIAL.md /app/TUTORIAL.md
COPY examples /app/examples
COPY docs /app/docs

RUN chmod +x /app/docking_pipeline.py

ENTRYPOINT ["python3", "/app/docking_pipeline.py"]
CMD ["--help"]

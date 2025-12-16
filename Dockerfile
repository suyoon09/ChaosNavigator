# The Trojan Horse Container
# Lightweight, Secure, Ready for Production.

FROM python:3.9-slim

# 1. Set Working Directory
WORKDIR /app

# 2. Install Dependencies
# We use a requirements file logic here for simplicity in the artifacts
RUN pip install torch numpy

# 3. Copy The Brain & Body
COPY chaos_brain.py .
COPY chaos_brain.pth .
COPY k8s_sidecar.py .

# 4. Define the Entrypoint
# When Kubernetes starts this pod, it runs the Sidecar
CMD ["python", "k8s_sidecar.py"]

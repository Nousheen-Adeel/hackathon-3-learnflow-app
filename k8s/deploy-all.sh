#!/usr/bin/env bash
set -euo pipefail

echo "==> Deploying LearnFlow to Kubernetes"

# Use minikube's Docker daemon
eval $(minikube docker-env 2>/dev/null) || true

# Create namespace
kubectl apply -f k8s/namespace.yaml

# Build all images
echo "==> Building Docker images..."
for service in triage-agent concepts-agent code-review-agent debug-agent exercise-agent progress-agent; do
  echo "  Building $service..."
  docker build -t "$service:latest" "services/$service"
done

echo "  Building frontend..."
docker build -t learnflow-frontend:latest frontend/

# Deploy Dapr components (if Dapr is installed)
if kubectl get crd components.dapr.io >/dev/null 2>&1; then
  echo "==> Deploying Dapr components..."
  kubectl apply -f k8s/dapr-components.yaml
fi

# Deploy all services
echo "==> Deploying services..."
kubectl apply -f k8s/agents.yaml
kubectl apply -f k8s/frontend.yaml

# Wait for rollouts
echo "==> Waiting for deployments..."
for deployment in triage-agent concepts-agent code-review-agent debug-agent exercise-agent progress-agent learnflow-frontend; do
  kubectl rollout status deployment/"$deployment" -n learnflow --timeout=120s || echo "WARN: $deployment not ready"
done

echo ""
echo "==> LearnFlow deployed!"
echo "Access frontend: minikube service learnflow-frontend -n learnflow --url"
echo "Check status: kubectl get pods -n learnflow"

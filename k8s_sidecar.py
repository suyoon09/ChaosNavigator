import torch
import time
import json
import logging
import random
from chaos_brain import ChaosPINN, generate_server_load

# Mocking Kubernetes Client for the Prototype
# In production: from kubernetes import client, config
class MockK8sClient:
    def __init__(self):
        self.replicas = 5
        print("🔌 Connected to Kubernetes Cluster (Mock: production-cluster-01)")

    def get_metrics(self):
        # In prod: client.CustomObjectsApi().list_namespaced_custom_object(...)
        # Here: Simulate scraping the Metrics Server
        return {
            "cpu_usage": random.uniform(0.1, 0.9),
            "memory_usage": random.uniform(0.3, 0.7)
        }

    def scale_deployment(self, new_replicas):
        print(f"⚙️  KUBERNETES API: Scaling Deployment 'backend-api' from {self.replicas} -> {new_replicas}")
        self.replicas = new_replicas

# Setup Professional Logging (The "Enterprise" Feature)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    filename='chaos_navigator.log'
)

def run_sidecar(dry_run=False):
    print("🚀 Chaos Navigator Sidecar Starting...")
    print(f"🛡  Mode: {'DRY RUN (Safety On)' if dry_run else 'ACTIVE (Safety Off)'}")
    
    # 1. Initialize Brain
    model = ChaosPINN()
    try:
        model.load_state_dict(torch.load("chaos_brain.pth"))
        model.eval()
        print("🧠 Brain Loaded: chaos_brain.pth")
    except FileNotFoundError:
        print("❌ Error: Brain not found.")
        return

    # 2. Connect to Cluster
    k8s = MockK8sClient()
    
    # 3. Main Control Loop (The "Nervous System")
    window = []
    
    # Simulate a "Shift" (The 5 Minute Window)
    print("waiting for telemetry...")
    
    # We simulate a stream of data
    stream = generate_server_load(steps=100)
    
    for t, metric in enumerate(stream):
        # A. Ingest Telemetry
        window.append(metric)
        if len(window) > 3:
            window.pop(0)
            
        if len(window) == 3:
            # B. Predict Gravity (Server Load)
            with torch.no_grad():
                input_tensor = torch.FloatTensor(window).unsqueeze(0)
                predicted_load = model(input_tensor).item()
            
            # C. Decision Logic
            current_replicas = k8s.replicas
            action = "HOLD"
            target_replicas = current_replicas
            
            if predicted_load > 0.8:
                action = "SCALE_UP"
                target_replicas += 1
            elif predicted_load < 0.4:
                action = "SCALE_DOWN"
                target_replicas = max(1, target_replicas - 1)
            
            # D. Execution (If not Dry Run)
            if action != "HOLD":
                if not dry_run:
                    k8s.scale_deployment(target_replicas)
                else:
                    print(f"⚠️  [DRY RUN] Would scale {current_replicas} -> {target_replicas}")
            
            # E. Audit Logging (The Value Prop)
            log_entry = {
                "timestamp": time.time(),
                "cluster": "production-cluster-01",
                "current_load": metric,
                "predicted_gravity": predicted_load,
                "action": action,
                "replicas": k8s.replicas
            }
            logging.info(json.dumps(log_entry))
            
            # Visualization for CLI
            print(f"T={t} | Load: {metric:.2f} | Pred: {predicted_load:.2f} | Action: {action}")
            
            time.sleep(0.1)

if __name__ == "__main__":
    run_sidecar(dry_run=False)

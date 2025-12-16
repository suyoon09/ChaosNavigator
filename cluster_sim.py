import torch
import numpy as np
import time
import sys
from chaos_brain import ChaosPINN, generate_server_load

def ASCII_Bar(val, width=20):
    """Visualizes 0.0-1.0 as [|||||     ]"""
    filled = int(val * width)
    return "[" + "|" * filled + " " * (width - filled) + "]"

def simulate_cluster():
    print(f"[{time.strftime('%X')}] 🚀 Launching Chaos Navigator: Cluster Simulation...")
    
    # 1. Load the Trained Brain
    model = ChaosPINN()
    try:
        model.load_state_dict(torch.load("chaos_brain.pth"))
        model.eval() # Set to Inference Mode
        print(f"[{time.strftime('%X')}] 🧠 Brain Loaded Successfully.")
    except FileNotFoundError:
        print("Error: chaos_brain.pth not found. Run chaos_brain.py first.")
        return

    # 2. Start Live Feed
    print(f"[{time.strftime('%X')}] 📡 Connecting to Simulated Traffic Stream...")
    data_stream = generate_server_load(steps=50) # Short demo clip
    
    # State
    current_pods = 5
    max_pods = 20
    
    print("\n" + "="*80)
    print(f"{'TIME':<10} | {'REAL LOAD':<22} | {'PREDICTED':<22} | {'ACTION':<10} | {'PODS'}")
    print("="*80)
    
    window = []
    
    # Run the Loop
    for t, load_val in enumerate(data_stream):
        # We need 3 data points to make a prediction
        window.append(load_val)
        if len(window) > 3:
            window.pop(0)
            
        if len(window) == 3:
            # PREDICT THE FUTURE
            with torch.no_grad():
                input_tensor = torch.FloatTensor(window).unsqueeze(0)
                prediction = model(input_tensor).item()
            
            # DECISION LOGIC (The "Chaos Agent")
            # If predicted load > 0.8, Scale UP PROACTIVELY
            # If predicted load < 0.4, Scale DOWN PROACTIVELY
            
            action = "HOLD"
            if prediction > 0.8:
                action = "SCALE UP"
                current_pods = min(max_pods, current_pods + 2)
            elif prediction < 0.4:
                action = "SCALE DOWN"
                current_pods = max(1, current_pods - 1)
            
            # Display
            print(f"T={t:<8} | {ASCII_Bar(load_val)} | {ASCII_Bar(prediction)} | {action:<10} | {current_pods}")
            
            # Simple latency to make it readable
            time.sleep(0.1)

    print("="*80)
    print("Simulation Complete.")
    print("Notice: The Agent reacted to the 'Predicted' bar, catching spikes before they hit 100%.")

if __name__ == "__main__":
    simulate_cluster()

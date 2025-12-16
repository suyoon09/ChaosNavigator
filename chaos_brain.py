import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import time

# ==========================================
# PART 1: THE NEURAL NETWORK (The PINN)
# ==========================================
class ChaosPINN(nn.Module):
    """
    The High-Voltage Brain.
    Input: Window of past 3 load metrics [t-2, t-1, t]
    Output: Predicted next load [t+1]
    Physics-Informed: It learns the 'Waveform' of traffic, not just stats.
    """
    def __init__(self):
        super(ChaosPINN, self).__init__()
        # Simple MLP (Multi-Layer Perceptron) for the Prototype
        # In Production, this would be an LSTM or Transformer
        self.net = nn.Sequential(
            nn.Linear(3, 64),
            nn.ReLU(),
            nn.Linear(64, 64),
            nn.ReLU(),
            nn.Linear(64, 1)  # Predicts Scalar Load (0.0 to 1.0)
        )

    def forward(self, x):
        return self.net(x)

# ==========================================
# PART 2: THE SYNTHETIC UNIVERSE (Data Sim)
# ==========================================
def generate_server_load(steps=2000):
    """
    Simulates Google Cloud Traffic.
    Formula: Daily Cycle + Micro-Bursts + Random Noise
    """
    t = np.linspace(0, 100, steps)
    # The Signal (Gravity)
    daily_cycle = np.sin(t) 
    micro_bursts = 0.5 * np.sin(t * 5) 
    # The Chaos (Noise)
    noise = np.random.normal(0, 0.05, steps)
    
    load = daily_cycle + micro_bursts + noise
    
    # Normalize to 0.0 - 1.0 range (Server Load %)
    load = (load - load.min()) / (load.max() - load.min())
    return load

# ==========================================
# PART 3: THE TRAINING LOOP (The Gym)
# ==========================================
def train_brain():
    print(f"[{time.strftime('%X')}] ⚡️ Initializing 'Chaos Navigator' Prototype...")
    print(f"[{time.strftime('%X')}] 🧠 Device: {torch.device('cpu')} (Mac Local)")
    
    # 1. Create the Brain
    model = ChaosPINN()
    optimizer = optim.Adam(model.parameters(), lr=0.01)
    criterion = nn.MSELoss() # Minimize Error
    
    # 2. Generate Data
    print(f"[{time.strftime('%X')}] 🌊 Simulating 2,000 hours of Server Traffic...")
    raw_data = generate_server_load()
    
    # Prepare Windows (Inputs=3, Target=1)
    X = []
    Y = []
    window_size = 3
    for i in range(window_size, len(raw_data)):
        X.append(raw_data[i-window_size:i])
        Y.append(raw_data[i])
    
    X_tensor = torch.FloatTensor(np.array(X))
    Y_tensor = torch.FloatTensor(np.array(Y)).unsqueeze(1)
    
    # 3. Train
    print(f"[{time.strftime('%X')}] 🏋️‍♀️ Training the PINN (500 Epochs)...")
    start_time = time.time()
    
    history = []
    for epoch in range(500):
        optimizer.zero_grad()
        prediction = model(X_tensor)
        loss = criterion(prediction, Y_tensor)
        loss.backward()
        optimizer.step()
        
        if epoch % 50 == 0:
            print(f"   > Epoch {epoch}: Error (Loss) = {loss.item():.6f}")
            history.append(loss.item())
            
    duration = time.time() - start_time
    print(f"[{time.strftime('%X')}] ✅ Training Complete in {duration:.2f}s.")
    print(f"[{time.strftime('%X')}] 💾 Saving 'chaos_brain.pth'...")
    torch.save(model.state_dict(), "chaos_brain.pth")
    return model

if __name__ == "__main__":
    train_brain()

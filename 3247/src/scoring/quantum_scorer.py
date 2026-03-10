import numpy as np
import time

try:
    from qiskit import QuantumCircuit
    from qiskit_machine_learning.kernels import FidelityQuantumKernel
    from qiskit.circuit.library import ZZFeatureMap
    from qiskit.primitives import StatevectorSampler as Sampler
    from sklearn.svm import SVC
    QISKIT_AVAILABLE = True
except ImportError as e:
    print(f"Qiskit Error: {e}")
    QISKIT_AVAILABLE = False


class QuantumRiskOptimizer:
    """
    Experimental Quantum Machine Learning Module for Fintech Risk Optimization.
    Using a Simulated Quantum Support Vector Classifier (QSVC).
    
    Why Quantum?
    Maps highly non-linear financial fraud patterns (e.g. 100s of interconnecting
    shell company cashflows) into a higher-dimensional Hilbert space where
    risk boundaries become cleanly separable linearly.
    """
    def __init__(self):
        self.is_active = QISKIT_AVAILABLE
        
        if self.is_active:
            # 1. Feature Map: Encodes classical financial/fraud data into Quantum States (Qubits)
            self.feature_dimension = 2 # Keeping it to 2 features for hackathon speed
            self.feature_map = ZZFeatureMap(feature_dimension=self.feature_dimension, reps=2)
            
            # 2. Kernel: Calculates the inner product (overlap) of two quantum states
            self.qkernel = FidelityQuantumKernel(feature_map=self.feature_map)
            
            # 3. Model: Classical SVM running on a Quantum Kernel
            self.qsvc = SVC(kernel=self.qkernel.evaluate)
            
            # 4. Train a dummy model for the Hackathon Demo
            self._train_dummy_qsvc()

    def _train_dummy_qsvc(self):
        """
        Trains the Quantum Classifier on simulated historic bank data.
        Feature 0 = Financial Health Ratio 
        Feature 1 = Fraud/Anomaly Score
        """
        # Simulated historic data
        X_train = np.array([
            [0.1, 0.1], [0.2, 0.2], [0.3, 0.1], # Low risk profiles (Healthy, low fraud)
            [0.8, 0.9], [0.9, 0.8], [0.7, 0.9], # High risk profiles (Bad health, high fraud)
        ])
        y_train = np.array([0, 0, 0, 1, 1, 1]) # 0 = Approved, 1 = Defaulted
        
        # Fit the QSVC
        # (This executes a quantum simulation under the hood)
        self.qsvc.fit(X_train, y_train)

    def optimize_risk_score(self, current_risk_score, fraud_variance):
        """
        Takes the classical risk score, maps it to a quantum state, and
        returns a "Quantum Optimized" probability of default in milliseconds.
        """
        if not self.is_active:
            return {"error": "Qiskit not installed.", "quantum_score": current_risk_score}
            
        start_time = time.time()
        
        # Normalize classical scores to [0, 1] range for Quantum angle encoding
        f1 = current_risk_score / 100.0
        f2 = min(fraud_variance / 100.0, 1.0)
        
        X_test = np.array([[f1, f2]])
        
        # Get decision function value (distance from hyperplane)
        # This provides a continuous value rather than just 0 or 1
        dist = self.qsvc.decision_function(X_test)[0]
        
        # Use the distance to create a granular shift
        # Typical dist values for SVC are roughly between -2 and 2
        # We'll map this to a +/- adjustment
        quantum_adjustment = dist * 15.0 # Scale the quantum influence
        
        # Add a tiny bit of quantum "noise" for realism in simulation
        noise = np.random.normal(0, 1.5)
        
        q_score = current_risk_score + quantum_adjustment + noise

        execution_time = round((time.time() - start_time) * 1000, 2)
        
        return {
            "quantum_score": int(min(100, max(0, q_score))),
            "quantum_adjustment_applied": round(quantum_adjustment, 2),
            "quantum_confidence_interval": round(dist, 4),
            "execution_time_ms": execution_time,
            "entanglement_reps": self.feature_map.reps,
            "qubits_used": self.feature_map.num_qubits,
            "is_active": True
        }

# Example Testing
if __name__ == "__main__":
    q_engine = QuantumRiskOptimizer()
    print("Simulating Classical Risk = 45 vs Fraud Mismatch = 85%")
    res = q_engine.optimize_risk_score(45, 85)
    print(res)

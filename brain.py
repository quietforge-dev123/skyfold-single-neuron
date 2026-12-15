import math
import json
from pathlib import Path


# Load trained parameters
model_path = Path(__file__).with_name(
    "bird_model_original.json"
)

with open(model_path, "r") as file:
    model = json.load(file)


# Learned parameters
w1 = model["w1"]
w2 = model["w2"]
w3 = model["w3"]
bias = model["bias"]

threshold = 0.9


def decide(distance, offset, velocity):

    # Normalize inputs
    x1 = distance / 300
    x2 = offset / 600
    x3 = velocity / 480

    # Weighted sum
    z = x1 * w1 + x2 * w2 + x3 * w3 + bias

    # Sigmoid activation
    prediction = 1 / (1 + math.exp(-z))

    # Decision
    return prediction >= threshold

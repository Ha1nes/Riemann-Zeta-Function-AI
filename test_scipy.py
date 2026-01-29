import numpy as np
from scipy.special import zeta

try:
    z = zeta(0.5 + 14.134j, 1)
    print(f"zeta(0.5 + 14.134j, 1) = {z}")
    print("Complex support: YES")
except Exception as e:
    print(f"Error: {e}")
    print("Complex support: NO")

try:
    z2 = zeta(2.0)
    print(f"zeta(2.0) (one arg) = {z2}")
except Exception as e:
    print(f"Error calling one arg: {e}")

Requirement:
- For f < 500 MHz Fresnel influence must be capped: <= 0.100.

Policy:
- If f_mhz < 500: fresnel_influence = min(fresnel_influence, 0.10)
- UI must not display Fresnel influence > 0.100 for f < 500 MHz.

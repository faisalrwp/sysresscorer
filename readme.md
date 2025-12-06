content = """
<div align="center">

# 🛡️ Resilience Score Calculator  
### A modern, feature-rich GUI application for computing software/system resilience using weighted statistical inputs.

<img src="docs/banner.png" width="800"/>

---

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python)
![Tkinter](https://img.shields.io/badge/Tkinter-UI-green?style=for-the-badge)
![ttkbootstrap](https://img.shields.io/badge/ttkbootstrap-Theme-blueviolet?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)

</div>

---

# 🧩 Understanding V, H, and T

The resilience score is based on three normalized parameters, each ranging from **0 to 1**.

Higher numbers represent **more risk** and therefore **lower resilience**.

---

## 🔴 V — Compromise Probability (0–1)

Represents the likelihood that the system can be compromised based on threat exposure, vulnerabilities, and risk posture.

| V Range | Meaning |
|---------|---------|
| **0.0 – 0.2** | Very low risk |
| **0.2 – 0.5** | Low–moderate risk |
| **0.5 – 0.7** | Noticeable risk |
| **0.7 – 1.0** | High probability of compromise |

**Examples:** CVSS-derived probability, exposure scoring, attack surface analysis.

---

## 🟠 H — Hygiene Score (0–1)  
⚠️ Higher H = worse hygiene (inverted scale)

Represents configuration quality, patching, updates, compliance, and system cleanliness.

| H Range | Meaning |
|---------|---------|
| **0.0 – 0.2** | Excellent hygiene |
| **0.2 – 0.5** | Good hygiene |
| **0.5 – 0.7** | Noticeable issues |
| **0.7 – 1.0** | Poor hygiene / outdated |

**Examples:** patch status, config drift, SOC findings.

---

## 🔵 T — Telemetry Score (0–1)  
⚠️ Higher T = worse telemetry (inverted scale)

Represents visibility, monitoring and log completeness.

| T Range | Meaning |
|---------|---------|
| **0.0 – 0.2** | Excellent telemetry |
| **0.2 – 0.5** | Good visibility |
| **0.5 – 0.7** | Partial blind spots |
| **0.7 – 1.0** | Very poor telemetry |

**Examples:** SIEM coverage %, EDR health, logging completeness, monitoring gaps.

---

## ▶ Final Formula

\[
S_s = 1 - (\alpha_V V + \alpha_H H + \alpha_T T)
\]

Where the three weights must always sum to **1.0**.

---



# 📄 **Overview**

The **Resilience Score Calculator** is a powerful and interactive GUI tool built with  
🖼️ **ttkbootstrap**,  
📊 **Matplotlib**, and  
📁 optional **Pandas** support.

It computes a resilience proxy value using:

\\[
S_s = 1 - (α_V V + α_H H + α_T T)
\\]

Where:

| Symbol | Meaning |
|--------|---------|
| `V` | Compromise probability (0–1) |
| `H` | Hygiene score (0–1) |
| `T` | Telemetry score (0–1) |
| `αV`, `αH`, `αT` | User-controlled weights that sum to **1** |

The application supports:

- ✔ CSV processing  
- ✔ Manual table entry  
- ✔ Row-specific dynamic weighting  
- ✔ Live graph rendering (Line, Bar, Scatter)  
- ✔ Theme customization  
- ✔ Export to CSV  
- ✔ Intelligent weight enforcement  

---

# ✨ **Key Features**

### 🎚️ Real-Time Weight Slider Controls  
Weights must sum to **exactly 1.0**.  
The UI prevents invalid combinations and shows the **remaining difference** in real-time.

---

### 📁 CSV File Processing
Supports CSV files with column names in **any case**:


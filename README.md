# Hill Cipher Visualizer

**Author:** Kody Graham  
**Course:** Linear Algebra  
**Date:** 11/25/2025  

## Overview
This project is an interactive **Hill Cipher visualizer** built with Python and Tkinter. It demonstrates how matrix multiplication modulo *n* is used in classical cryptography by walking users step-by-step through **encryption and decryption** using a 2×2 key matrix.

The goal of the project is to make the linear algebra behind the Hill Cipher visual, intuitive, and easy to follow.

## Features
- Encrypt and decrypt text using a 2×2 Hill Cipher key matrix  
- Step-by-step visualization of:
  - Character → number mapping  
  - Block formation  
  - Matrix multiplication  
  - Modular reduction  
- Animated transitions for each step  
- Two alphabet modes:
  - **Classic Mode:** A–Z alphabet (mod 26)  
  - **Extended Mode:** All printable ASCII characters (mod 95)  
- Fullscreen support for demonstrations and presentations  

## Requirements
- Python 3.x  
- Tkinter (included with most Python installations)

## How to Run
```bash
python hill_visualizer.py

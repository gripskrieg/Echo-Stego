# Echo Stego 

**Echo Stego** is a modern, Python-based audio steganography tool that hides files inside `.wav` audio tracks using the **Echo Hiding** method. It features a sleek GUI, AES-256 encryption, and real-time waveform visualization.


##  Features

*   **Echo Hiding**: Embeds data imperceptibly by manipulating audio echoes ($d_0=100$, $d_1=150$ samples).
*   **AES-256 Encryption**: Secure your hidden files with military-grade encryption (GCM mode) and a custom passphrase.
*   **Modern GUI**: Built with `customtkinter` for a clean, dark-mode friendly interface.
*   **Visualization**: View input/output waveforms and compare signal differences with stem plots.
*   **Verification**: Built-in tools to compare recovered data against the original file to ensure integrity.
*   **Audio Playback**: Listen to your cover and stego audio directly within the app.

##  Installation

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/yourusername/Echo_Stego.git
    cd Echo_Stego
    ```

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
    *Requires Python 3.8+*

##  Usage

Run the application:
```bash
python main.py
```

### Hiding Data
1.  Go to the **Configuration** tab.
2.  Select your **Cover Audio** (`.wav`) and **Secret File**.
3.  (Optional) Enable **Encryption** and set a passphrase.
4.  Adjust **Echo Amplitude** (Recommended: >50% for robustness).
5.  Click **HIDE DATA**.

### Recovering Data
1.  Go to the **Decode & Recover** tab.
2.  Select the **Stego Audio** file.
3.  Enter the passphrase (if encrypted).
4.  Click **RECOVER DATA**.

##  How It Works
This tool uses **Echo Hiding**, a technique that embeds data by introducing short, imperceptible echoes. A delay of ~2.2ms represents a `0`, and ~3.4ms represents a `1`. The decoding process uses **Cepstrum Analysis** to detect these echo peaks and reconstruct the data.

For a deep dive into the technology, check out [OVERVIEW.md](OVERVIEW.md).





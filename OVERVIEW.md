# Echo Stego: Audio Steganography Overview

## Introduction to Audio Steganography

Steganography is the practice of concealing a message within another non-secret message or physical object to avoid detection. Unlike cryptography, which hides the *content* of a message, steganography hides the *existence* of the message itself.

**Audio Steganography** specifically involves hiding data within audio signals. The goal is to embed secret information in a way that is inaudible to the human ear (imperceptible) while remaining robust enough to be recovered.

Common methods include:
*   **LSB (Least Significant Bit) Coding**: Replacing the smallest bits of audio samples with secret data. High capacity but fragile.
*   **Phase Coding**: Manipulating the phase of the audio signal.
*   **Echo Hiding**: The method used in this application.

### What is Echo Hiding?
Echo hiding embeds data by introducing a short, imperceptible echo to the host signal. The delay of this echo varies to represent binary data:
*   **Delay 0 ($d_0$)**: Represents a binary '0'.
*   **Delay 1 ($d_1$)**: Represents a binary '1'.

By segmenting the audio and applying these specific delays, we can encode a stream of bits. The delays are chosen to be very short (typically < 3-4 ms), so the human ear perceives them as a slight change in resonance or timbre rather than a distinct echo.

## What This Program Does

**Echo Stego** is a Python application that allows you to:
1.  **Hide Files**: Embed any file (text, image, etc.) inside a standard `.wav` audio file.
2.  **Encrypt Data**: Secure your hidden file with AES-256 encryption using a custom passphrase.
3.  **Visualize**: See the changes in the audio waveform and compare the original vs. stego signal.
4.  **Recover**: Extract the hidden file from the stego audio and verify its integrity.

## How It Works

### Encoding (Hiding) process
1.  **Input**: The user selects a cover audio file (`.wav`) and a secret file.
2.  **Encryption (Optional)**: If enabled, the secret file is encrypted using AES-256-GCM. A salt and IV are generated and prepended to the data.
3.  **Segmentation**: The audio is divided into small segments.
4.  **Echo Injection**: For each bit of the secret data:
    *   If the bit is `0`, an echo with delay $d_0$ (100 samples) is added.
    *   If the bit is `1`, an echo with delay $d_1$ (150 samples) is added.
    *   The amplitude (loudness) of the echo is controlled by the user.
5.  **Mixing**: The echo is mixed with the original signal.
6.  **Output**: The resulting audio is saved as a new `.wav` file.

### Decoding (Recovery) Process
1.  **Analysis**: The program reads the stego audio file.
2.  **Cepstrum Analysis**: For each segment, the program calculates the **Cepstrum** (Inverse Fourier Transform of the log magnitude spectrum). This mathematical transform is excellent at detecting echoes.
3.  **Peak Detection**: It looks for peaks at $d_0$ and $d_1$ in the cepstrum.
    *   Peak at $d_0$ > Peak at $d_1$ $\rightarrow$ Bit is `0`.
    *   Peak at $d_1$ > Peak at $d_0$ $\rightarrow$ Bit is `1`.
4.  **Reconstruction**: The bits are reassembled into bytes.
5.  **Decryption (Optional)**: If encrypted, the user's passphrase is used to decrypt the data.
6.  **Output**: The original secret file is saved to disk.

## User Guide

### 1. Configuration Tab
*   **Select Cover Audio**: Choose a `.wav` file to use as the container.
*   **Select File to Hide**: Choose the secret file you want to hide.
*   **Output Filename**: Name the resulting file (e.g., `secret_audio.wav`).
*   **Encryption**: Toggle to enable AES-256 encryption and set a passphrase.
*   **Echo Amplitude**: Adjust the strength of the echo.
    *   *Tip*: Higher amplitude (e.g., 75%) makes the data easier to recover but might introduce slight audible distortion. Lower amplitude is stealthier but more prone to errors.
*   **HIDE DATA**: Click to process and save the file.

### 2. Visualization Tab
*   View the **Input Audio** waveform.
*   View the **Output Audio** waveform.
*   **Comparison (Stem)**: A detailed zoom-in showing the difference between original and output samples.

### 3. Decode & Recover Tab
*   **Select Stego Audio**: Choose the file containing the hidden message.
*   **Passphrase**: Enter the password if the file was encrypted.
*   **Verification**: Select the original secret file (if you have it) to compare against the recovered data.
*   **Recovery Options**: Choose a name for the saved file.
*   **RECOVER DATA**: Extract and save the hidden file.
*   **Preview**: See the first 100 characters of the recovered text to verify success.

## Future Improvements

While fully functional, this application could be enhanced with:

1.  **Error Correction Codes (ECC)**: Implementing Reed-Solomon or Hamming codes would allow the program to correct bit errors automatically, making it robust even at very low echo amplitudes.
2.  **Adaptive Amplitude**: Automatically adjusting the echo amplitude based on the loudness of the host signal (masking) to improve imperceptibility.
3.  **Multiple Echo Kernels**: Using more complex echo patterns (positive and negative delays) to increase difficulty of detection by third parties.
4.  **Cross-Platform Audio**: Replacing the macOS-specific `afplay` with a universal library like `pygame` or `sounddevice` for Windows/Linux support.
5.  **Support for Compressed Audio**: Adding logic to handle MP3/AAC files (though this is difficult as compression often destroys steganographic data).

import customtkinter as ctk
from tkinter import filedialog, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import os
import threading
import subprocess
import numpy as np
from scipy.io import wavfile

from stego import EchoStego
from crypto import AESCipher

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("dark-blue") # We will customize colors manually

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Echo Stego")
        self.geometry("1100x800")
        
        # Custom Colors
        self.color_bg = "#F0F0F0"
        self.color_accent = "#FF8C00" # Orange
        self.color_text = "#000000"
        self.color_secondary = "#D3D3D3"
        
        # Fonts
        self.font_main = ("Arial", 12)
        self.font_bold = ("Arial", 12, "bold")
        self.font_header = ("Arial", 20, "bold")

        self.configure(fg_color=self.color_bg)

        # Data
        self.cover_path = None
        self.secret_path = None
        self.stego_path = None
        self.stego_logic = EchoStego()
        self.stego_logic = EchoStego()
        self.crypto_logic = AESCipher()
        self.current_process = None

        # Layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.tab_view = ctk.CTkTabview(self, fg_color=self.color_bg)
        self.tab_view.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        
        self.tab_config = self.tab_view.add(" Configuration ")
        self.tab_viz = self.tab_view.add(" Visualization ")
        self.tab_decode = self.tab_view.add(" Decode & Recover ")
        
        self.setup_config_tab()
        self.setup_viz_tab()
        self.setup_decode_tab()

    def add_footer_buttons(self, parent):
        frame_footer = ctk.CTkFrame(parent, fg_color="transparent")
        frame_footer.pack(pady=20, padx=20, fill="x", side="bottom")

        btn_reset = ctk.CTkButton(frame_footer, text="RESET APP", command=self.reset_app, fg_color="black", text_color="white", font=self.font_bold, hover_color="#333333", width=120, height=40, border_width=2, border_color="#333333")
        btn_reset.pack(side="left")

        btn_exit = ctk.CTkButton(frame_footer, text="EXIT", command=self.exit_app, fg_color="#333333", text_color="white", font=self.font_bold, hover_color="#000000", width=120, height=40, border_width=2, border_color="black")
        btn_exit.pack(side="right")

    def setup_config_tab(self):
        # Scrollable Container
        self.scroll_config = ctk.CTkScrollableFrame(self.tab_config, fg_color="transparent")
        self.scroll_config.pack(fill="both", expand=True)
        
        # Main Content Frame
        frame_controls = ctk.CTkFrame(self.scroll_config, fg_color="white", corner_radius=10)
        frame_controls.pack(pady=20, padx=20, fill="both", expand=True)
        
        ctk.CTkLabel(frame_controls, text="Configuration", font=self.font_header, text_color=self.color_text).pack(pady=15)

        # Audio Input
        self.btn_audio = ctk.CTkButton(frame_controls, text="Select Cover Audio (.wav)", command=self.select_audio, fg_color=self.color_accent, text_color="black", hover_color="#e07b00", font=self.font_bold, height=40, border_width=2, border_color="#B86500")
        self.btn_audio.pack(pady=10, padx=20, fill="x")
        
        frame_audio_info = ctk.CTkFrame(frame_controls, fg_color="transparent")
        frame_audio_info.pack(pady=0, padx=20, fill="x")
        
        self.lbl_audio = ctk.CTkLabel(frame_audio_info, text="No file selected", text_color="gray", font=self.font_main)
        self.lbl_audio.pack(side="left", fill="x", expand=True)
        
        self.btn_play_input = ctk.CTkButton(frame_audio_info, text="▶", width=30, command=lambda: self.play_audio(self.cover_path), fg_color="black", text_color="white", font=self.font_bold, border_width=2, border_color="#333333")
        self.btn_play_input.pack(side="right", padx=(5,0))
        
        self.btn_stop_input = ctk.CTkButton(frame_audio_info, text="■", width=30, command=self.stop_audio, fg_color="#8B0000", text_color="white", font=self.font_bold, hover_color="#550000", border_width=2, border_color="#550000")
        self.btn_stop_input.pack(side="right", padx=(10,0))

        # Secret File
        self.btn_secret = ctk.CTkButton(frame_controls, text="Select File to Hide", command=self.select_secret, fg_color=self.color_accent, text_color="black", hover_color="#e07b00", font=self.font_bold, height=40, border_width=2, border_color="#B86500")
        self.btn_secret.pack(pady=10, padx=20, fill="x")
        self.lbl_secret = ctk.CTkLabel(frame_controls, text="No file selected", text_color="gray", font=self.font_main)
        self.lbl_secret.pack(pady=0)

        # Output Name
        ctk.CTkLabel(frame_controls, text="Output Filename:", text_color=self.color_text, font=self.font_main).pack(pady=(15,0), anchor="w", padx=20)
        self.entry_output = ctk.CTkEntry(frame_controls, placeholder_text="output.wav", font=self.font_main, height=35)
        self.entry_output.pack(pady=5, padx=20, fill="x")

        # Encryption
        self.var_encrypt = ctk.BooleanVar()
        self.switch_encrypt = ctk.CTkSwitch(frame_controls, text="Enable Encryption", variable=self.var_encrypt, command=self.toggle_password, progress_color=self.color_accent, text_color=self.color_text, font=self.font_main)
        self.switch_encrypt.pack(pady=15, padx=20, anchor="w")
        
        self.entry_pass = ctk.CTkEntry(frame_controls, placeholder_text="Passphrase", show="*", font=self.font_main, height=35)
        # Initially hidden/disabled logic handled by toggle

        # Amplitude
        frame_amp = ctk.CTkFrame(frame_controls, fg_color="transparent")
        frame_amp.pack(pady=(15,0), padx=20, fill="x")
        
        ctk.CTkLabel(frame_amp, text="Echo Amplitude (%)", text_color=self.color_text, font=self.font_main).pack(side="left")
        self.lbl_amp_val = ctk.CTkLabel(frame_amp, text="75%", text_color=self.color_accent, font=self.font_bold)
        self.lbl_amp_val.pack(side="right")
        
        self.slider_amp = ctk.CTkSlider(frame_controls, from_=0, to=100, number_of_steps=100, button_color=self.color_accent, progress_color=self.color_accent, command=self.update_amp_label)
        self.slider_amp.set(75)
        self.slider_amp.pack(pady=5, padx=20, fill="x")

        # Action
        self.btn_hide = ctk.CTkButton(frame_controls, text="HIDE DATA", command=self.run_hide, fg_color="black", text_color="white", height=50, font=self.font_bold, border_width=2, border_color="#333333")
        self.btn_hide.pack(pady=30, padx=20, fill="x")
        
        frame_output_play = ctk.CTkFrame(frame_controls, fg_color="transparent")
        frame_output_play.pack(pady=(0, 20), padx=20, fill="x")
        
        ctk.CTkLabel(frame_output_play, text="Preview Output:", text_color=self.color_text, font=self.font_main).pack(side="left")
        
        self.btn_stop_output = ctk.CTkButton(frame_output_play, text="■", width=30, command=self.stop_audio, fg_color="#8B0000", text_color="white", font=self.font_bold, hover_color="#550000", border_width=2, border_color="#550000")
        self.btn_stop_output.pack(side="right", padx=(5,0))

        self.btn_play_output = ctk.CTkButton(frame_output_play, text="▶", width=30, command=lambda: self.play_audio(self.get_output_path()), fg_color="black", text_color="white", font=self.font_bold, border_width=2, border_color="#333333")
        self.btn_play_output.pack(side="right", padx=(5,0))
        
        self.add_footer_buttons(frame_controls)

    def setup_viz_tab(self):
        # Scrollable Container
        self.scroll_viz = ctk.CTkScrollableFrame(self.tab_viz, fg_color="transparent")
        self.scroll_viz.pack(fill="both", expand=True)

        frame_plots = ctk.CTkFrame(self.scroll_viz, fg_color="white", corner_radius=10)
        frame_plots.pack(pady=20, padx=20, fill="both", expand=True)
        
        # Reduced figsize to fit better
        self.fig, (self.ax1, self.ax2, self.ax3) = plt.subplots(3, 1, figsize=(6, 8))
        self.fig.patch.set_facecolor('white')
        self.canvas = FigureCanvasTkAgg(self.fig, master=frame_plots)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        
        # Initial empty plots with small fonts
        self.ax1.set_title("Input Audio", fontsize=8)
        self.ax1.tick_params(axis='both', which='major', labelsize=6)
        self.ax2.set_title("Output Audio", fontsize=8)
        self.ax2.tick_params(axis='both', which='major', labelsize=6)
        self.ax3.set_title("Comparison (Stem)", fontsize=8)
        self.ax3.tick_params(axis='both', which='major', labelsize=6)
        self.fig.tight_layout()
        
        self.add_footer_buttons(frame_plots)

    def setup_decode_tab(self):
        # Scrollable Container
        self.scroll_decode = ctk.CTkScrollableFrame(self.tab_decode, fg_color="transparent")
        self.scroll_decode.pack(fill="both", expand=True)

        # Main Content Frame
        frame_content = ctk.CTkFrame(self.scroll_decode, fg_color="white", corner_radius=10)
        frame_content.pack(pady=20, padx=20, fill="both", expand=True)

        # --- Section: Input ---
        lbl_input = ctk.CTkLabel(frame_content, text="1. Input Selection", font=self.font_header, text_color=self.color_accent, anchor="w")
        lbl_input.pack(pady=(20, 10), padx=20, fill="x")

        frame_input = ctk.CTkFrame(frame_content, fg_color="#F8F8F8", corner_radius=6)
        frame_input.pack(pady=0, padx=20, fill="x")

        # Row: Select Button | Play Controls | Filename
        frame_file_row = ctk.CTkFrame(frame_input, fg_color="transparent")
        frame_file_row.pack(pady=10, padx=10, fill="x")

        self.btn_stego = ctk.CTkButton(frame_file_row, text="Select Stego Audio", command=self.select_stego, fg_color=self.color_accent, text_color="black", hover_color="#e07b00", font=self.font_bold, width=150, border_width=2, border_color="#B86500")
        self.btn_stego.pack(side="left")

        self.btn_play_stego = ctk.CTkButton(frame_file_row, text="▶", width=30, command=lambda: self.play_audio(self.stego_path), fg_color="black", text_color="white", font=self.font_bold, border_width=2, border_color="#333333")
        self.btn_play_stego.pack(side="left", padx=(10, 0))
        
        self.btn_stop_stego = ctk.CTkButton(frame_file_row, text="■", width=30, command=self.stop_audio, fg_color="#8B0000", text_color="white", font=self.font_bold, hover_color="#550000", border_width=2, border_color="#550000")
        self.btn_stop_stego.pack(side="left", padx=(5, 0))

        self.lbl_stego = ctk.CTkLabel(frame_file_row, text="No file selected", text_color="gray", font=self.font_main, anchor="w")
        self.lbl_stego.pack(side="left", padx=15, fill="x", expand=True)

        # Passphrase
        self.entry_pass_decode = ctk.CTkEntry(frame_input, placeholder_text="Enter Passphrase (if encrypted)", show="*", font=self.font_main, height=35)
        self.entry_pass_decode.pack(pady=(0, 10), padx=10, fill="x")

        # --- Section: Verification ---
        lbl_verify = ctk.CTkLabel(frame_content, text="2. Verification (Optional)", font=self.font_header, text_color=self.color_accent, anchor="w")
        lbl_verify.pack(pady=(20, 10), padx=20, fill="x")
        
        frame_verify = ctk.CTkFrame(frame_content, fg_color="#F8F8F8", corner_radius=6)
        frame_verify.pack(pady=0, padx=20, fill="x")

        self.btn_original_cmp = ctk.CTkButton(frame_verify, text="Select Original Hidden File to Compare", command=self.select_original_cmp, fg_color="#555555", text_color="white", hover_color="#333333", font=self.font_main, height=30, border_width=2, border_color="#222222")
        self.btn_original_cmp.pack(pady=10, padx=10, fill="x")
        
        self.lbl_original_cmp = ctk.CTkLabel(frame_verify, text="No comparison file selected", text_color="gray", font=self.font_main)
        self.lbl_original_cmp.pack(pady=(0, 10))

        # --- Section: Recovery Options ---
        lbl_opts = ctk.CTkLabel(frame_content, text="3. Recovery Options", font=self.font_header, text_color=self.color_accent, anchor="w")
        lbl_opts.pack(pady=(20, 10), padx=20, fill="x")

        frame_opts = ctk.CTkFrame(frame_content, fg_color="#F8F8F8", corner_radius=6)
        frame_opts.pack(pady=0, padx=20, fill="x")

        ctk.CTkLabel(frame_opts, text="Save As (Optional):", text_color=self.color_text, font=self.font_main).pack(side="left", padx=10, pady=10)
        self.entry_recover_name = ctk.CTkEntry(frame_opts, placeholder_text="recovered_file.txt", font=self.font_main, height=35)
        self.entry_recover_name.pack(side="left", padx=10, pady=10, fill="x", expand=True)

        self.btn_recover = ctk.CTkButton(frame_opts, text="RECOVER DATA", command=self.run_recover, fg_color="black", text_color="white", height=40, font=self.font_bold, width=150, border_width=2, border_color="#333333")
        self.btn_recover.pack(side="right", padx=10, pady=10)

        # Comparison Result Frame
        self.frame_comparison = ctk.CTkFrame(frame_content, fg_color="#E0E0E0", corner_radius=5)
        self.frame_comparison.pack(pady=20, padx=20, fill="x")
        
        self.lbl_cmp_orig = ctk.CTkLabel(self.frame_comparison, text="Original (First 100 Characters): -", text_color="#333333", font=("Courier New", 14), anchor="w")
        self.lbl_cmp_orig.pack(pady=5, padx=10, fill="x")
        
        self.lbl_cmp_rec = ctk.CTkLabel(self.frame_comparison, text="Recovered (First 100 Characters): -", text_color="#333333", font=("Courier New", 14), anchor="w")
        self.lbl_cmp_rec.pack(pady=5, padx=10, fill="x")

        self.add_footer_buttons(frame_content)

    def reset_app(self):
        # Stop audio
        self.stop_audio()
        
        # Clear Data
        self.cover_path = None
        self.secret_path = None
        self.stego_path = None
        self.original_cmp_path = None
        
        # Reset Labels
        self.lbl_audio.configure(text="No file selected")
        self.lbl_secret.configure(text="No file selected")
        self.lbl_stego.configure(text="No file selected")
        self.lbl_original_cmp.configure(text="No comparison file selected")
        self.lbl_cmp_orig.configure(text="Original (First 100 Characters): -")
        self.lbl_cmp_rec.configure(text="Recovered (First 100 Characters): -")
        self.lbl_amp_val.configure(text="75%")
        
        # Reset Entries
        self.entry_output.delete(0, 'end')
        self.entry_pass.delete(0, 'end')
        self.entry_pass_decode.delete(0, 'end')
        self.entry_recover_name.delete(0, 'end')
        
        # Reset Slider/Switch
        self.slider_amp.set(75)
        self.var_encrypt.set(False)
        self.toggle_password()
        
        # Clear Plots
        self.ax1.clear()
        self.ax2.clear()
        self.ax3.clear()
        self.ax1.set_title("Input Audio", fontsize=8)
        self.ax2.set_title("Output Audio", fontsize=8)
        self.ax3.set_title("Comparison (Stem)", fontsize=8)
        self.canvas.draw()
        
        messagebox.showinfo("Reset", "Application has been reset.")

    def exit_app(self):
        self.stop_audio()
        self.destroy()

    def play_audio(self, path):
        if not path or not os.path.exists(path):
            messagebox.showwarning("Warning", "File not found or not selected.")
            return
        
        self.stop_audio() # Stop any current playback first
        
        try:
            # macOS specific
            self.current_process = subprocess.Popen(['afplay', path])
        except Exception as e:
            messagebox.showerror("Error", f"Could not play audio: {e}")

    def stop_audio(self):
        if self.current_process:
            try:
                self.current_process.terminate()
                self.current_process = None
            except Exception as e:
                print(f"Error stopping audio: {e}")

    def get_output_path(self):
        if not self.cover_path: return None
        output_name = self.entry_output.get()
        if not output_name: output_name = "output.wav"
        if not output_name.endswith(".wav"): output_name += ".wav"
        return os.path.join(os.path.dirname(self.cover_path), output_name)

    def select_original_cmp(self):
        path = filedialog.askopenfilename()
        if path:
            self.original_cmp_path = path
            self.lbl_original_cmp.configure(text=os.path.basename(path))

    def update_amp_label(self, value):
        self.lbl_amp_val.configure(text=f"{int(value)}%")

    def toggle_password(self):
        if self.var_encrypt.get():
            self.entry_pass.pack(pady=5, padx=20, fill="x", after=self.switch_encrypt)
        else:
            self.entry_pass.pack_forget()

    def select_audio(self):
        path = filedialog.askopenfilename(filetypes=[("WAV files", "*.wav")])
        if path:
            self.cover_path = path
            self.lbl_audio.configure(text=os.path.basename(path))
            self.plot_input()

    def select_secret(self):
        path = filedialog.askopenfilename()
        if path:
            self.secret_path = path
            self.lbl_secret.configure(text=os.path.basename(path))

    def select_stego(self):
        path = filedialog.askopenfilename(filetypes=[("WAV files", "*.wav")])
        if path:
            self.stego_path = path
            self.lbl_stego.configure(text=os.path.basename(path))

    def plot_input(self):
        if not self.cover_path: return
        rate, data = wavfile.read(self.cover_path)
        if len(data.shape) > 1: data = data[:,0] # Mono
        
        self.ax1.clear()
        self.ax1.plot(data, color='gray', alpha=0.7)
        self.ax1.set_title("Input Audio", fontsize=8)
        self.ax1.tick_params(axis='both', which='major', labelsize=6)
        self.ax1.set_facecolor('white')
        self.canvas.draw()

    def run_hide(self):
        if not self.cover_path or not self.secret_path:
            messagebox.showerror("Error", "Please select both audio and secret files.")
            return

        output_name = self.entry_output.get()
        if not output_name: output_name = "output.wav"
        if not output_name.endswith(".wav"): output_name += ".wav"
        
        output_path = os.path.join(os.path.dirname(self.cover_path), output_name)
        
        amp = self.slider_amp.get() / 100.0
        passphrase = self.entry_pass.get()
        
        try:
            with open(self.secret_path, 'rb') as f:
                data = f.read()
            
            if self.var_encrypt.get():
                if not passphrase:
                    messagebox.showerror("Error", "Passphrase required for encryption.")
                    return
                data = self.crypto_logic.encrypt(data, passphrase)
                # Prepend a magic byte or flag to indicate encryption if needed, 
                # but for now user must know to decrypt.
            
            self.stego_logic.hide_data(self.cover_path, data, output_path, echo_amplitude=amp)
            
            self.plot_output(output_path)
            messagebox.showinfo("Success", f"File hidden successfully!\nSaved to: {output_path}")
            
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def plot_output(self, output_path):
        rate_in, data_in = wavfile.read(self.cover_path)
        rate_out, data_out = wavfile.read(output_path)
        
        if len(data_in.shape) > 1: data_in = data_in[:,0]
        if len(data_out.shape) > 1: data_out = data_out[:,0]
        
        # Limit points for performance if too large
        limit = 100000
        if len(data_in) > limit:
            step = len(data_in) // limit
            data_in = data_in[::step]
            data_out = data_out[::step]

        self.ax2.clear()
        self.ax2.plot(data_out, color=self.color_accent, alpha=0.7)
        self.ax2.set_title("Output Audio", fontsize=8)
        self.ax2.tick_params(axis='both', which='major', labelsize=6)
        
        self.ax3.clear()
        # Stem plot of a small section to show difference
        # Just taking first 100 samples for clarity in stem
        subset_size = 50
        self.ax3.stem(range(subset_size), data_in[:subset_size], linefmt='gray', markerfmt='ko', label='Input')
        self.ax3.stem(range(subset_size), data_out[:subset_size], linefmt=self.color_accent, markerfmt='ro', label='Output')
        self.ax3.legend(fontsize=6)
        self.ax3.set_title("Comparison (First 50 Samples)", fontsize=8)
        self.ax3.tick_params(axis='both', which='major', labelsize=6)
        
        self.canvas.draw()

    def run_recover(self):
        if not self.stego_path:
            messagebox.showerror("Error", "Please select a stego file.")
            return
            
        passphrase = self.entry_pass_decode.get()
        
        try:
            data = self.stego_logic.extract_data(self.stego_path)
            
            if passphrase:
                try:
                    data = self.crypto_logic.decrypt(data, passphrase)
                except Exception:
                    messagebox.showerror("Error", "Decryption failed.\n\nPossible causes:\n1. Wrong passphrase.\n2. Data corruption (Try increasing Echo Amplitude during encoding).")
                    return

            initial_name = self.entry_recover_name.get()
            
            save_path = filedialog.asksaveasfilename(title="Save Recovered File", initialfile=initial_name)
            if save_path:
                with open(save_path, 'wb') as f:
                    f.write(data)
                
                # Update comparison preview
                try:
                    rec_text = data.decode('utf-8', errors='replace')
                    preview_rec = rec_text[:100].replace('\n', ' ')
                    self.lbl_cmp_rec.configure(text=f"Recovered (First 100 Characters): {preview_rec}")
                except:
                    self.lbl_cmp_rec.configure(text="Recovered (First 100 Characters): [Binary Data]")

                if self.original_cmp_path:
                    try:
                        with open(self.original_cmp_path, 'rb') as f:
                            orig_data = f.read()
                        orig_text = orig_data.decode('utf-8', errors='replace')
                        preview_orig = orig_text[:100].replace('\n', ' ')
                        self.lbl_cmp_orig.configure(text=f"Original (First 100 Characters): {preview_orig}")
                    except:
                        self.lbl_cmp_orig.configure(text="Original (First 100 Characters): [Binary Data]")
                else: 
                     self.lbl_cmp_orig.configure(text="Original (First 100 Characters): -")

                messagebox.showinfo("Success", "File recovered successfully!")
                
        except Exception as e:
            messagebox.showerror("Error", f"Recovery failed: {str(e)}")

if __name__ == "__main__":
    app = App()
    app.mainloop()

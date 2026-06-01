import os
import sys
import zipfile
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk

class InstallerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Document Preprocessor Installer")
        self.root.geometry("520x360")
        self.root.resizable(False, False)
        
        # Premium color palette (matching theme: deep slate surface and cyan accents)
        self.bg_color = "#0F172A"       # Deep Slate
        self.surface_color = "#1E293B"  # Light Slate
        self.accent_color = "#00F0FF"   # Neon Cyan
        self.text_primary = "#F8FAFC"   # Near White
        self.text_secondary = "#94A3B8" # Slate Gray
        
        # Configure window styles
        self.root.configure(bg=self.bg_color)
        
        # Custom styles for ttk widgets
        self.style = ttk.Style()
        self.style.theme_use('default')
        self.style.configure("TProgressbar", thickness=15, troughcolor=self.surface_color, color=self.accent_color)
        
        # Set default install path: User Local Programs (Standard Discord/VS Code style)
        local_appdata = os.environ.get("LOCALAPPDATA", os.path.expanduser("~\\AppData\\Local"))
        self.install_dir = os.path.join(local_appdata, "Programs", "AIDocumentPreprocessor")
        
        # State variables
        self.create_shortcut = tk.BooleanVar(value=True)
        self.launch_after = tk.BooleanVar(value=True)
        
        # Active frame container
        self.current_frame = None
        
        # Start at Welcome page
        self.show_welcome_page()

    def clear_current_frame(self):
        if self.current_frame:
            self.current_frame.destroy()

    def show_welcome_page(self):
        self.clear_current_frame()
        
        self.current_frame = tk.Frame(self.root, bg=self.bg_color, padx=30, pady=30)
        self.current_frame.pack(fill="both", expand=True)
        
        # Branded Header
        header = tk.Label(self.current_frame, text="AI Document Preprocessor", font=("Arial", 18, "bold"), fg=self.accent_color, bg=self.bg_color)
        header.pack(anchor="w", pady=(0, 10))
        
        subheader = tk.Label(self.current_frame, text="Release Setup Wizard", font=("Arial", 11), fg=self.text_secondary, bg=self.bg_color)
        subheader.pack(anchor="w", pady=(0, 25))
        
        # Welcome body
        welcome_text = (
            "This wizard will guide you through the local installation of "
            "AI Document Preprocessor on your computer.\n\n"
            "The application will be packaged with all required Python runtimes, "
            "MarkItDown parsers, and dependency engines bundled in. "
            "You do not need to install Python or any external packages to run this app.\n\n"
            "Click Next to continue."
        )
        body = tk.Label(self.current_frame, text=welcome_text, font=("Arial", 10), fg=self.text_primary, bg=self.bg_color, justify="left", wraplength=460)
        body.pack(anchor="w", fill="both", expand=True)
        
        # Navigation Buttons Frame
        btn_frame = tk.Frame(self.current_frame, bg=self.bg_color)
        btn_frame.pack(fill="x", side="bottom", pady=(10, 0))
        
        btn_cancel = tk.Button(btn_frame, text="Cancel", command=self.root.quit, font=("Arial", 10), bg=self.surface_color, fg=self.text_primary, bd=0, padx=15, pady=6, activebackground=self.surface_color, activeforeground=self.text_primary)
        btn_cancel.pack(side="right", padx=(10, 0))
        
        btn_next = tk.Button(btn_frame, text="Next >", command=self.show_location_page, font=("Arial", 10, "bold"), bg=self.accent_color, fg="#0F172A", bd=0, padx=15, pady=6, activebackground=self.accent_color, activeforeground="#0F172A")
        btn_next.pack(side="right")

    def show_location_page(self):
        self.clear_current_frame()
        
        self.current_frame = tk.Frame(self.root, bg=self.bg_color, padx=30, pady=30)
        self.current_frame.pack(fill="both", expand=True)
        
        # Header
        header = tk.Label(self.current_frame, text="Select Install Location", font=("Arial", 14, "bold"), fg=self.accent_color, bg=self.bg_color)
        header.pack(anchor="w", pady=(0, 10))
        
        desc = tk.Label(self.current_frame, text="Choose the directory where the preprocessor files will be installed:", font=("Arial", 10), fg=self.text_secondary, bg=self.bg_color)
        desc.pack(anchor="w", pady=(0, 20))
        
        # Path Entry & Browse Frame
        path_frame = tk.Frame(self.current_frame, bg=self.bg_color)
        path_frame.pack(fill="x", pady=(0, 20))
        
        self.entry_path = tk.Entry(path_frame, font=("Arial", 10), bg=self.surface_color, fg=self.text_primary, insertbackground=self.accent_color, bd=1, relief="solid")
        self.entry_path.insert(0, self.install_dir)
        self.entry_path.pack(side="left", fill="x", expand=True, padx=(0, 10), ipady=4)
        
        btn_browse = tk.Button(path_frame, text="Browse...", command=self.browse_directory, font=("Arial", 10), bg=self.surface_color, fg=self.text_primary, bd=0, padx=12, pady=4, activebackground=self.surface_color, activeforeground=self.text_primary)
        btn_browse.pack(side="right")
        
        # Options Frame
        opt_frame = tk.Frame(self.current_frame, bg=self.bg_color)
        opt_frame.pack(fill="x", pady=(0, 20))
        
        chk_shortcut = tk.Checkbutton(opt_frame, text="Create Desktop Shortcut", variable=self.create_shortcut, font=("Arial", 10), fg=self.text_primary, bg=self.bg_color, activebackground=self.bg_color, activeforeground=self.text_primary, selectcolor=self.surface_color)
        chk_shortcut.pack(anchor="w", pady=4)
        
        # Navigation Buttons Frame
        btn_frame = tk.Frame(self.current_frame, bg=self.bg_color)
        btn_frame.pack(fill="x", side="bottom", pady=(10, 0))
        
        btn_cancel = tk.Button(btn_frame, text="Cancel", command=self.root.quit, font=("Arial", 10), bg=self.surface_color, fg=self.text_primary, bd=0, padx=15, pady=6, activebackground=self.surface_color, activeforeground=self.text_primary)
        btn_cancel.pack(side="right", padx=(10, 0))
        
        btn_install = tk.Button(btn_frame, text="Install", command=self.start_installation, font=("Arial", 10, "bold"), bg=self.accent_color, fg="#0F172A", bd=0, padx=15, pady=6, activebackground=self.accent_color, activeforeground="#0F172A")
        btn_install.pack(side="right", padx=(10, 0))
        
        btn_back = tk.Button(btn_frame, text="< Back", command=self.show_welcome_page, font=("Arial", 10), bg=self.surface_color, fg=self.text_primary, bd=0, padx=15, pady=6, activebackground=self.surface_color, activeforeground=self.text_primary)
        btn_back.pack(side="right")

    def browse_directory(self):
        chosen = filedialog.askdirectory(initialdir=self.install_dir, title="Choose Installation Directory")
        if chosen:
            self.install_dir = os.path.normpath(chosen)
            self.entry_path.delete(0, tk.END)
            self.entry_path.insert(0, self.install_dir)

    def start_installation(self):
        # Update path from entry
        self.install_dir = os.path.normpath(self.entry_path.get().strip())
        if not self.install_dir:
            messagebox.showerror("Error", "Please specify a valid installation directory.")
            return
            
        self.clear_current_frame()
        
        self.current_frame = tk.Frame(self.root, bg=self.bg_color, padx=30, pady=30)
        self.current_frame.pack(fill="both", expand=True)
        
        # Header
        header = tk.Label(self.current_frame, text="Installing...", font=("Arial", 14, "bold"), fg=self.accent_color, bg=self.bg_color)
        header.pack(anchor="w", pady=(0, 10))
        
        self.lbl_status = tk.Label(self.current_frame, text="Extracting archive resources...", font=("Arial", 10), fg=self.text_secondary, bg=self.bg_color)
        self.lbl_status.pack(anchor="w", pady=(0, 20))
        
        # Progressbar
        self.progress = ttk.Progressbar(self.current_frame, orient="horizontal", mode="determinate", style="TProgressbar")
        self.progress.pack(fill="x", pady=(0, 20))
        
        # Start installation thread
        threading.Thread(target=self.run_install_thread, daemon=True).start()

    def run_install_thread(self):
        try:
            # Create target folder
            os.makedirs(self.install_dir, exist_ok=True)
            
            # Locate zipped application files
            # PyInstaller unpacks data files to sys._MEIPASS
            base_dir = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
            zip_path = os.path.join(base_dir, "app.zip")
            
            if not os.path.exists(zip_path):
                # Fallback if running outside PyInstaller
                zip_path = "app.zip"
                
            if not os.path.exists(zip_path):
                raise FileNotFoundError("Installation package archive 'app.zip' not found.")
                
            # Extract zip contents
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                total_files = len(zip_ref.namelist())
                extracted_count = 0
                
                for file_info in zip_ref.infolist():
                    zip_ref.extract(file_info, self.install_dir)
                    extracted_count += 1
                    
                    # Update progress UI
                    pct = int((extracted_count / total_files) * 100)
                    self.lbl_status.configure(text=f"Extracting: {file_info.filename}")
                    self.progress['value'] = pct
                    self.root.update_idletasks()
                    
            # Create Desktop shortcut if requested
            if self.create_shortcut.get():
                self.lbl_status.configure(text="Creating desktop shortcut...")
                self.create_windows_shortcut()
                
            self.lbl_status.configure(text="Installation completed successfully!")
            self.progress['value'] = 100
            
            # Transition to Completed page
            self.root.after(1000, self.show_complete_page)
            
        except Exception as e:
            messagebox.showerror("Installation Failed", f"An error occurred during installation:\n{str(e)}")
            self.root.after(100, self.show_location_page)

    def create_windows_shortcut(self):
        try:
            import subprocess
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            shortcut_path = os.path.join(desktop, "AI Document Preprocessor.lnk")
            target_exe = os.path.join(self.install_dir, "AI-Document-Preprocessor.exe")
            
            # PowerShell script to create native Windows shortcut
            ps_script = (
                f'$WshShell = New-Object -ComObject WScript.Shell; '
                f'$Shortcut = $WshShell.CreateShortcut("{shortcut_path}"); '
                f'$Shortcut.TargetPath = "{target_exe}"; '
                f'$Shortcut.WorkingDirectory = "{self.install_dir}"; '
                f'$Shortcut.Save()'
            )
            
            # Run PowerShell silently
            subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_script],
                capture_output=True,
                creationflags=0x08000000  # CREATE_NO_WINDOW
            )
        except Exception as e:
            print(f"Failed to create desktop shortcut: {str(e)}")

    def show_complete_page(self):
        self.clear_current_frame()
        
        self.current_frame = tk.Frame(self.root, bg=self.bg_color, padx=30, pady=30)
        self.current_frame.pack(fill="both", expand=True)
        
        # Header
        header = tk.Label(self.current_frame, text="Setup Completed!", font=("Arial", 16, "bold"), fg=self.accent_color, bg=self.bg_color)
        header.pack(anchor="w", pady=(0, 10))
        
        desc = tk.Label(self.current_frame, text="AI Document Preprocessor has been successfully installed on your computer.", font=("Arial", 10), fg=self.text_primary, bg=self.bg_color)
        desc.pack(anchor="w", pady=(0, 20))
        
        # Options Frame
        opt_frame = tk.Frame(self.current_frame, bg=self.bg_color)
        opt_frame.pack(fill="x", pady=(0, 30))
        
        chk_launch = tk.Checkbutton(opt_frame, text="Launch AI Document Preprocessor now", variable=self.launch_after, font=("Arial", 10), fg=self.accent_color, bg=self.bg_color, activebackground=self.bg_color, activeforeground=self.accent_color, selectcolor=self.surface_color)
        chk_launch.pack(anchor="w", pady=4)
        
        # Finish button Frame
        btn_frame = tk.Frame(self.current_frame, bg=self.bg_color)
        btn_frame.pack(fill="x", side="bottom", pady=(10, 0))
        
        btn_finish = tk.Button(btn_frame, text="Finish", command=self.finish_installation, font=("Arial", 10, "bold"), bg=self.accent_color, fg="#0F172A", bd=0, padx=25, pady=8, activebackground=self.accent_color, activeforeground="#0F172A")
        btn_finish.pack(side="right")

    def finish_installation(self):
        if self.launch_after.get():
            try:
                import subprocess
                target_exe = os.path.join(self.install_dir, "AI-Document-Preprocessor.exe")
                subprocess.Popen([target_exe], cwd=self.install_dir)
            except Exception as e:
                print(f"Failed to launch app: {str(e)}")
        self.root.quit()

if __name__ == "__main__":
    root = tk.Tk()
    app = InstallerApp(root)
    root.mainloop()

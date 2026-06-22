"""
QR Master - Complete QR Code Generator & Scanner Application
Main GUI application with Tkinter
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import tkinter.font as tkFont
from PIL import Image, ImageTk, ImageDraw # type: ignore
import io
import os
import subprocess
import threading
import webbrowser
from datetime import datetime

from database import DatabaseManager
from qr_generator import QRCodeGenerator
from qr_scanner import QRCodeScanner


class QRMasterApp:
    """Main application class for QR Master."""
    
    # Color scheme - Modern Dark Theme
    PRIMARY_BG = "#1e1e2e"      # Dark background
    SECONDARY_BG = "#2d2d44"    # Secondary background
    ACCENT_COLOR = "#00d4ff"    # Cyan accent
    TEXT_COLOR = "#ffffff"      # White text
    TEXT_SECONDARY = "#b0b0b0"  # Secondary text
    SUCCESS_COLOR = "#00ff7f"   # Green
    WARNING_COLOR = "#ff6b6b"   # Red
    
    def __init__(self, root):
        """Initialize QR Master application."""
        self.root = root
        self.root.title("QR Master - QR Code Generator & Scanner")
        self.root.geometry("1200x700")
        self.root.configure(bg=self.PRIMARY_BG)
        
        # Initialize components
        self.db_manager = DatabaseManager()
        self.qr_generator = QRCodeGenerator()
        self.qr_scanner = QRCodeScanner()
        
        # Current page reference
        self.current_page = None
        self.current_frame = None
        
        # Setup UI
        self._setup_styles()
        self._create_main_layout()
        self._load_page('dashboard')
        
        # Set window icon
        self.root.resizable(True, True)
    
    def _setup_styles(self):
        """Setup ttk styles for modern appearance."""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        style.configure('TFrame', background=self.PRIMARY_BG, foreground=self.TEXT_COLOR)
        style.configure('TLabel', background=self.PRIMARY_BG, foreground=self.TEXT_COLOR)
        style.configure('TButton', background=self.SECONDARY_BG, foreground=self.TEXT_COLOR)
        style.map('TButton',
                 background=[('active', self.ACCENT_COLOR)],
                 foreground=[('active', self.PRIMARY_BG)])
    
    def _create_main_layout(self):
        """Create the main layout with sidebar and content area."""
        # Main container
        main_container = tk.Frame(self.root, bg=self.PRIMARY_BG)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Sidebar
        self._create_sidebar(main_container)
        
        # Content area
        content_container = tk.Frame(main_container, bg=self.PRIMARY_BG)
        content_container.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.content_frame = content_container
    
    def _create_sidebar(self, parent):
        """Create the sidebar with navigation buttons."""
        sidebar = tk.Frame(parent, bg=self.SECONDARY_BG, width=200)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)
        
        # Title
        title_font = tkFont.Font(family="Helvetica", size=14, weight="bold")
        title_label = tk.Label(
            sidebar,
            text="QR Master",
            font=title_font,
            bg=self.SECONDARY_BG,
            fg=self.ACCENT_COLOR,
            pady=20
        )
        title_label.pack(fill=tk.X)
        
        # Separator
        separator = tk.Frame(sidebar, bg=self.ACCENT_COLOR, height=2)
        separator.pack(fill=tk.X, padx=10)
        
        # Navigation buttons
        nav_font = tkFont.Font(family="Helvetica", size=10)
        
        nav_items = [
            ("📊 Dashboard", "dashboard"),
            ("🔧 Generate", "generate"),
            ("📱 Scan", "scan"),
            ("📋 History", "history"),
            ("ℹ️ About", "about"),
        ]
        
        self.nav_buttons = {}
        
        for label, page_name in nav_items:
            btn = tk.Button(
                sidebar,
                text=label,
                font=nav_font,
                bg=self.SECONDARY_BG,
                fg=self.TEXT_COLOR,
                border=0,
                cursor="hand2",
                padx=20,
                pady=15,
                command=lambda p=page_name: self._load_page(p)
            )
            btn.pack(fill=tk.X)
            self.nav_buttons[page_name] = btn
            
            # Hover effect
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=self.ACCENT_COLOR, fg=self.PRIMARY_BG))
            btn.bind("<Leave>", lambda e, b=btn, p=page_name: self._update_nav_colors(b, p))
        
        # Spacer
        spacer = tk.Frame(sidebar, bg=self.SECONDARY_BG)
        spacer.pack(fill=tk.BOTH, expand=True)
        
        # Footer
        footer = tk.Frame(sidebar, bg=self.SECONDARY_BG)
        footer.pack(fill=tk.X)
        
        footer_label = tk.Label(
            footer,
            text="v1.0.0",
            font=("Helvetica", 8),
            bg=self.SECONDARY_BG,
            fg=self.TEXT_SECONDARY,
            pady=10
        )
        footer_label.pack()
    
    def _update_nav_colors(self, btn, page_name):
        """Update navigation button colors based on active page."""
        if self.current_page == page_name:
            btn.config(bg=self.ACCENT_COLOR, fg=self.PRIMARY_BG)
        else:
            btn.config(bg=self.SECONDARY_BG, fg=self.TEXT_COLOR)
    
    def _load_page(self, page_name):
        """Load and display a specific page."""
        # Clear current content
        if self.current_frame:
            self.current_frame.destroy()
        
        # Update navigation
        self.current_page = page_name
        for name, btn in self.nav_buttons.items():
            if name == page_name:
                btn.config(bg=self.ACCENT_COLOR, fg=self.PRIMARY_BG)
            else:
                btn.config(bg=self.SECONDARY_BG, fg=self.TEXT_COLOR)
        
        # Create new page
        self.current_frame = tk.Frame(self.content_frame, bg=self.PRIMARY_BG)
        self.current_frame.pack(fill=tk.BOTH, expand=True)
        
        if page_name == "dashboard":
            self._create_dashboard_page()
        elif page_name == "generate":
            self._create_generator_page()
        elif page_name == "scan":
            self._create_scanner_page()
        elif page_name == "history":
            self._create_history_page()
        elif page_name == "about":
            self._create_about_page()
    
    def _create_dashboard_page(self):
        """Create the dashboard page."""
        # Header
        header = tk.Frame(self.current_frame, bg=self.SECONDARY_BG)
        header.pack(fill=tk.X, padx=20, pady=20)
        
        title_font = tkFont.Font(family="Helvetica", size=24, weight="bold")
        title_label = tk.Label(
            header,
            text="Dashboard",
            font=title_font,
            bg=self.SECONDARY_BG,
            fg=self.ACCENT_COLOR
        )
        title_label.pack(side=tk.LEFT)
        
        # Get statistics
        stats = self.db_manager.get_statistics()
        
        # Stats container
        stats_container = tk.Frame(self.current_frame, bg=self.PRIMARY_BG)
        stats_container.pack(fill=tk.X, padx=20, pady=20)
        
        # Stat cards
        self._create_stat_card(stats_container, "Generated QR Codes", 
                              str(stats['total_generated']), self.ACCENT_COLOR)
        self._create_stat_card(stats_container, "Scanned QR Codes", 
                              str(stats['total_scanned']), self.SUCCESS_COLOR)
        self._create_stat_card(stats_container, "Total Activities", 
                              str(stats['total_generated'] + stats['total_scanned']), "#ff9800")
        
        # Recent Activities
        activities_frame = tk.Frame(self.current_frame, bg=self.SECONDARY_BG)
        activities_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        activities_title = tk.Label(
            activities_frame,
            text="Recent Activities",
            font=("Helvetica", 14, "bold"),
            bg=self.SECONDARY_BG,
            fg=self.TEXT_COLOR
        )
        activities_title.pack(anchor=tk.W, pady=(0, 15))
        
        if stats['recent_activities']:
            for activity in stats['recent_activities']:
                activity_item = tk.Frame(activities_frame, bg=self.PRIMARY_BG, highlightbackground=self.ACCENT_COLOR, highlightthickness=1)
                activity_item.pack(fill=tk.X, pady=5)
                
                # Activity content
                activity_text = tk.Label(
                    activity_item,
                    text=f"[{activity[3]}] {activity[2][:50]}{'...' if len(activity[2]) > 50 else ''}",
                    font=("Helvetica", 10),
                    bg=self.PRIMARY_BG,
                    fg=self.TEXT_COLOR,
                    justify=tk.LEFT,
                    wraplength=500
                )
                activity_text.pack(anchor=tk.W, padx=10, pady=5)
                
                # Activity date
                activity_date = tk.Label(
                    activity_item,
                    text=activity[1],
                    font=("Helvetica", 8),
                    bg=self.PRIMARY_BG,
                    fg=self.TEXT_SECONDARY
                )
                activity_date.pack(anchor=tk.W, padx=10, pady=(0, 5))
        else:
            no_activities = tk.Label(
                activities_frame,
                text="No activities yet. Start generating or scanning QR codes!",
                font=("Helvetica", 11),
                bg=self.SECONDARY_BG,
                fg=self.TEXT_SECONDARY
            )
            no_activities.pack(pady=40)
    
    def _create_stat_card(self, parent, title, value, color):
        """Create a statistic card."""
        card = tk.Frame(parent, bg=self.SECONDARY_BG, height=100)
        card.pack(side=tk.LEFT, padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        # Color bar
        color_bar = tk.Frame(card, bg=color, height=5)
        color_bar.pack(fill=tk.X)
        
        # Content
        content = tk.Frame(card, bg=self.SECONDARY_BG)
        content.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Title
        title_label = tk.Label(
            content,
            text=title,
            font=("Helvetica", 11),
            bg=self.SECONDARY_BG,
            fg=self.TEXT_SECONDARY
        )
        title_label.pack(anchor=tk.W)
        
        # Value
        value_label = tk.Label(
            content,
            text=value,
            font=("Helvetica", 32, "bold"),
            bg=self.SECONDARY_BG,
            fg=color
        )
        value_label.pack(anchor=tk.W, pady=(10, 0))
    
    def _create_generator_page(self):
        """Create the QR code generator page."""
        # Header
        header = tk.Frame(self.current_frame, bg=self.SECONDARY_BG)
        header.pack(fill=tk.X, padx=20, pady=20)
        
        title_font = tkFont.Font(family="Helvetica", size=24, weight="bold")
        title_label = tk.Label(
            header,
            text="Generate QR Code",
            font=title_font,
            bg=self.SECONDARY_BG,
            fg=self.ACCENT_COLOR
        )
        title_label.pack(side=tk.LEFT)
        
        # Main content
        content = tk.Frame(self.current_frame, bg=self.PRIMARY_BG)
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Left panel - Input
        left_panel = tk.Frame(content, bg=self.PRIMARY_BG)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 20), expand=True)
        
        # Data type selection
        type_label = tk.Label(
            left_panel,
            text="Data Type:",
            font=("Helvetica", 11, "bold"),
            bg=self.PRIMARY_BG,
            fg=self.TEXT_COLOR
        )
        type_label.pack(anchor=tk.W, pady=(0, 10))
        
        type_var = tk.StringVar(value="Text")
        type_frame = tk.Frame(left_panel, bg=self.PRIMARY_BG)
        type_frame.pack(fill=tk.X, pady=(0, 20))
        
        types = ["Text", "URL", "Email", "Phone"]
        for t in types:
            rb = tk.Radiobutton(
                type_frame,
                text=t,
                variable=type_var,
                value=t,
                bg=self.PRIMARY_BG,
                fg=self.TEXT_COLOR,
                selectcolor=self.ACCENT_COLOR,
                activebackground=self.PRIMARY_BG,
                activeforeground=self.ACCENT_COLOR
            )
            rb.pack(anchor=tk.W, pady=5)
        
        # Input field
        input_label = tk.Label(
            left_panel,
            text="Enter Data:",
            font=("Helvetica", 11, "bold"),
            bg=self.PRIMARY_BG,
            fg=self.TEXT_COLOR
        )
        input_label.pack(anchor=tk.W, pady=(20, 10))
        
        input_text = tk.Text(
            left_panel,
            height=6,
            width=40,
            bg=self.SECONDARY_BG,
            fg=self.TEXT_COLOR,
            insertbackground=self.ACCENT_COLOR,
            border=0,
            padx=10,
            pady=10
        )
        input_text.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Style selection
        style_label = tk.Label(
            left_panel,
            text="QR Style:",
            font=("Helvetica", 11, "bold"),
            bg=self.PRIMARY_BG,
            fg=self.TEXT_COLOR
        )
        style_label.pack(anchor=tk.W, pady=(0, 10))
        
        style_var = tk.StringVar(value="square")
        style_frame = tk.Frame(left_panel, bg=self.PRIMARY_BG)
        style_frame.pack(fill=tk.X, pady=(0, 20))
        
        for style in ["square", "rounded", "circle"]:
            rb = tk.Radiobutton(
                style_frame,
                text=style.capitalize(),
                variable=style_var,
                value=style,
                bg=self.PRIMARY_BG,
                fg=self.TEXT_COLOR,
                selectcolor=self.ACCENT_COLOR,
                activebackground=self.PRIMARY_BG,
                activeforeground=self.ACCENT_COLOR
            )
            rb.pack(anchor=tk.W, pady=5)
        
        # Buttons
        button_frame = tk.Frame(left_panel, bg=self.PRIMARY_BG)
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        generate_btn = tk.Button(
            button_frame,
            text="Generate QR Code",
            font=("Helvetica", 11, "bold"),
            bg=self.ACCENT_COLOR,
            fg=self.PRIMARY_BG,
            border=0,
            cursor="hand2",
            padx=15,
            pady=10,
            command=lambda: self._generate_qr(input_text, type_var, style_var, preview_label)
        )
        generate_btn.pack(fill=tk.X, pady=(0, 10))
        
        save_btn = tk.Button(
            button_frame,
            text="Save QR Code",
            font=("Helvetica", 11, "bold"),
            bg=self.SUCCESS_COLOR,
            fg=self.PRIMARY_BG,
            border=0,
            cursor="hand2",
            padx=15,
            pady=10,
            command=lambda: self._save_qr(input_text, type_var)
        )
        save_btn.pack(fill=tk.X)
        
        # Right panel - Preview
        right_panel = tk.Frame(content, bg=self.SECONDARY_BG)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(20, 0))
        
        preview_label_text = tk.Label(
            right_panel,
            text="QR Code Preview",
            font=("Helvetica", 12, "bold"),
            bg=self.SECONDARY_BG,
            fg=self.TEXT_COLOR
        )
        preview_label_text.pack(pady=(0, 20))
        
        preview_label = tk.Label(
            right_panel,
            bg=self.SECONDARY_BG,
            fg=self.TEXT_SECONDARY,
            font=("Helvetica", 10),
            text="Generated QR code will appear here",
            width=30,
            height=15,
            padx=10,
            pady=10
        )
        preview_label.pack(fill=tk.BOTH, expand=True)
    
    def _generate_qr(self, input_text, type_var, style_var, preview_label):
        """Generate QR code and display preview."""
        data = input_text.get("1.0", tk.END).strip()
        data_type = type_var.get()
        style = style_var.get()
        
        if not data:
            messagebox.showwarning("Empty Input", "Please enter data to generate QR code")
            return
        
        try:
            # Format data based on type
            if data_type == "URL":
                if not self.qr_generator.validate_url(data):
                    data = "https://" + data
            elif data_type == "Email":
                if self.qr_generator.validate_email(data):
                    data = self.qr_generator.format_email(data)
            elif data_type == "Phone":
                if self.qr_generator.validate_phone(data):
                    data = self.qr_generator.format_phone(data)
            
            # Generate QR code
            qr_image = self.qr_generator.generate_qr_styled(data, style)
            
            # Display preview
            qr_image_small = qr_image.resize((250, 250), Image.Resampling.LANCZOS)
            tk_image = ImageTk.PhotoImage(qr_image_small)
            
            preview_label.config(image=tk_image, text="")
            preview_label.image = tk_image  # Keep a reference
            
            messagebox.showinfo("Success", "QR code generated successfully!")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate QR code: {str(e)}")
    
    def _save_qr(self, input_text, type_var):
        """Save generated QR code to file."""
        data = input_text.get("1.0", tk.END).strip()
        
        if not data:
            messagebox.showwarning("Empty Input", "Please generate a QR code first")
            return
        
        if not self.qr_generator.last_qr_image:
            messagebox.showwarning("No QR Code", "Please generate a QR code first")
            return
        
        try:
            # Open save dialog
            file_path = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg"), ("All files", "*.*")],
                initialdir="generated_qr"
            )
            
            if file_path:
                self.qr_generator.save_qr_code(self.qr_generator.last_qr_image, file_path)
                
                # Add to database
                self.db_manager.add_record(data, "Generated", file_path)
                
                messagebox.showinfo("Success", f"QR code saved successfully!\n{file_path}")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save QR code: {str(e)}")
    
    def _create_scanner_page(self):
        """Create the QR code scanner page."""
        # Header
        header = tk.Frame(self.current_frame, bg=self.SECONDARY_BG)
        header.pack(fill=tk.X, padx=20, pady=20)
        
        title_font = tkFont.Font(family="Helvetica", size=24, weight="bold")
        title_label = tk.Label(
            header,
            text="Scan QR Code",
            font=title_font,
            bg=self.SECONDARY_BG,
            fg=self.ACCENT_COLOR
        )
        title_label.pack(side=tk.LEFT)
        
        # Main content
        content = tk.Frame(self.current_frame, bg=self.PRIMARY_BG)
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Buttons
        button_frame = tk.Frame(content, bg=self.PRIMARY_BG)
        button_frame.pack(fill=tk.X, pady=(0, 20))
        
        scan_file_btn = tk.Button(
            button_frame,
            text="Scan from File",
            font=("Helvetica", 11, "bold"),
            bg=self.ACCENT_COLOR,
            fg=self.PRIMARY_BG,
            border=0,
            cursor="hand2",
            padx=15,
            pady=10,
            command=lambda: self._scan_from_file(result_text)
        )
        scan_file_btn.pack(side=tk.LEFT, padx=(0, 10), fill=tk.X, expand=True)
        
        scan_webcam_btn = tk.Button(
            button_frame,
            text="Scan from Webcam",
            font=("Helvetica", 11, "bold"),
            bg=self.SUCCESS_COLOR,
            fg=self.PRIMARY_BG,
            border=0,
            cursor="hand2",
            padx=15,
            pady=10,
            command=lambda: self._scan_from_webcam(result_text)
        )
        scan_webcam_btn.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Result display
        result_label = tk.Label(
            content,
            text="Scan Result",
            font=("Helvetica", 12, "bold"),
            bg=self.PRIMARY_BG,
            fg=self.TEXT_COLOR
        )
        result_label.pack(anchor=tk.W, pady=(20, 10))
        
        result_text = tk.Text(
            content,
            height=10,
            width=80,
            bg=self.SECONDARY_BG,
            fg=self.TEXT_COLOR,
            insertbackground=self.ACCENT_COLOR,
            border=0,
            padx=10,
            pady=10,
            wrap=tk.WORD
        )
        result_text.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Action buttons
        action_frame = tk.Frame(content, bg=self.PRIMARY_BG)
        action_frame.pack(fill=tk.X)
        
        copy_btn = tk.Button(
            action_frame,
            text="Copy to Clipboard",
            font=("Helvetica", 10, "bold"),
            bg=self.SECONDARY_BG,
            fg=self.TEXT_COLOR,
            border=0,
            cursor="hand2",
            padx=10,
            pady=8,
            command=lambda: self._copy_to_clipboard(result_text)
        )
        copy_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        open_url_btn = tk.Button(
            action_frame,
            text="Open URL",
            font=("Helvetica", 10, "bold"),
            bg=self.SECONDARY_BG,
            fg=self.TEXT_COLOR,
            border=0,
            cursor="hand2",
            padx=10,
            pady=8,
            command=lambda: self._open_url(result_text)
        )
        open_url_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        clear_btn = tk.Button(
            action_frame,
            text="Clear",
            font=("Helvetica", 10, "bold"),
            bg=self.SECONDARY_BG,
            fg=self.TEXT_COLOR,
            border=0,
            cursor="hand2",
            padx=10,
            pady=8,
            command=lambda: result_text.delete("1.0", tk.END)
        )
        clear_btn.pack(side=tk.LEFT)
    
    def _scan_from_file(self, result_text):
        """Scan QR code from selected file."""
        try:
            file_path = filedialog.askopenfilename(
                filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp"), ("All files", "*.*")]
            )
            
            if file_path:
                qr_data = self.qr_scanner.scan_image(file_path)
                
                if qr_data:
                    result_text.delete("1.0", tk.END)
                    result_text.insert("1.0", qr_data)
                    
                    # Add to database
                    self.db_manager.add_record(qr_data, "Scanned")
                    
                    messagebox.showinfo("Success", "QR code scanned successfully!")
                else:
                    messagebox.showwarning("Not Found", "No QR code found in the selected image")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to scan QR code: {str(e)}")
    
    def _scan_from_webcam(self, result_text):
        """Scan QR code from webcam."""
        if self.qr_scanner.is_scanning:
            messagebox.showwarning("Webcam Scan", "A webcam scan is already running.")
            return

        progress = tk.Toplevel(self.root)
        progress.title("Webcam Scan")
        progress.geometry("380x150")
        progress.resizable(False, False)
        progress.transient(self.root)
        progress.configure(bg=self.PRIMARY_BG)

        tk.Label(
            progress,
            text="Position the QR code in front of the camera.\nScanning for up to 30 seconds...",
            bg=self.PRIMARY_BG,
            fg=self.TEXT_COLOR,
            font=("Helvetica", 11),
            pady=20,
        ).pack()

        def cancel_scan():
            self.qr_scanner.stop_webcam_scan()
            if progress.winfo_exists():
                progress.destroy()

        tk.Button(
            progress,
            text="Cancel",
            command=cancel_scan,
            bg=self.WARNING_COLOR,
            fg=self.TEXT_COLOR,
            border=0,
            padx=18,
            pady=7,
        ).pack()
        progress.protocol("WM_DELETE_WINDOW", cancel_scan)

        def finish_scan(result=None, error=None):
            if progress.winfo_exists():
                progress.destroy()
            if error:
                messagebox.showerror("Webcam Error", str(error))
            elif result:
                qr_data, _frame_image = result
                result_text.delete("1.0", tk.END)
                result_text.insert("1.0", qr_data)
                self.db_manager.add_record(qr_data, "Scanned")
                messagebox.showinfo("Success", "QR code scanned successfully!")
            else:
                messagebox.showwarning("Not Found", "No QR code was detected within 30 seconds.")

        def scan_worker():
            try:
                result = self.qr_scanner.scan_webcam_direct(timeout=30)
                self.root.after(0, lambda: finish_scan(result=result))
            except Exception as error:
                self.root.after(0, lambda e=error: finish_scan(error=e))

        threading.Thread(target=scan_worker, daemon=True).start()
    
    def _copy_to_clipboard(self, text_widget):
        """Copy text to clipboard."""
        try:
            text = text_widget.get("1.0", tk.END).strip()
            if text:
                self.root.clipboard_clear()
                self.root.clipboard_append(text)
                self.root.update()
                messagebox.showinfo("Success", "Copied to clipboard!")
            else:
                messagebox.showwarning("Empty", "No text to copy")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to copy: {str(e)}")
    
    def _open_url(self, text_widget):
        """Open scanned URL in browser."""
        try:
            url = text_widget.get("1.0", tk.END).strip()
            if url:
                if self.qr_scanner.is_url(url):
                    if not url.startswith(('http://', 'https://')):
                        url = 'https://' + url
                    webbrowser.open(url)
                    messagebox.showinfo("Success", "URL opened in browser")
                else:
                    messagebox.showwarning("Invalid", "Scanned data is not a URL")
            else:
                messagebox.showwarning("Empty", "No URL to open")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open URL: {str(e)}")
    
    def _create_history_page(self):
        """Create the history page."""
        # Header
        header = tk.Frame(self.current_frame, bg=self.SECONDARY_BG)
        header.pack(fill=tk.X, padx=20, pady=20)
        
        title_font = tkFont.Font(family="Helvetica", size=24, weight="bold")
        title_label = tk.Label(
            header,
            text="History",
            font=title_font,
            bg=self.SECONDARY_BG,
            fg=self.ACCENT_COLOR
        )
        title_label.pack(side=tk.LEFT)
        
        # Controls
        controls = tk.Frame(self.current_frame, bg=self.PRIMARY_BG)
        controls.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        # Search
        search_label = tk.Label(
            controls,
            text="Search:",
            font=("Helvetica", 10),
            bg=self.PRIMARY_BG,
            fg=self.TEXT_COLOR
        )
        search_label.pack(side=tk.LEFT, padx=(0, 10))
        
        search_var = tk.StringVar()
        search_entry = tk.Entry(
            controls,
            textvariable=search_var,
            bg=self.SECONDARY_BG,
            fg=self.TEXT_COLOR,
            insertbackground=self.ACCENT_COLOR,
            border=0,
            width=30
        )
        search_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        search_btn = tk.Button(
            controls,
            text="Search",
            font=("Helvetica", 10, "bold"),
            bg=self.ACCENT_COLOR,
            fg=self.PRIMARY_BG,
            border=0,
            cursor="hand2",
            padx=10,
            pady=5,
            command=lambda: self._search_history(search_var.get(), history_tree)
        )
        search_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        export_btn = tk.Button(
            controls,
            text="Export CSV",
            font=("Helvetica", 10, "bold"),
            bg=self.SUCCESS_COLOR,
            fg=self.PRIMARY_BG,
            border=0,
            cursor="hand2",
            padx=10,
            pady=5,
            command=self._export_history
        )
        export_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        delete_btn = tk.Button(
            controls,
            text="Delete Selected",
            font=("Helvetica", 10, "bold"),
            bg=self.WARNING_COLOR,
            fg=self.TEXT_COLOR,
            border=0,
            cursor="hand2",
            padx=10,
            pady=5,
            command=lambda: self._delete_history_record(history_tree)
        )
        delete_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        clear_all_btn = tk.Button(
            controls,
            text="Clear All",
            font=("Helvetica", 10, "bold"),
            bg=self.WARNING_COLOR,
            fg=self.TEXT_COLOR,
            border=0,
            cursor="hand2",
            padx=10,
            pady=5,
            command=self._clear_all_history
        )
        clear_all_btn.pack(side=tk.LEFT)
        
        # Spacer
        spacer = tk.Frame(controls, bg=self.PRIMARY_BG)
        spacer.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # History table
        table_frame = tk.Frame(self.current_frame, bg=self.PRIMARY_BG)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # Create Treeview
        style = ttk.Style()
        style.configure('Treeview', background=self.SECONDARY_BG, foreground=self.TEXT_COLOR, 
                       fieldbackground=self.SECONDARY_BG, borderwidth=0)
        style.map('Treeview', background=[('selected', self.ACCENT_COLOR)])
        
        history_tree = ttk.Treeview(
            table_frame,
            columns=("ID", "Date", "Content", "Type"),
            height=15,
            show='headings'
        )
        
        history_tree.column("ID", width=50, anchor=tk.CENTER)
        history_tree.column("Date", width=150, anchor=tk.W)
        history_tree.column("Content", width=400, anchor=tk.W)
        history_tree.column("Type", width=100, anchor=tk.CENTER)
        
        history_tree.heading("ID", text="ID")
        history_tree.heading("Date", text="Date & Time")
        history_tree.heading("Content", text="Content")
        history_tree.heading("Type", text="Type")
        
        history_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=history_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        history_tree.configure(yscroll=scrollbar.set) # type: ignore
        
        # Load history
        self._load_history_data(history_tree)
    
    def _load_history_data(self, history_tree):
        """Load and display history data."""
        # Clear existing items
        for item in history_tree.get_children():
            history_tree.delete(item)
        
        try:
            records = self.db_manager.get_all_records()
            
            for record in records:
                record_id, date_time, content, action_type, file_path = record
                
                # Truncate long content
                display_content = content[:70] + "..." if len(content) > 70 else content
                
                history_tree.insert("", "end", values=(record_id, date_time, display_content, action_type))
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load history: {str(e)}")
    
    def _search_history(self, query, history_tree):
        """Search history records."""
        if not query:
            self._load_history_data(history_tree)
            return
        
        try:
            for item in history_tree.get_children():
                history_tree.delete(item)
            
            records = self.db_manager.search_records(query)
            
            for record in records:
                record_id, date_time, content, action_type, file_path = record
                display_content = content[:70] + "..." if len(content) > 70 else content
                history_tree.insert("", "end", values=(record_id, date_time, display_content, action_type))
        
        except Exception as e:
            messagebox.showerror("Error", f"Search failed: {str(e)}")
    
    def _delete_history_record(self, history_tree):
        """Delete selected history record."""
        selected = history_tree.selection()
        
        if not selected:
            messagebox.showwarning("No Selection", "Please select a record to delete")
            return
        
        if messagebox.askyesno("Confirm", "Delete selected record?"):
            try:
                for item in selected:
                    record_id = history_tree.item(item)['values'][0]
                    self.db_manager.delete_record(record_id)
                
                self._load_history_data(history_tree)
                messagebox.showinfo("Success", "Record(s) deleted successfully")
            
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete record: {str(e)}")
    
    def _clear_all_history(self):
        """Clear all history records."""
        if messagebox.askyesno("Confirm", "Clear all history? This cannot be undone."):
            try:
                self.db_manager.clear_all_records()
                messagebox.showinfo("Success", "All history cleared")
                self._load_page('history')
            
            except Exception as e:
                messagebox.showerror("Error", f"Failed to clear history: {str(e)}")
    
    def _export_history(self):
        """Export history to CSV."""
        try:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            
            if file_path:
                self.db_manager.export_to_csv(file_path)
                messagebox.showinfo("Success", f"History exported successfully!\n{file_path}")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export history: {str(e)}")
    
    def _create_about_page(self):
        """Create the about page."""
        # Container
        container = tk.Frame(self.current_frame, bg=self.PRIMARY_BG)
        container.pack(fill=tk.BOTH, expand=True, padx=40, pady=40)
        
        # Logo/Title
        title_font = tkFont.Font(family="Helvetica", size=36, weight="bold")
        title = tk.Label(
            container,
            text="QR Master",
            font=title_font,
            bg=self.PRIMARY_BG,
            fg=self.ACCENT_COLOR
        )
        title.pack(pady=(0, 10))
        
        # Subtitle
        subtitle = tk.Label(
            container,
            text="Professional QR Code Generator & Scanner",
            font=("Helvetica", 14),
            bg=self.PRIMARY_BG,
            fg=self.TEXT_SECONDARY
        )
        subtitle.pack(pady=(0, 40))
        
        # Separator
        sep = tk.Frame(container, bg=self.ACCENT_COLOR, height=2)
        sep.pack(fill=tk.X, pady=(0, 40))
        
        # Features
        features_title = tk.Label(
            container,
            text="Features",
            font=("Helvetica", 14, "bold"),
            bg=self.PRIMARY_BG,
            fg=self.TEXT_COLOR
        )
        features_title.pack(anchor=tk.W, pady=(0, 20))
        
        features = [
            "✓ Generate QR codes from text, URLs, emails, and phone numbers",
            "✓ Scan QR codes from image files",
            "✓ Real-time QR code scanning using webcam",
            "✓ Save generated QR codes as PNG images",
            "✓ Complete activity history with SQLite database",
            "✓ Search and filter historical data",
            "✓ Export history to CSV",
            "✓ Copy scanned content to clipboard",
            "✓ Auto-open URLs from scanned QR codes",
            "✓ Modern dark theme with intuitive UI"
        ]
        
        for feature in features:
            feature_label = tk.Label(
                container,
                text=feature,
                font=("Helvetica", 11),
                bg=self.PRIMARY_BG,
                fg=self.TEXT_COLOR,
                justify=tk.LEFT
            )
            feature_label.pack(anchor=tk.W, pady=5)
        
        # Spacer
        spacer = tk.Frame(container, bg=self.PRIMARY_BG)
        spacer.pack(fill=tk.BOTH, expand=True)
        
        # Info
        info_frame = tk.Frame(container, bg=self.SECONDARY_BG)
        info_frame.pack(fill=tk.X, pady=(40, 0))
        
        info_text = tk.Label(
            info_frame,
            text="Version 1.0.0 • Built with Python & Tkinter\n© 2024 QR Master • All rights reserved",
            font=("Helvetica", 10),
            bg=self.SECONDARY_BG,
            fg=self.TEXT_SECONDARY,
            justify=tk.CENTER,
            pady=20
        )
        info_text.pack(fill=tk.X)


def main():
    """Main entry point for the application."""
    # Use the bundled Tcl/Tk scripts when the system Python installation is
    # incomplete or its library directory is inaccessible.
    runtime = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".runtime", "tcl")
    bundled_tcl = os.path.join(runtime, "tcl8.6")
    bundled_tk = os.path.join(runtime, "tk8.6")
    if os.path.isfile(os.path.join(bundled_tcl, "init.tcl")):
        os.environ["TCL_LIBRARY"] = bundled_tcl
        os.environ["TK_LIBRARY"] = bundled_tk

    root = tk.Tk()
    app = QRMasterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

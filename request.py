import requests
from bs4 import BeautifulSoup
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
from urllib.parse import urljoin, urlparse
import threading
import os
from PIL import Image, ImageTk
import io
import webbrowser
from datetime import datetime
import json
import csv
import time
import re
from http.client import responses
import socket
import ssl
import logging
from logging.handlers import RotatingFileHandler
from typing import List, Dict, Any, Optional, Tuple
import random
from urllib.robotparser import RobotFileParser
from fake_useragent import UserAgent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        RotatingFileHandler(
            'website_fetcher.log', 
            maxBytes=1024*1024,  # 1MB
            backupCount=5
        ),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ModernWebsiteFetcher:
    def __init__(self, root):
        self.root = root
        self.root.title("Professional Website Content Fetcher")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)
        
        # Application state
        self.is_fetching = False
        self.stop_flag = False
        self.current_url = ""
        self.images = []
        self.current_image_index = 0
        self.history = []
        self.settings = self.load_settings()
        
        # Enhanced scraping features
        self.proxies = self.load_proxies()
        self.current_proxy_index = 0
        self.user_agent_rotator = UserAgent()
        self.robots_parsers = {}  # Cache for robots.txt parsers
        
        # Configure style
        self.setup_styles()
        
        # Setup UI
        self.setup_ui()
        
        # Bind events
        self.setup_bindings()
        
        # Load history
        self.load_history()
        
        logger.info("Application initialized successfully")

    def setup_styles(self):
        """Configure application styles"""
        self.style = ttk.Style()
        try:
            self.style.theme_use('clam')
        except:
            pass  # Fall back to default theme
            
        # Configure colors
        self.bg_color = '#f8f9fa'
        self.accent_color = '#007acc'
        self.success_color = '#28a745'
        self.warning_color = '#ffc107'
        self.error_color = '#dc3545'
        
        # Configure styles
        self.style.configure('TFrame', background=self.bg_color)
        self.style.configure('TLabel', background=self.bg_color, font=('Segoe UI', 10))
        self.style.configure('TButton', font=('Segoe UI', 10))
        self.style.configure('Header.TLabel', font=('Segoe UI', 12, 'bold'))
        self.style.configure('Accent.TButton', background=self.accent_color, foreground='white')
        self.style.configure('Success.TLabel', foreground=self.success_color)
        self.style.configure('Warning.TLabel', foreground=self.warning_color)
        self.style.configure('Error.TLabel', foreground=self.error_color)
        self.style.configure('Url.TEntry', font=('Segoe UI', 10))
        
        # Configure notebook style
        self.style.configure('TNotebook', background=self.bg_color)
        self.style.configure('TNotebook.Tab', font=('Segoe UI', 10, 'bold'))

    def setup_ui(self):
        """Setup the main user interface"""
        # Create main paned window for resizable panels
        self.main_paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        self.main_paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left panel for navigation and controls
        self.left_panel = ttk.Frame(self.main_paned, width=350)  # Increased width for more options
        self.main_paned.add(self.left_panel, weight=0)
        
        # Right panel for content
        self.right_panel = ttk.Frame(self.main_paned)
        self.main_paned.add(self.right_panel, weight=1)
        
        # Setup left panel
        self.setup_left_panel()
        
        # Setup right panel
        self.setup_right_panel()
        
        # Setup status bar
        self.setup_status_bar()

    def setup_left_panel(self):
        """Setup the left navigation panel"""
        # Header
        header_frame = ttk.Frame(self.left_panel)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(
            header_frame, 
            text="Website Fetcher", 
            font=('Segoe UI', 16, 'bold'),
            foreground=self.accent_color
        ).pack(pady=10)
        
        # URL input
        url_frame = ttk.Frame(self.left_panel)
        url_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(url_frame, text="Enter URL:", style='Header.TLabel').pack(anchor=tk.W)
        
        self.url_var = tk.StringVar()
        self.url_entry = ttk.Combobox(
            url_frame, 
            textvariable=self.url_var, 
            style='Url.TEntry',
            values=self.history
        )
        self.url_entry.pack(fill=tk.X, pady=5)
        self.url_entry.bind('<Return>', lambda e: self.start_fetching())
        
        # Enhanced options frame
        options_frame = ttk.LabelFrame(self.left_panel, text="Scraping Options", padding=10)
        options_frame.pack(fill=tk.X, pady=10)
        
        # Basic options
        self.follow_redirects = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            options_frame, 
            text="Follow Redirects", 
            variable=self.follow_redirects
        ).pack(anchor=tk.W, pady=2)
        
        self.verify_ssl = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            options_frame, 
            text="Verify SSL", 
            variable=self.verify_ssl
        ).pack(anchor=tk.W, pady=2)
        
        self.extract_metadata = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            options_frame, 
            text="Extract Metadata", 
            variable=self.extract_metadata
        ).pack(anchor=tk.W, pady=2)
        
        # Advanced options
        self.use_proxies = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            options_frame, 
            text="Use Proxy Rotation", 
            variable=self.use_proxies,
            command=self.toggle_proxy_options
        ).pack(anchor=tk.W, pady=2)
        
        self.proxy_frame = ttk.Frame(options_frame)
        self.proxy_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(self.proxy_frame, text="Proxy File:").pack(side=tk.LEFT)
        self.proxy_file_var = tk.StringVar(value="proxies.txt")
        ttk.Entry(self.proxy_frame, textvariable=self.proxy_file_var, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(self.proxy_frame, text="Load", command=self.load_proxies_from_file).pack(side=tk.LEFT)
        
        self.rotate_user_agent = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            options_frame, 
            text="Rotate User Agents", 
            variable=self.rotate_user_agent
        ).pack(anchor=tk.W, pady=2)
        
        self.respect_robots = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            options_frame, 
            text="Respect robots.txt", 
            variable=self.respect_robots
        ).pack(anchor=tk.W, pady=2)
        
        self.request_delay = tk.IntVar(value=1)
        delay_frame = ttk.Frame(options_frame)
        delay_frame.pack(fill=tk.X, pady=2)
        ttk.Label(delay_frame, text="Delay (s):").pack(side=tk.LEFT)
        ttk.Spinbox(delay_frame, from_=0, to=10, textvariable=self.request_delay, width=5).pack(side=tk.LEFT, padx=5)
        
        self.retry_attempts = tk.IntVar(value=2)
        retry_frame = ttk.Frame(options_frame)
        retry_frame.pack(fill=tk.X, pady=2)
        ttk.Label(retry_frame, text="Retry Attempts:").pack(side=tk.LEFT)
        ttk.Spinbox(retry_frame, from_=0, to=5, textvariable=self.retry_attempts, width=5).pack(side=tk.LEFT, padx=5)
        
        # Initially hide proxy options
        self.toggle_proxy_options()
        
        # Action buttons
        btn_frame = ttk.Frame(self.left_panel)
        btn_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(
            btn_frame, 
            text="Fetch Content", 
            command=self.start_fetching, 
            style='Accent.TButton'
        ).pack(fill=tk.X, pady=2)
        
        ttk.Button(
            btn_frame, 
            text="Stop", 
            command=self.stop_fetching
        ).pack(fill=tk.X, pady=2)
        
        ttk.Button(
            btn_frame, 
            text="Clear All", 
            command=self.clear_all
        ).pack(fill=tk.X, pady=2)
        
        # History section
        history_frame = ttk.LabelFrame(self.left_panel, text="History", padding=10)
        history_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.history_listbox = tk.Listbox(
            history_frame, 
            height=10,
            relief=tk.FLAT,
            bg='white',
            font=('Segoe UI', 9)
        )
        self.history_listbox.pack(fill=tk.BOTH, expand=True)
        
        # Bind history selection
        self.history_listbox.bind('<<ListboxSelect>>', self.on_history_select)
        
        # Update history list
        self.update_history_list()

    def toggle_proxy_options(self):
        """Show/hide proxy options based on checkbox state"""
        if self.use_proxies.get():
            self.proxy_frame.pack(fill=tk.X, pady=2)
        else:
            self.proxy_frame.pack_forget()

    def setup_right_panel(self):
        """Setup the right content panel"""
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.right_panel)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Headings tab
        headings_frame = ttk.Frame(self.notebook, padding=10)
        self.setup_text_tab(headings_frame, "Headings")
        self.headings_text = self.create_scrolled_text(headings_frame)
        self.notebook.add(headings_frame, text="Headings")
        
        # Links tab
        links_frame = ttk.Frame(self.notebook, padding=10)
        self.setup_text_tab(links_frame, "Links")
        self.links_text = self.create_scrolled_text(links_frame)
        self.notebook.add(links_frame, text="Links")
        
        # Images tab
        images_frame = ttk.Frame(self.notebook, padding=10)
        self.setup_images_tab(images_frame)
        self.notebook.add(images_frame, text="Images")
        
        # Content tab
        content_frame = ttk.Frame(self.notebook, padding=10)
        self.setup_text_tab(content_frame, "Page Content")
        self.content_text = self.create_scrolled_text(content_frame)
        self.notebook.add(content_frame, text="Page Content")
        
        # Statistics tab
        stats_frame = ttk.Frame(self.notebook, padding=10)
        self.setup_text_tab(stats_frame, "Statistics")
        self.stats_text = self.create_scrolled_text(stats_frame)
        self.notebook.add(stats_frame, text="Statistics")
        
        # Metadata tab
        metadata_frame = ttk.Frame(self.notebook, padding=10)
        self.setup_text_tab(metadata_frame, "Metadata")
        self.metadata_text = self.create_scrolled_text(metadata_frame)
        self.notebook.add(metadata_frame, text="Metadata")
        
        # Raw HTML tab
        raw_frame = ttk.Frame(self.notebook, padding=10)
        self.setup_text_tab(raw_frame, "Raw HTML")
        self.raw_text = self.create_scrolled_text(raw_frame)
        self.notebook.add(raw_frame, text="Raw HTML")
        
        # New tabs for enhanced features
        # API Requests tab
        api_frame = ttk.Frame(self.notebook, padding=10)
        self.setup_text_tab(api_frame, "API Requests")
        self.api_text = self.create_scrolled_text(api_frame)
        self.notebook.add(api_frame, text="API Requests")
        
        # Structured Data tab
        structured_frame = ttk.Frame(self.notebook, padding=10)
        self.setup_text_tab(structured_frame, "Structured Data")
        self.structured_text = self.create_scrolled_text(structured_frame)
        self.notebook.add(structured_frame, text="Structured Data")

    def setup_text_tab(self, parent, title):
        """Setup a standard text tab with toolbar"""
        toolbar = ttk.Frame(parent)
        toolbar.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(toolbar, text=title, style='Header.TLabel').pack(side=tk.LEFT)
        
        btn_frame = ttk.Frame(toolbar)
        btn_frame.pack(side=tk.RIGHT)
        
        ttk.Button(btn_frame, text="Copy", command=lambda: self.copy_text(getattr(self, f"{title.lower().replace(' ', '_')}_text"))).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Save", command=lambda: self.save_text(getattr(self, f"{title.lower().replace(' ', '_')}_text"))).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Clear", command=lambda: getattr(self, f"{title.lower().replace(' ', '_')}_text").delete(1.0, tk.END)).pack(side=tk.LEFT, padx=2)

    def setup_images_tab(self, parent):
        """Setup the images tab"""
        # Navigation toolbar
        nav_frame = ttk.Frame(parent)
        nav_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(nav_frame, text="Images", style='Header.TLabel').pack(side=tk.LEFT)
        
        btn_frame = ttk.Frame(nav_frame)
        btn_frame.pack(side=tk.RIGHT)
        
        ttk.Button(btn_frame, text="◀ Previous", command=self.prev_image).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Next ▶", command=self.next_image).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Save Image", command=self.save_image).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Open Original", command=self.open_original_image).pack(side=tk.LEFT, padx=2)
        
        # Image display area
        img_display_frame = ttk.Frame(parent)
        img_display_frame.pack(fill=tk.BOTH, expand=True)
        
        # Canvas for image with scrollbars
        self.image_canvas = tk.Canvas(
            img_display_frame, 
            bg='white', 
            highlightthickness=0
        )
        
        h_scrollbar = ttk.Scrollbar(img_display_frame, orient=tk.HORIZONTAL, command=self.image_canvas.xview)
        v_scrollbar = ttk.Scrollbar(img_display_frame, orient=tk.VERTICAL, command=self.image_canvas.yview)
        
        self.image_canvas.configure(xscrollcommand=h_scrollbar.set, yscrollcommand=v_scrollbar.set)
        
        # Grid layout for canvas and scrollbars
        self.image_canvas.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        img_display_frame.grid_rowconfigure(0, weight=1)
        img_display_frame.grid_columnconfigure(0, weight=1)
        
        # Image info
        info_frame = ttk.Frame(parent)
        info_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.image_info = ttk.Label(
            info_frame, 
            text="No images found",
            wraplength=500
        )
        self.image_info.pack(fill=tk.X)
        
        # Image gallery
        gallery_frame = ttk.LabelFrame(parent, text="Image Gallery", padding=5)
        gallery_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.gallery_canvas = tk.Canvas(
            gallery_frame, 
            height=80,
            bg='white'
        )
        
        gallery_scrollbar = ttk.Scrollbar(gallery_frame, orient=tk.HORIZONTAL, command=self.gallery_canvas.xview)
        self.gallery_canvas.configure(xscrollcommand=gallery_scrollbar.set)
        
        self.gallery_canvas.pack(fill=tk.X)
        gallery_scrollbar.pack(fill=tk.X)
        
        # Bind canvas events
        self.image_canvas.bind("<Configure>", self.on_canvas_configure)
        self.gallery_canvas.bind("<Button-1>", self.on_gallery_click)

    def setup_status_bar(self):
        """Setup the status bar"""
        self.status_frame = ttk.Frame(self.root, relief=tk.SUNKEN)
        self.status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_var = tk.StringVar(value="Ready")
        status_label = ttk.Label(self.status_frame, textvariable=self.status_var, anchor=tk.W)
        status_label.pack(side=tk.LEFT, padx=5)
        
        self.proxy_status_var = tk.StringVar(value="No Proxy")
        proxy_label = ttk.Label(self.status_frame, textvariable=self.proxy_status_var, anchor=tk.W, width=20)
        proxy_label.pack(side=tk.LEFT, padx=5)
        
        self.user_agent_var = tk.StringVar(value="Default UA")
        ua_label = ttk.Label(self.status_frame, textvariable=self.user_agent_var, anchor=tk.W, width=30)
        ua_label.pack(side=tk.LEFT, padx=5)
        
        self.progress_var = tk.IntVar()
        self.progress = ttk.Progressbar(
            self.status_frame, 
            variable=self.progress_var, 
            mode='determinate'
        )
        self.progress.pack(side=tk.RIGHT, padx=5, pady=2, fill=tk.Y)

    def setup_bindings(self):
        """Setup keyboard and UI bindings"""
        # Notebook tab change event
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_change)
        
        # Bind window events
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Bind keyboard shortcuts
        self.root.bind("<Control-f>", lambda e: self.url_entry.focus())
        self.root.bind("<Control-r>", lambda e: self.start_fetching())
        self.root.bind("<Control-s>", lambda e: self.save_report())
        self.root.bind("<Control-q>", lambda e: self.on_closing())

    def create_scrolled_text(self, parent):
        """Create a scrolled text widget"""
        text = scrolledtext.ScrolledText(
            parent,
            wrap=tk.WORD,
            font=('Consolas', 10),
            undo=True,
            maxundo=-1
        )
        text.pack(fill=tk.BOTH, expand=True)
        return text

    def on_tab_change(self, event):
        """Handle tab change events"""
        tab = self.notebook.tab(self.notebook.select(), "text")
        if tab == "Images" and self.images:
            self.update_image_display()

    def on_canvas_configure(self, event):
        """Handle canvas resize events"""
        self.image_canvas.configure(scrollregion=self.image_canvas.bbox("all"))

    def on_gallery_click(self, event):
        """Handle gallery image clicks"""
        item = self.gallery_canvas.find_closest(event.x, event.y)
        if item:
            tags = self.gallery_canvas.gettags(item)
            if tags and tags[0].startswith("img_"):
                try:
                    index = int(tags[0].split("_")[1])
                    if 0 <= index < len(self.images):
                        self.current_image_index = index
                        self.update_image_display()
                except (ValueError, IndexError):
                    pass

    def on_history_select(self, event):
        """Handle history list selection"""
        selection = self.history_listbox.curselection()
        if selection:
            url = self.history_listbox.get(selection[0])
            self.url_var.set(url)

    def on_closing(self):
        """Handle application closing"""
        self.save_settings()
        self.save_history()
        self.root.quit()
        self.root.destroy()

    def start_fetching(self):
        """Start fetching website content"""
        url = self.url_var.get().strip()
        if not url:
            messagebox.showerror("Error", "Please enter a URL")
            return
        
        # Validate URL format
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        self.url_var.set(url)
        self.current_url = url
        self.stop_flag = False
        self.is_fetching = True
        
        # Update UI state
        self.update_ui_state()
        self.status_var.set(f"Fetching {url}...")
        self.progress_var.set(0)
        
        # Add to history
        self.add_to_history(url)
        
        # Start fetching in a separate thread
        thread = threading.Thread(target=self.fetch_website, args=(url,))
        thread.daemon = True
        thread.start()
        
        logger.info(f"Started fetching: {url}")

    def stop_fetching(self):
        """Stop the current fetch operation"""
        self.stop_flag = True
        self.status_var.set("Operation stopped by user")
        self.is_fetching = False
        self.update_ui_state()
        logger.info("Fetching stopped by user")

    def fetch_website(self, url):
        """Fetch website content in a separate thread"""
        try:
            # Check robots.txt if enabled
            if self.respect_robots.get() and not self.can_fetch(url):
                error_msg = f"Blocked by robots.txt: {url}"
                self.root.after(0, self.show_error, error_msg)
                logger.warning(error_msg)
                return
            
            # Apply request delay if configured
            delay = self.request_delay.get()
            if delay > 0:
                time.sleep(delay)
            
            # Prepare headers with optional user-agent rotation
            headers = self.prepare_headers()
            
            # Update status with current user agent
            self.root.after(0, lambda: self.user_agent_var.set(headers['User-Agent'][:30] + "..."))
            
            # Update progress
            self.root.after(0, lambda: self.progress_var.set(10))
            
            if self.stop_flag:
                return
                
            # Fetch the page with retry mechanism
            response = self.fetch_with_retry(
                url, 
                headers=headers, 
                timeout=10,
                allow_redirects=self.follow_redirects.get(),
                verify=self.verify_ssl.get()
            )
            
            if response is None:
                error_msg = f"Failed to fetch {url} after {self.retry_attempts.get()} attempts"
                self.root.after(0, self.show_error, error_msg)
                logger.error(error_msg)
                return
            
            # Update progress
            self.root.after(0, lambda: self.progress_var.set(30))
            
            if self.stop_flag:
                return
                
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Update progress
            self.root.after(0, lambda: self.progress_var.set(50))
            
            # Extract headings
            headings = self.extract_headings(soup)
            
            # Extract links
            links = self.extract_links(soup, url)
            
            # Extract images
            images = self.extract_images(soup, url)
            
            # Extract metadata
            metadata = self.extract_metadata(soup) if self.extract_metadata.get() else []
            
            # Extract API requests
            api_requests = self.extract_api_requests(response.text, url)
            
            # Extract structured data
            structured_data = self.extract_structured_data(soup)
            
            # Calculate statistics
            stats = self.calculate_stats(soup, response, len(headings), len(links), len(images))
            
            # Update progress
            self.root.after(0, lambda: self.progress_var.set(80))
            
            # Update UI in the main thread
            self.root.after(0, self.update_results, headings, links, images, response.text, stats, metadata, api_requests, structured_data)
            
            logger.info(f"Successfully fetched: {url}")
            
        except Exception as e:
            error_msg = f"An unexpected error occurred: {str(e)}"
            self.root.after(0, self.show_error, error_msg)
            logger.exception("Unexpected error during fetching")
        finally:
            self.root.after(0, self.on_fetch_complete)

    def prepare_headers(self):
        """Prepare headers with optional user-agent rotation"""
        headers = {
            'User-Agent': self.user_agent_rotator.random if self.rotate_user_agent.get() else 
                         'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        return headers

    def get_next_proxy(self):
        """Get the next proxy from the list"""
        if not self.proxies or not self.use_proxies.get():
            return None
            
        proxy = self.proxies[self.current_proxy_index]
        self.current_proxy_index = (self.current_proxy_index + 1) % len(self.proxies)
        
        # Update proxy status
        self.root.after(0, lambda: self.proxy_status_var.set(f"Proxy: {proxy[:20]}..."))
        
        return {
            'http': proxy,
            'https': proxy
        }

    def fetch_with_retry(self, url, **kwargs):
        """Fetch a URL with retry mechanism"""
        max_attempts = self.retry_attempts.get() + 1  # +1 for the initial attempt
        last_exception = None
        
        for attempt in range(max_attempts):
            if self.stop_flag:
                return None
                
            try:
                # Get proxy for this attempt if enabled
                proxies = self.get_next_proxy()
                
                # Make the request
                response = requests.get(
                    url, 
                    proxies=proxies,
                    **kwargs
                )
                response.raise_for_status()
                return response
                
            except Exception as e:
                last_exception = e
                logger.warning(f"Attempt {attempt + 1} failed: {str(e)}")
                
                # Wait before retrying (exponential backoff)
                if attempt < max_attempts - 1:
                    sleep_time = 2 ** attempt  # Exponential backoff: 1, 2, 4, 8 seconds
                    time.sleep(sleep_time)
        
        logger.error(f"All {max_attempts} attempts failed for {url}")
        return None

    def can_fetch(self, url):
        """Check if we're allowed to fetch this URL according to robots.txt"""
        try:
            parsed_url = urlparse(url)
            base_url = f"{parsed_url.scheme}://{parsed_url.netloc}"
            robots_url = f"{base_url}/robots.txt"
            
            # Use cached parser if available
            if base_url not in self.robots_parsers:
                rp = RobotFileParser()
                rp.set_url(robots_url)
                
                # Try to read robots.txt with timeout
                try:
                    rp.read()
                except Exception as e:
                    logger.warning(f"Could not read robots.txt from {robots_url}: {e}")
                    # If we can't read robots.txt, assume we're allowed to fetch
                    return True
                
                self.robots_parsers[base_url] = rp
            
            # Check if we can fetch this specific URL
            return self.robots_parsers[base_url].can_fetch("*", url)
            
        except Exception as e:
            logger.error(f"Error checking robots.txt: {e}")
            # If there's any error, assume we're allowed to fetch
            return True

    def extract_headings(self, soup):
        """Extract all headings from the page"""
        headings = []
        for i in range(1, 7):
            for heading in soup.find_all(f'h{i}'):
                headings.append(f"H{i}: {heading.get_text().strip()}")
        return headings

    def extract_links(self, soup, base_url):
        """Extract all links from the page"""
        links = []
        for link in soup.find_all('a', href=True):
            full_url = urljoin(base_url, link['href'])
            link_text = link.get_text().strip()
            if not link_text:
                link_text = "[No Text]"
            
            # Classify links by type
            link_type = "Internal" if base_url in full_url else "External"
            links.append(f"{link_type}: {link_text} -> {full_url}")
        return links

    def extract_images(self, soup, base_url):
        """Extract all images from the page"""
        images = []
        for img in soup.find_all('img', src=True):
            img_url = urljoin(base_url, img['src'])
            alt_text = img.get('alt', 'No alt text')
            images.append({
                'url': img_url,
                'alt': alt_text,
                'data': None
            })
        return images

    def extract_metadata(self, soup):
        """Extract metadata from the page"""
        metadata = []
        
        # Title
        title = soup.find('title')
        if title:
            metadata.append(f"Title: {title.get_text()}")
        
        # Meta tags
        for meta in soup.find_all('meta'):
            name = meta.get('name', meta.get('property', ''))
            content = meta.get('content', '')
            if name and content:
                metadata.append(f"{name}: {content}")
        
        return metadata

    def extract_api_requests(self, html, base_url):
        """Extract potential API requests from JavaScript code"""
        api_patterns = [
            r'fetch\(["\'](.*?)["\']\)',
            r'axios\.get\(["\'](.*?)["\']\)',
            r'\.ajax\([^)]*url["\']?:\s*["\'](.*?)["\']',
            r'https?://[^"\'\s<>]*/api/[^"\'\s<>]*',
            r'https?://[^"\'\s<>]*/json/[^"\'\s<>]*',
        ]
        
        api_requests = set()
        
        for pattern in api_patterns:
            matches = re.findall(pattern, html, re.IGNORECASE)
            for match in matches:
                # Convert to absolute URL if relative
                full_url = urljoin(base_url, match)
                api_requests.add(full_url)
        
        return list(api_requests)

    def extract_structured_data(self, soup):
        """Extract structured data (JSON-LD, Microdata, etc.)"""
        structured_data = []
        
        # Extract JSON-LD data
        json_ld_scripts = soup.find_all('script', type='application/ld+json')
        for script in json_ld_scripts:
            try:
                data = json.loads(script.string)
                structured_data.append("JSON-LD: " + json.dumps(data, indent=2))
            except:
                structured_data.append("JSON-LD: Invalid JSON")
        
        # Extract Open Graph data
        og_data = {}
        for meta in soup.find_all('meta', property=re.compile(r'^og:')):
            og_data[meta['property']] = meta.get('content', '')
        
        if og_data:
            structured_data.append("Open Graph: " + json.dumps(og_data, indent=2))
        
        # Extract Twitter Card data
        twitter_data = {}
        for meta in soup.find_all('meta', property=re.compile(r'^twitter:')):
            twitter_data[meta['property']] = meta.get('content', '')
        
        if twitter_data:
            structured_data.append("Twitter Cards: " + json.dumps(twitter_data, indent=2))
        
        return structured_data

    def calculate_stats(self, soup, response, heading_count, link_count, image_count):
        """Calculate statistics about the page"""
        stats = []
        stats.append(f"Fetch Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        stats.append(f"URL: {response.url}")
        stats.append(f"Status Code: {response.status_code} ({responses.get(response.status_code, 'Unknown')})")
        stats.append(f"Content Length: {len(response.text):,} characters")
        stats.append(f"Encoding: {response.encoding}")
        
        # Response time (approximate)
        stats.append(f"Response Time: ~{response.elapsed.total_seconds():.2f} seconds")
        
        stats.append(f"Headings Found: {heading_count}")
        stats.append(f"Links Found: {link_count}")
        stats.append(f"Images Found: {image_count}")
        
        # Count paragraphs
        paragraph_count = len(soup.find_all('p'))
        stats.append(f"Paragraphs Found: {paragraph_count}")
        
        # Count divs
        div_count = len(soup.find_all('div'))
        stats.append(f"Div Elements: {div_count}")
        
        # Count scripts
        script_count = len(soup.find_all('script'))
        stats.append(f"Scripts: {script_count}")
        
        # Count styles
        style_count = len(soup.find_all('style'))
        stats.append(f"Style Blocks: {style_count}")
        
        return stats

    def update_results(self, headings, links, images, content, stats, metadata, api_requests, structured_data):
        """Update the UI with the fetched results"""
        # Update headings tab
        self.headings_text.delete(1.0, tk.END)
        self.headings_text.insert(tk.END, "\n".join(headings) if headings else "No headings found")
        
        # Update links tab
        self.links_text.delete(1.0, tk.END)
        self.links_text.insert(tk.END, "\n".join(links) if links else "No links found")
        
        # Update images
        self.images = images
        self.current_image_index = 0
        self.update_image_display()
        
        # Update content tab
        self.content_text.delete(1.0, tk.END)
        self.content_text.insert(tk.END, content)
        
        # Update stats tab
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(tk.END, "\n".join(stats))
        
        # Update metadata tab
        self.metadata_text.delete(1.0, tk.END)
        self.metadata_text.insert(tk.END, "\n".join(metadata) if metadata else "No metadata found")
        
        # Update API requests tab
        self.api_text.delete(1.0, tk.END)
        self.api_text.insert(tk.END, "\n".join(api_requests) if api_requests else "No API requests detected")
        
        # Update structured data tab
        self.structured_text.delete(1.0, tk.END)
        self.structured_text.insert(tk.END, "\n".join(structured_data) if structured_data else "No structured data found")
        
        # Update raw HTML tab
        self.raw_text.delete(1.0, tk.END)
        self.raw_text.insert(tk.END, content)
        
        self.status_var.set(f"Finished fetching {self.url_var.get()}")
        self.progress_var.set(100)

    def update_image_display(self):
        """Update the image display"""
        if not self.images:
            self.image_canvas.delete("all")
            self.image_canvas.create_text(
                self.image_canvas.winfo_width() // 2,
                self.image_canvas.winfo_height() // 2,
                text="No images found",
                font=('Segoe UI', 12)
            )
            self.image_info.config(text="Image 0 of 0")
            self.update_gallery()
            return
        
        img_data = self.images[self.current_image_index]
        
        # Try to load the image
        try:
            response = requests.get(img_data['url'], timeout=5)
            img = Image.open(io.BytesIO(response.content))
            
            # Store image data
            img_data['data'] = img
            img_data['size'] = img.size
            img_data['format'] = img.format
            
            # Resize if too large
            max_size = (800, 600)
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            # Convert to PhotoImage
            photo = ImageTk.PhotoImage(img)
            
            # Clear canvas and display image
            self.image_canvas.delete("all")
            self.image_canvas.create_image(
                0, 0, 
                anchor=tk.NW, 
                image=photo,
                tags="main_image"
            )
            self.image_canvas.image = photo  # Keep a reference
            
            # Update scroll region
            self.image_canvas.configure(scrollregion=self.image_canvas.bbox("all"))
            
        except Exception as e:
            self.image_canvas.delete("all")
            self.image_canvas.create_text(
                self.image_canvas.winfo_width() // 2,
                self.image_canvas.winfo_height() // 2,
                text=f"Error loading image: {str(e)}",
                font=('Segoe UI', 12),
                fill='red'
            )
        
        # Update image info
        size_info = f"{img_data.get('size', (0, 0))[0]}x{img_data.get('size', (0, 0))[1]}" if img_data.get('size') else "Unknown size"
        self.image_info.config(
            text=f"Image {self.current_image_index + 1} of {len(self.images)}: {img_data['alt']} - {size_info} - {img_data['url']}"
        )
        
        # Update gallery
        self.update_gallery()

    def update_gallery(self):
        """Update the image gallery"""
        self.gallery_canvas.delete("all")
        
        if not self.images:
            return
            
        x = 10
        for i, img_data in enumerate(self.images):
            # Create thumbnail
            try:
                if img_data.get('data'):
                    thumb = img_data['data'].copy()
                    thumb.thumbnail((60, 60), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(thumb)
                    
                    # Draw border for current image
                    if i == self.current_image_index:
                        self.gallery_canvas.create_rectangle(
                            x-2, 8, x+62, 72,
                            outline=self.accent_color,
                            width=2,
                            tags=f"border_{i}"
                        )
                    
                    # Add image to gallery
                    self.gallery_canvas.create_image(
                        x+30, 40,
                        image=photo,
                        tags=f"img_{i}"
                    )
                    # Keep reference to avoid garbage collection
                    if not hasattr(self, 'gallery_images'):
                        self.gallery_images = []
                    self.gallery_images.append(photo)
                    
                    x += 70
            except Exception as e:
                logger.error(f"Error creating thumbnail: {e}")
        
        # Update scroll region
        self.gallery_canvas.configure(scrollregion=self.gallery_canvas.bbox("all"))

    def prev_image(self):
        """Show previous image"""
        if self.images and self.current_image_index > 0:
            self.current_image_index -= 1
            self.update_image_display()

    def next_image(self):
        """Show next image"""
        if self.images and self.current_image_index < len(self.images) - 1:
            self.current_image_index += 1
            self.update_image_display()

    def save_image(self):
        """Save the current image to file"""
        if not self.images:
            return
            
        img_data = self.images[self.current_image_index]
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[
                ("PNG files", "*.png"), 
                ("JPEG files", "*.jpg"), 
                ("All files", "*.*")
            ],
            title="Save Image As"
        )
        
        if file_path:
            try:
                response = requests.get(img_data['url'], timeout=10)
                with open(file_path, 'wb') as f:
                    f.write(response.content)
                messagebox.showinfo("Success", f"Image saved to {file_path}")
                logger.info(f"Image saved to: {file_path}")
            except Exception as e:
                error_msg = f"Failed to save image: {str(e)}"
                messagebox.showerror("Error", error_msg)
                logger.error(error_msg)

    def open_original_image(self):
        """Open the current image in default browser"""
        if not self.images:
            return
            
        img_data = self.images[self.current_image_index]
        webbrowser.open(img_data['url'])

    def copy_text(self, text_widget):
        """Copy text from a text widget to clipboard"""
        text = text_widget.get(1.0, tk.END)
        if text.strip():
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.status_var.set("Text copied to clipboard")

    def save_text(self, text_widget):
        """Save text from a text widget to file"""
        text = text_widget.get(1.0, tk.END)
        if not text.strip():
            messagebox.showwarning("Warning", "No text to save")
            return
            
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            title="Save Text As"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(text)
                messagebox.showinfo("Success", f"Text saved to {file_path}")
                logger.info(f"Text saved to: {file_path}")
            except Exception as e:
                error_msg = f"Failed to save text: {str(e)}"
                messagebox.showerror("Error", error_msg)
                logger.error(error_msg)

    def save_report(self):
        """Save a comprehensive report"""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[
                ("Text files", "*.txt"), 
                ("JSON files", "*.json"),
                ("CSV files", "*.csv"),
                ("All files", "*.*")
            ],
            title="Save Report As"
        )
        
        if not file_path:
            return
            
        try:
            ext = os.path.splitext(file_path)[1].lower()
            
            if ext == '.json':
                self.save_json_report(file_path)
            elif ext == '.csv':
                self.save_csv_report(file_path)
            else:
                self.save_text_report(file_path)
                
            messagebox.showinfo("Success", f"Report saved to {file_path}")
            logger.info(f"Report saved to: {file_path}")
        except Exception as e:
            error_msg = f"Failed to save report: {str(e)}"
            messagebox.showerror("Error", error_msg)
            logger.error(error_msg)

    def save_text_report(self, file_path):
        """Save report as text"""
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(f"Website Content Report\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"URL: {self.url_var.get()}\n")
            f.write("\n" + "="*50 + "\n")
            
            f.write("\nHEADINGS:\n")
            f.write(self.headings_text.get(1.0, tk.END))
            
            f.write("\nLINKS:\n")
            f.write(self.links_text.get(1.0, tk.END))
            
            f.write("\nSTATISTICS:\n")
            f.write(self.stats_text.get(1.0, tk.END))
            
            f.write("\nMETADATA:\n")
            f.write(self.metadata_text.get(1.0, tk.END))
            
            f.write("\nAPI REQUESTS:\n")
            f.write(self.api_text.get(1.0, tk.END))
            
            f.write("\nSTRUCTURED DATA:\n")
            f.write(self.structured_text.get(1.0, tk.END))

    def save_json_report(self, file_path):
        """Save report as JSON"""
        report = {
            "url": self.url_var.get(),
            "generated": datetime.now().isoformat(),
            "headings": self.headings_text.get(1.0, tk.END).splitlines(),
            "links": self.links_text.get(1.0, tk.END).splitlines(),
            "statistics": self.stats_text.get(1.0, tk.END).splitlines(),
            "metadata": self.metadata_text.get(1.0, tk.END).splitlines(),
            "api_requests": self.api_text.get(1.0, tk.END).splitlines(),
            "structured_data": self.structured_text.get(1.0, tk.END).splitlines(),
            "images": [
                {
                    "url": img['url'],
                    "alt": img['alt'],
                    "size": img.get('size', 'Unknown')
                }
                for img in self.images
            ]
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

    def save_csv_report(self, file_path):
        """Save report as CSV"""
        with open(file_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Write headers
            writer.writerow(["Website Content Report"])
            writer.writerow(["Generated", datetime.now().isoformat()])
            writer.writerow(["URL", self.url_var.get()])
            writer.writerow([])
            
            # Write headings
            writer.writerow(["HEADINGS"])
            for heading in self.headings_text.get(1.0, tk.END).splitlines():
                writer.writerow([heading])
            writer.writerow([])
            
            # Write links
            writer.writerow(["LINKS"])
            for link in self.links_text.get(1.0, tk.END).splitlines():
                writer.writerow([link])
            writer.writerow([])
            
            # Write statistics
            writer.writerow(["STATISTICS"])
            for stat in self.stats_text.get(1.0, tk.END).splitlines():
                writer.writerow([stat])
            
            # Write API requests
            writer.writerow(["API REQUESTS"])
            for api in self.api_text.get(1.0, tk.END).splitlines():
                writer.writerow([api])

    def clear_all(self):
        """Clear all content"""
        self.headings_text.delete(1.0, tk.END)
        self.links_text.delete(1.0, tk.END)
        self.content_text.delete(1.0, tk.END)
        self.stats_text.delete(1.0, tk.END)
        self.metadata_text.delete(1.0, tk.END)
        self.raw_text.delete(1.0, tk.END)
        self.api_text.delete(1.0, tk.END)
        self.structured_text.delete(1.0, tk.END)
        self.image_canvas.delete("all")
        self.gallery_canvas.delete("all")
        self.image_info.config(text="No images found")
        self.images = []
        self.current_image_index = 0
        self.status_var.set("All content cleared")
        self.proxy_status_var.set("No Proxy")
        self.user_agent_var.set("Default UA")
        logger.info("All content cleared")

    def update_ui_state(self):
        """Update UI state based on fetching status"""
        state = tk.NORMAL if not self.is_fetching else tk.DISABLED
        
        for child in self.left_panel.winfo_children():
            if isinstance(child, ttk.Button) and "Stop" not in child.cget("text"):
                child.config(state=state)
            elif isinstance(child, ttk.Combobox):
                child.config(state=state)
            elif isinstance(child, ttk.Checkbutton):
                child.config(state=state)

    def on_fetch_complete(self):
        """Handle fetch completion"""
        self.is_fetching = False
        self.update_ui_state()

    def show_error(self, message):
        """Show error message"""
        messagebox.showerror("Error", message)
        self.status_var.set("Error occurred")
        self.progress_var.set(0)

    def add_to_history(self, url):
        """Add URL to history"""
        if url in self.history:
            self.history.remove(url)
        self.history.insert(0, url)
        
        # Keep only the last 20 URLs
        self.history = self.history[:20]
        
        # Update UI
        self.update_history_list()
        self.url_entry.config(values=self.history)

    def update_history_list(self):
        """Update the history listbox"""
        self.history_listbox.delete(0, tk.END)
        for url in self.history:
            self.history_listbox.insert(tk.END, url)

    def load_history(self):
        """Load history from file"""
        try:
            if os.path.exists('history.json'):
                with open('history.json', 'r') as f:
                    self.history = json.load(f)
        except:
            self.history = []

    def save_history(self):
        """Save history to file"""
        try:
            with open('history.json', 'w') as f:
                json.dump(self.history, f)
        except Exception as e:
            logger.error(f"Failed to save history: {e}")

    def load_settings(self):
        """Load settings from file"""
        try:
            if os.path.exists('settings.json'):
                with open('settings.json', 'r') as f:
                    return json.load(f)
        except:
            return {}
        return {}

    def save_settings(self):
        """Save settings to file"""
        try:
            with open('settings.json', 'w') as f:
                json.dump(self.settings, f)
        except Exception as e:
            logger.error(f"Failed to save settings: {e}")

    def load_proxies(self):
        """Load proxies from file"""
        try:
            proxy_file = self.proxy_file_var.get() if hasattr(self, 'proxy_file_var') else 'proxies.txt'
            if os.path.exists(proxy_file):
                with open(proxy_file, 'r') as f:
                    proxies = [line.strip() for line in f if line.strip()]
                    logger.info(f"Loaded {len(proxies)} proxies from {proxy_file}")
                    return proxies
        except Exception as e:
            logger.error(f"Failed to load proxies: {e}")
        return []

    def load_proxies_from_file(self):
        """Load proxies from the specified file"""
        self.proxies = self.load_proxies()
        message = f"Loaded {len(self.proxies)} proxies from {self.proxy_file_var.get()}"
        messagebox.showinfo("Proxies Loaded", message)
        self.status_var.set(message)

def main():
    """Main application entry point"""
    # Create and run the application
    root = tk.Tk()
    app = ModernWebsiteFetcher(root)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
    except Exception as e:
        logger.exception("Unexpected error in main loop")
        messagebox.showerror("Fatal Error", f"An unexpected error occurred: {str(e)}")
    finally:
        # Cleanup
        app.on_closing()

if __name__ == "__main__":
    main()
import tkinter as tk
from tkinter import Listbox, ttk, messagebox
import requests
import webbrowser
import json
import os
from datetime import datetime

# -------------------------
# Search Engine Configuration
# -------------------------
SEARCH_ENGINES = {
    "Google": "https://www.google.com/search?q=",
    "DuckDuckGo": "https://duckduckgo.com/?q=",
    "Bing": "https://www.bing.com/search?q=",
    "Yahoo": "https://search.yahoo.com/search?p=",
    "Brave": "https://search.brave.com/search?q=",
}

# -------------------------
# Google Autocomplete API
# -------------------------
class GoogleAutoComplete:
    @staticmethod
    def get_suggestions(prefix):
        if not prefix:
            return []
        url = f"http://suggestqueries.google.com/complete/search?client=firefox&q={prefix}"
        try:
            response = requests.get(url, timeout=2)
            return response.json()[1][:10]
        except Exception:
            return []

# -------------------------
# Search History Manager
# -------------------------
class SearchHistory:
    def __init__(self, history_file="search_history.json"):
        self.history_file = history_file
        self.history = self.load_history()
    
    def load_history(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_history(self):
        try:
            with open(self.history_file, 'w') as f:
                json.dump(self.history[-100:], f, indent=2)  # Keep last 100 searches
        except Exception as e:
            print(f"Error saving history: {e}")
    
    def add_search(self, query):
        if query and query.strip():
            entry = {
                "query": query.strip(),
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            # Remove duplicate if exists
            self.history = [h for h in self.history if h.get("query") != query.strip()]
            self.history.append(entry)
            self.save_history()
    
    def get_recent_searches(self, limit=10):
        return [h.get("query") for h in reversed(self.history[-limit:])]
    
    def clear_history(self):
        self.history = []
        self.save_history()
    
    def search_history(self, prefix):
        """Search through history for matching queries"""
        if not prefix:
            return []
        prefix_lower = prefix.lower()
        matches = [h.get("query") for h in reversed(self.history) 
                   if prefix_lower in h.get("query", "").lower()]
        return matches[:5]  # Return top 5 matches

# -------------------------
# Enhanced Premium GUI
# -------------------------
class AutoCompleteGUI:
    def __init__(self, master):
        self.master = master
        master.title("Search System Pro+")
        master.geometry("600x700")
        master.minsize(500, 600)

        # --- Color Palette ---
        self.bg_deep = "#0f172a"
        self.bg_card = "#1e293b"
        self.bg_hover = "#2d3748"
        self.text_glow = "#38bdf8"
        self.text_white = "#f8fafc"
        self.text_muted = "#94a3b8"
        self.accent_blue = "#2563eb"
        self.accent_green = "#10b981"
        self.accent_red = "#ef4444"

        master.configure(bg=self.bg_deep)
        
        # Initialize search history
        self.search_history = SearchHistory()
        
        # Current search engine
        self.current_engine = tk.StringVar(value="Google")
        
        # Search mode (autocomplete or history)
        self.search_mode = "autocomplete"
        
        self.create_ui()
        self.setup_keyboard_shortcuts()

    def create_ui(self):
        # Header
        header = tk.Frame(self.master, bg=self.bg_deep, pady=20)
        header.pack(fill="x")

        tk.Label(
            header,
            text="🔍 Autocomplete Search System",
            font=("Segoe UI", 20, "bold"),
            bg=self.bg_deep,
            fg=self.text_glow
        ).pack()

        tk.Label(
            header,
            text="Intelligent search with history and multiple engines",
            font=("Segoe UI", 9),
            bg=self.bg_deep,
            fg=self.text_muted
        ).pack(pady=(5, 0))

        # Search Engine Selector
        engine_frame = tk.Frame(self.master, bg=self.bg_deep, padx=40)
        engine_frame.pack(fill="x", pady=(10, 0))

        tk.Label(
            engine_frame,
            text="SEARCH ENGINE",
            font=("Consolas", 9, "bold"),
            bg=self.bg_deep,
            fg=self.text_muted
        ).pack(anchor="w", pady=(0, 5))

        engine_selector_frame = tk.Frame(engine_frame, bg=self.bg_card)
        engine_selector_frame.pack(fill="x", pady=(0, 10))

        for engine in SEARCH_ENGINES.keys():
            rb = tk.Radiobutton(
                engine_selector_frame,
                text=engine,
                variable=self.current_engine,
                value=engine,
                bg=self.bg_card,
                fg=self.text_white,
                selectcolor=self.bg_deep,
                activebackground=self.bg_card,
                activeforeground=self.text_glow,
                font=("Segoe UI", 9),
                cursor="hand2"
            )
            rb.pack(side="left", padx=8, pady=8)

        # Search Input
        search_frame = tk.Frame(self.master, bg=self.bg_deep, padx=40)
        search_frame.pack(fill="x")

        tk.Label(
            search_frame,
            text="ENTER QUERY",
            font=("Consolas", 9, "bold"),
            bg=self.bg_deep,
            fg=self.text_muted
        ).pack(anchor="w", pady=(0, 5))

        input_container = tk.Frame(search_frame, bg=self.bg_deep)
        input_container.pack(fill="x")

        self.entry = tk.Entry(
            input_container,
            font=("Segoe UI", 13),
            relief="flat",
            bg=self.bg_card,
            fg=self.text_white,
            insertbackground=self.text_glow,
            highlightthickness=2,
            highlightbackground="#334155",
            highlightcolor=self.text_glow
        )
        self.entry.pack(side="left", fill="x", expand=True, ipady=12)
        self.entry.bind("<KeyRelease>", self.update_suggestions)
        self.entry.bind("<Return>", self.search_from_entry)
        self.entry.bind("<Down>", self.focus_listbox)
        self.entry.focus()

        # Search button
        search_btn = tk.Button(
            input_container,
            text="🔍",
            command=lambda: self.search_from_entry(None),
            bg=self.accent_blue,
            fg=self.text_white,
            activebackground=self.accent_green,
            activeforeground=self.text_white,
            relief="flat",
            font=("Segoe UI", 14),
            cursor="hand2",
            width=3
        )
        search_btn.pack(side="left", padx=(10, 0), ipady=10)

        # Mode Toggle Frame
        mode_frame = tk.Frame(search_frame, bg=self.bg_deep)
        mode_frame.pack(fill="x", pady=(10, 0))

        self.mode_label = tk.Label(
            mode_frame,
            text="Mode: Autocomplete",
            font=("Consolas", 9),
            bg=self.bg_deep,
            fg=self.accent_green
        )
        self.mode_label.pack(side="left")

        tk.Label(
            mode_frame,
            text="Press Tab to toggle",
            font=("Consolas", 8),
            bg=self.bg_deep,
            fg=self.text_muted
        ).pack(side="left", padx=(10, 0))

        # Suggestions List
        results_frame = tk.Frame(self.master, bg=self.bg_deep, padx=40)
        results_frame.pack(fill="both", expand=True, pady=15)

        self.listbox = Listbox(
            results_frame,
            font=("Segoe UI", 11),
            relief="flat",
            bg=self.bg_card,
            fg=self.text_white,
            selectbackground=self.accent_blue,
            selectforeground="white",
            highlightthickness=0,
            activestyle="none",
            bd=0
        )
        self.listbox.pack(side="left", fill="both", expand=True)

        # Scrollbar
        scrollbar = tk.Scrollbar(
            results_frame,
            orient="vertical",
            command=self.listbox.yview,
            bg=self.bg_card,
            troughcolor=self.bg_deep,
            activebackground=self.accent_blue,
            width=12
        )
        scrollbar.pack(side="right", fill="y")
        self.listbox.config(yscrollcommand=scrollbar.set)

        self.listbox.bind("<<ListboxSelect>>", self.select_suggestion)
        self.listbox.bind("<Double-Button-1>", self.search_selected)
        self.listbox.bind("<Return>", self.search_selected)
        self.listbox.bind("<Up>", self.listbox_up)
        self.listbox.bind("<Down>", self.listbox_down)

        # Stats Frame
        stats_frame = tk.Frame(self.master, bg=self.bg_deep, padx=40)
        stats_frame.pack(fill="x", pady=(0, 10))

        self.stats_label = tk.Label(
            stats_frame,
            text=f"Total searches: {len(self.search_history.history)}",
            font=("Consolas", 9),
            bg=self.bg_deep,
            fg=self.text_muted
        )
        self.stats_label.pack(anchor="w")

        # Footer Buttons
        footer = tk.Frame(self.master, bg=self.bg_deep, pady=15, padx=40)
        footer.pack(fill="x")

        buttons = [
            ("🗑️ CLEAR", self.clear_search, self.text_muted),
            ("📜 HISTORY", self.show_history, self.accent_blue),
            ("❌ CLEAR HISTORY", self.clear_all_history, self.accent_red),
            ("ℹ️ HELP", self.show_help, self.accent_green),
        ]

        for text, command, color in buttons:
            tk.Button(
                footer,
                text=text,
                command=command,
                bg=self.bg_card,
                fg=color,
                activebackground=self.bg_hover,
                activeforeground=self.text_glow,
                relief="flat",
                font=("Consolas", 9, "bold"),
                cursor="hand2",
                padx=12,
                pady=8
            ).pack(side="left", padx=5)

    def setup_keyboard_shortcuts(self):
        """Setup keyboard shortcuts"""
        self.master.bind("<Escape>", lambda e: self.clear_search())
        self.master.bind("<Control-h>", lambda e: self.show_history())
        self.master.bind("<Control-k>", lambda e: self.entry.focus())
        self.master.bind("<Tab>", self.toggle_search_mode)
        self.master.bind("<F1>", lambda e: self.show_help())

    def toggle_search_mode(self, event):
        """Toggle between autocomplete and history search"""
        if self.search_mode == "autocomplete":
            self.search_mode = "history"
            self.mode_label.config(text="Mode: History Search", fg=self.accent_blue)
        else:
            self.search_mode = "autocomplete"
            self.mode_label.config(text="Mode: Autocomplete", fg=self.accent_green)
        
        self.update_suggestions(None)
        return "break"  # Prevent default tab behavior

    def focus_listbox(self, event):
        """Move focus to listbox"""
        if self.listbox.size() > 0:
            self.listbox.focus()
            self.listbox.selection_clear(0, tk.END)
            self.listbox.selection_set(0)
            self.listbox.activate(0)
        return "break"

    def listbox_up(self, event):
        """Handle up arrow in listbox"""
        selection = self.listbox.curselection()
        if selection and selection[0] == 0:
            self.entry.focus()
            return "break"

    def listbox_down(self, event):
        """Handle down arrow in listbox"""
        selection = self.listbox.curselection()
        if selection and selection[0] == self.listbox.size() - 1:
            return "break"

    def update_suggestions(self, event):
        """Update suggestions based on current mode"""
        prefix = self.entry.get().strip()
        self.listbox.delete(0, tk.END)

        if not prefix:
            # Show recent searches when input is empty
            recent = self.search_history.get_recent_searches(10)
            if recent:
                self.listbox.insert(tk.END, "  📌 RECENT SEARCHES")
                for s in recent:
                    self.listbox.insert(tk.END, f"  🕒  {s}")
            return

        suggestions = []
        
        if self.search_mode == "history":
            # History search mode
            suggestions = self.search_history.search_history(prefix)
            if suggestions:
                self.listbox.insert(tk.END, "  📜 FROM HISTORY")
                for s in suggestions:
                    self.listbox.insert(tk.END, f"  🕒  {s}")
        else:
            # Autocomplete mode
            # First add matching history items
            history_matches = self.search_history.search_history(prefix)
            if history_matches:
                self.listbox.insert(tk.END, "  📜 FROM HISTORY")
                for s in history_matches[:3]:
                    self.listbox.insert(tk.END, f"  🕒  {s}")
            
            # Then add autocomplete suggestions
            auto_suggestions = GoogleAutoComplete.get_suggestions(prefix)
            if auto_suggestions:
                if history_matches:
                    self.listbox.insert(tk.END, "  ───────────────")
                self.listbox.insert(tk.END, "  💡 SUGGESTIONS")
                for s in auto_suggestions:
                    self.listbox.insert(tk.END, f"  ›  {s}")

    def select_suggestion(self, event):
        """Handle suggestion selection"""
        selection = self.listbox.curselection()
        if selection:
            text = self.listbox.get(selection[0])
            # Skip header rows
            if text.startswith("  📌") or text.startswith("  📜") or text.startswith("  💡") or text.startswith("  ───"):
                return
            
            # Clean up the text
            text = text.replace("  ›  ", "").replace("  🕒  ", "").strip()
            self.entry.delete(0, tk.END)
            self.entry.insert(0, text)
            self.entry.focus()

    def open_in_search_engine(self, query):
        """Open query in selected search engine"""
        if query:
            engine_url = SEARCH_ENGINES.get(self.current_engine.get())
            url = f"{engine_url}{query.replace(' ', '+')}"
            webbrowser.open(url)
            self.search_history.add_search(query)
            self.update_stats()

    def search_selected(self, event):
        """Search the selected item"""
        selection = self.listbox.curselection()
        if selection:
            text = self.listbox.get(selection[0])
            # Skip header rows
            if text.startswith("  📌") or text.startswith("  📜") or text.startswith("  💡") or text.startswith("  ───"):
                return
            
            text = text.replace("  ›  ", "").replace("  🕒  ", "").strip()
            self.open_in_search_engine(text)

    def search_from_entry(self, event):
        """Search from entry field"""
        query = self.entry.get().strip()
        if query:
            self.open_in_search_engine(query)

    def clear_search(self):
        """Clear current search"""
        self.entry.delete(0, tk.END)
        self.listbox.delete(0, tk.END)
        self.entry.focus()
        self.search_mode = "autocomplete"
        self.mode_label.config(text="Mode: Autocomplete", fg=self.accent_green)

    def show_history(self):
        """Show search history in listbox"""
        self.listbox.delete(0, tk.END)
        self.entry.delete(0, tk.END)
        
        history = self.search_history.get_recent_searches(50)
        if history:
            self.listbox.insert(tk.END, "  📜 SEARCH HISTORY (50 most recent)")
            self.listbox.insert(tk.END, "  ═══════════════════════════════")
            for query in history:
                self.listbox.insert(tk.END, f"  🕒  {query}")
        else:
            self.listbox.insert(tk.END, "  No search history available")

    def clear_all_history(self):
        """Clear all search history"""
        if messagebox.askyesno("Clear History", "Are you sure you want to clear all search history?"):
            self.search_history.clear_history()
            self.update_stats()
            self.listbox.delete(0, tk.END)
            self.listbox.insert(tk.END, "  ✓ History cleared successfully")

    def update_stats(self):
        """Update statistics display"""
        self.stats_label.config(text=f"Total searches: {len(self.search_history.history)}")

    def show_help(self):
        """Show keyboard shortcuts and help"""
        help_text = """
KEYBOARD SHORTCUTS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━
Enter       → Search query
Tab         → Toggle search mode
Esc         → Clear search
Ctrl+H      → Show history
Ctrl+K      → Focus search box
F1          → Show this help
↑↓          → Navigate suggestions
Double-click → Search selected

FEATURES:
━━━━━━━━━━━━━━━━━━━━━━━━━━━
• Real-time autocomplete
• Search history tracking
• Multiple search engines
• History search mode
• Recent searches display
        """.strip()
        
        messagebox.showinfo("Help - Search System Pro+", help_text)

# -------------------------
# Run App
# -------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = AutoCompleteGUI(root)
    root.mainloop()
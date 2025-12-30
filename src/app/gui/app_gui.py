"""
AppGUI - Interface principale SIGASC
Gère la fenêtre, la navigation entre pages, la barre de statut
"""

import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from src.utils.logger import setup_logger
from src.services.database.database_manager import DatabaseManager
from src import config
from pathlib import Path
from src.app.gui import theme
try:
    from PIL import Image, ImageTk
except Exception:
    Image = None
    ImageTk = None

# Import des views
from src.app.gui.views.dashboard_view import DashboardView
from src.app.gui.views.import_view import ImportView
from src.app.gui.views.audit_view import AuditView
from src.app.gui.views.analysis_view import AnalysisView
from src.app.gui.views.viz_view import VizView
from src.app.gui.views.scoring_view import ScoringView
from src.app.gui.views.export_view import ExportView
from src.app.gui.views.clients_view import ClientsView
from src.app.gui.views.settings_view import SettingsView
from src.app.gui.views.about_view import AboutView

# Import des widgets
from src.app.gui.widgets.custom_widgets import StatusBar, LoadingOverlay

logger = setup_logger(__name__)


class AppGUI:
    """
    Interface principale de SIGASC
    
    Gère:
    - La fenêtre principale
    - La navigation entre pages (sidebar)
    - La barre de statut
    - Les événements de l'application
    """
    
    def __init__(self, root, db: DatabaseManager):
        """
        Initialise l'interface
        
        Args:
            root: Fenêtre Tkinter (ttk.Window)
            db: DatabaseManager
        """
        self.root = root
        self.db = db
        self.current_view = None
        self.views = {}
        
        logger.info("Initialisation de AppGUI")
        
        # Configurer la fenêtre principale
        self._setup_window()
        
        # Créer l'interface
        self._create_main_layout()
        
        # Initialiser les pages
        self._create_views()

        # UI config (persist theme)
        self._ui_config_path = config.PROJECT_ROOT / "ui_config.json"
        self._load_ui_config()

        # Afficher la première page
        self.show_view("dashboard")
        
        logger.info("✓ AppGUI initialisée")
    
    def _setup_window(self):
        """Configure la fenêtre principale"""
        self.root.title(config.WINDOW_TITLE)
        self.root.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        # Couleur de fond générale
        try:
            self.root.configure(bg=theme.BACKGROUND)
        except Exception:
            pass
        
        # Configurer les colonnes/lignes
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(1, weight=1)
    
    def _create_main_layout(self):
        """Crée la disposition principale: sidebar + content + statusbar"""
        # HEADER (titre + actions)
        header = ttk.Frame(self.root, padding=(10, 8))
        header.grid(row=0, column=1, sticky=EW)
        header.columnconfigure(0, weight=1)

        title = ttk.Label(
            header,
            text="SIGASC",
            font=("Segoe UI", 18, "bold"),
            bootstyle="primary",
        )
        title.grid(row=0, column=0, sticky=W)

        # Theme toggle
        def _toggle_theme():
            try:
                current = self.root.style.theme_use()
                target = "litera" if current != "litera" else "darkly"
                self.root.style.theme_use(target)
                self.status_bar.set_status(f"Thème: {target}")
                try:
                    self._save_ui_config(target)
                except Exception:
                    pass
            except Exception:
                # fallback: no-op
                pass

        theme_btn = ttk.Button(header, text="🌓 Theme", command=_toggle_theme, bootstyle="info-outline")
        theme_btn.grid(row=0, column=1, sticky=E, padx=8)

        # Move sidebar to row 1 now (content uses row 1)
        # ============================================================
        # SIDEBAR (Navigation) avec fond coloré et OMBRE RÉELLE
        # ============================================================
        # Container pour l'ombre de la sidebar
        sidebar_shadow_container = tk.Frame(self.root, bg=theme.BACKGROUND)
        sidebar_shadow_container.grid(row=1, column=0, rowspan=2, sticky=NSEW, padx=5, pady=5)
        
        # Créer les couches d'ombre pour la sidebar
        sidebar_shadow_depth = 4
        for i in range(sidebar_shadow_depth):
            offset = i + 1
            alpha = max(0.01, 0.05 - (i * 0.01))
            shadow_color = f"#{int(200 * alpha):02x}{int(200 * alpha):02x}{int(200 * alpha):02x}"
            
            shadow_frame = tk.Frame(
                sidebar_shadow_container,
                bg=shadow_color,
                relief=tk.FLAT
            )
            shadow_frame.place(
                x=offset, 
                y=offset, 
                relwidth=1.0, 
                relheight=1.0,
                anchor="nw"
            )
            shadow_frame.lower()
        
        # Container avec fond blanc pour la sidebar (avec offset pour l'ombre)
        sidebar_bg = tk.Frame(
            sidebar_shadow_container, 
            bg=theme.SURFACE, 
            width=220,
            relief=tk.FLAT,
            borderwidth=1,
            highlightbackground=theme.BORDER_COLOR,
            highlightthickness=1
        )
        sidebar_bg.pack(fill=tk.BOTH, expand=True, padx=(sidebar_shadow_depth, sidebar_shadow_depth),
                       pady=(sidebar_shadow_depth, sidebar_shadow_depth))
        sidebar_bg.pack_propagate(False)
        
        # Canvas avec scrollbar pour la sidebar
        sidebar_canvas = tk.Canvas(
            sidebar_bg,
            bg=theme.SURFACE,
            highlightthickness=0,
            borderwidth=0,
            width=220
        )
        sidebar_scrollbar = ttk.Scrollbar(
            sidebar_bg,
            orient=tk.VERTICAL,
            command=sidebar_canvas.yview,
            bootstyle="primary-round"
        )
        
        self.sidebar = tk.Frame(sidebar_canvas, bg=theme.SURFACE, width=220)
        
        def update_sidebar_scrollregion(event=None):
            sidebar_canvas.update_idletasks()
            sidebar_canvas.configure(scrollregion=sidebar_canvas.bbox("all"))
        
        self.sidebar.bind("<Configure>", update_sidebar_scrollregion)
        
        sidebar_window = sidebar_canvas.create_window((0, 0), window=self.sidebar, anchor="nw")
        sidebar_canvas.configure(yscrollcommand=sidebar_scrollbar.set)
        
        # Bind mousewheel pour sidebar (seulement quand la souris est sur la sidebar)
        def _on_sidebar_mousewheel(event):
            if event.widget == sidebar_canvas or event.widget == self.sidebar:
                sidebar_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        
        sidebar_canvas.bind("<MouseWheel>", _on_sidebar_mousewheel)
        self.sidebar.bind("<MouseWheel>", _on_sidebar_mousewheel)
        
        sidebar_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sidebar_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Ajuster la largeur du frame scrollable
        def _on_sidebar_canvas_configure(event):
            canvas_width = event.width
            if canvas_width > 0:
                sidebar_canvas.itemconfig(sidebar_window, width=canvas_width)
        sidebar_canvas.bind("<Configure>", _on_sidebar_canvas_configure)
        
        # Titre SIGASC avec style amélioré - BIEN VISIBLE
        title = tk.Label(
            self.sidebar,
            text="SIGASC",
            font=("Segoe UI", 22, "bold"),
            bg=theme.SURFACE,
            fg=theme.PRIMARY_DARK,  # Bleu foncé pour meilleure lisibilité
        )
        # Try to load logo from data/ if present
        logo_path = Path(config.PROJECT_ROOT) / "data" / "logo.jpeg"
        if not logo_path.exists():
            # try png/jpg
            for ext in ("png", "jpg", "jpeg"):
                p = Path(config.PROJECT_ROOT) / "data" / f"logo.{ext}"
                if p.exists():
                    logo_path = p
                    break

        if Image and ImageTk and logo_path.exists():
            try:
                img = Image.open(logo_path)
                img = img.resize((70, 70), Image.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                logo_label = tk.Label(self.sidebar, image=photo, bg=theme.SURFACE)
                logo_label.image = photo
                logo_label.pack(pady=(15, 10))
            except Exception:
                title.pack(pady=(20, 15))
        else:
            title.pack(pady=(20, 15))
        
        # Séparateur coloré
        sep_frame = tk.Frame(self.sidebar, bg=theme.BORDER_COLOR, height=2)
        sep_frame.pack(fill=X, pady=10, padx=10)
        
        # Boutons de navigation avec style amélioré
        self.nav_buttons = {}
        pages = [
            ("dashboard", "🏠 Dashboard", "Vue d'ensemble"),
            ("clients", "👥 Clients", "Gérer les clients"),
            ("import", "📥 Import", "Importer des données"),
            ("audit", "🔍 Audit", "Nettoyage et audit"),
            ("analysis", "📊 Analyse", "Analyses statistiques"),
            ("viz", "📈 Visualisations", "Graphiques"),
            ("scoring", "🎯 Scoring", "Calcul des scores"),
            ("export", "💾 Export", "Exporter les résultats"),
            ("settings", "⚙️ Paramètres", "Configuration"),
            ("about", "ℹ️ À propos", "Informations"),
        ]
        
        for page_key, label, tooltip in pages:
            btn = ttk.Button(
                self.sidebar,
                text=label,
                command=lambda key=page_key: self.show_view(key),
                width=26,
                bootstyle="secondary-outline",
            )
            btn.pack(fill=X, pady=4, padx=10)
            self.nav_buttons[page_key] = btn
        
        # Séparateur coloré
        sep_frame2 = tk.Frame(self.sidebar, bg=theme.BORDER_COLOR, height=2)
        sep_frame2.pack(fill=X, pady=15, padx=10)
        
        # Bouton quitter
        btn_exit = ttk.Button(
            self.sidebar,
            text="🚪 Quitter",
            command=self.root.quit,
            width=26,
            bootstyle="danger",
        )
        btn_exit.pack(fill=X, pady=(0, 10), padx=10)
        
        # ============================================================
        # CONTENT AREA (Pages)
        # ============================================================
        # Container avec fond du thème
        content_bg = tk.Frame(self.root, bg=theme.BACKGROUND)
        content_bg.grid(row=0, column=1, rowspan=2, sticky=NSEW, padx=5, pady=5)
        
        self.content_frame = ttk.Frame(content_bg)
        self.content_frame.pack(fill=tk.BOTH, expand=True)
        self.content_frame.columnconfigure(0, weight=1)
        self.content_frame.rowconfigure(0, weight=1)
        
        # ============================================================
        # STATUS BAR
        # ============================================================
        self.status_bar = StatusBar(self.root)
        self.status_bar.grid(row=2, column=0, columnspan=2, sticky=EW, padx=0, pady=0)
        
        # Mettre à jour les stats
        self._update_stats()
    
    def _create_views(self):
        """Crée toutes les pages de l'application"""
        view_classes = {
            "dashboard": DashboardView,
            "clients": ClientsView,
            "import": ImportView,
            "audit": AuditView,
            "analysis": AnalysisView,
            "viz": VizView,
            "scoring": ScoringView,
            "export": ExportView,
            "settings": SettingsView,
            "about": AboutView,
        }
        
        for view_key, view_class in view_classes.items():
            view = view_class(self.content_frame, controller=self, db=self.db)
            view.grid(row=0, column=0, sticky=NSEW)
            # Masquer la view par défaut pour éviter que plusieurs views
            # soient visibles en superposition après la création.
            view.grid_remove()
            self.views[view_key] = view
        
        logger.info(f"✓ {len(self.views)} views créées")
    
    def show_view(self, view_key: str):
        """
        Affiche une page spécifique
        
        Args:
            view_key: Clé de la page (import, audit, analysis, viz, scoring, export)
        """
        if view_key not in self.views:
            logger.error(f"View {view_key} non trouvée")
            return
        
        # Masquer la view actuelle
        if self.current_view:
            self.current_view.grid_remove()
        
        # Afficher la nouvelle view
        new_view = self.views[view_key]
        new_view.grid()
        new_view.refresh()
        
        self.current_view = new_view
        
        # Mettre en surbrillance le bouton de navigation
        self._highlight_nav_button(view_key)
        
        # Mettre à jour le statut
        self.status_bar.set_status(f"Page: {view_key.upper()}")
        
        logger.info(f"View {view_key} affichée")
    
    def _highlight_nav_button(self, active_key: str):
        """Met en surbrillance le bouton de navigation actif"""
        for key, btn in self.nav_buttons.items():
            try:
                if key == active_key:
                    btn.configure(bootstyle="primary")  # Bouton actif en bleu
                else:
                    btn.configure(bootstyle="secondary-outline")  # Boutons inactifs avec outline
            except Exception:
                # fallback to state change if bootstyle not supported
                if key == active_key:
                    btn.config(state=tk.DISABLED)
                else:
                    btn.config(state=tk.NORMAL)
    
    def _update_stats(self):
        """Met à jour les statistiques de la barre de statut"""
        try:
            stats = self.db.get_stats()
            self.status_bar.set_stats(
                stats["nb_clients"],
                stats["nb_transactions"],
                stats["nb_scores"]
            )
        except Exception as e:
            logger.error(f"Erreur mise à jour stats: {e}")
    
    def refresh_all(self):
        """Rafraîchit toutes les views et les stats"""
        overlay = LoadingOverlay(self.root, text="Actualisation en cours...")
        try:
            overlay.show()
            for view in self.views.values():
                try:
                    view.refresh()
                except Exception:
                    logger.exception("Erreur rafraîchissement view")
            self._update_stats()
        finally:
            overlay.hide()

    def _load_ui_config(self):
        """Charge la configuration UI (thème)."""
        try:
            import json
            if self._ui_config_path.exists():
                with open(self._ui_config_path, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
                    theme = cfg.get("theme")
                    if theme:
                        try:
                            self.root.style.theme_use(theme)
                            self.status_bar.set_status(f"Thème: {theme}")
                        except Exception:
                            pass
        except Exception:
            logger.exception("Impossible de charger ui_config")

    def _save_ui_config(self, theme: str):
        """Sauvegarde la configuration UI (thème)."""
        try:
            import json
            cfg = {"theme": theme}
            with open(self._ui_config_path, "w", encoding="utf-8") as f:
                json.dump(cfg, f)
        except Exception:
            logger.exception("Impossible de sauvegarder ui_config")

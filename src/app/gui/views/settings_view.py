"""SettingsView - Page de paramètres (version moderne)"""

import tkinter as tk
import ttkbootstrap as ttk
from src.app.gui.views.base_view import BaseView
from src.app.gui.widgets.modern_components import (
    ModernSection, ModernCard, ActionBar
)
from src.app.gui.widgets.scrollable_frame import ScrollableFrame
from src.app.gui import theme
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class SettingsView(BaseView):
    """Page de paramètres avec design moderne"""
    
    def create_widgets(self):
        """Crée les widgets de la page de paramètres avec scroll"""
        
        # Frame scrollable
        scroll_frame = ScrollableFrame(self)
        scroll_frame.pack(fill=tk.BOTH, expand=True)
        content = scroll_frame.get_content_frame()
        
        # Section principale
        main_section = ModernSection(
            content,
            title="Paramètres",
            icon="⚙️",
            description="Configurez les paramètres de l'application SIGASC"
        )
        main_section.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        section_content = main_section.get_content_frame()
        
        # Carte Apparence
        appearance_card = ModernCard(section_content, title="Apparence", padding=20)
        appearance_card.pack(fill=tk.X, pady=(0, 20))
        appearance_content = appearance_card.get_content_frame()
        
        tk.Label(
            appearance_content,
            text="Thème de l'interface:",
            font=("Segoe UI", 11, "bold"),
            bg=theme.SURFACE,
            fg=theme.TEXT_MAIN
        ).pack(anchor=tk.W, pady=(0, 10))
        
        theme_frame = tk.Frame(appearance_content, bg=theme.SURFACE)
        theme_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Charger le thème actuel
        try:
            current_theme = self.winfo_toplevel().style.theme_use()
        except:
            current_theme = "litera"
        
        self.theme_var = tk.StringVar(value=current_theme)
        
        # Liste complète des thèmes disponibles avec descriptions
        themes = [
            ("litera", "Clair - Blanc et gris clair (recommandé)"),
            ("cosmo", "Cosmo - Bleu et blanc moderne"),
            ("flatly", "Flatly - Bleu ciel et blanc"),
            ("cerulean", "Cerulean - Bleu océan"),
            ("minty", "Minty - Vert menthe et blanc"),
            ("pulse", "Pulse - Violet et blanc"),
            ("sandstone", "Sandstone - Beige et blanc"),
            ("darkly", "Sombre - Fond noir, texte clair"),
            ("superhero", "Superhero - Bleu foncé et orange"),
            ("cyborg", "Cyborg - Noir et vert"),
            ("vapor", "Vapor - Rose et violet"),
        ]
        
        # Créer une grille pour les thèmes (2 colonnes)
        theme_grid = tk.Frame(theme_frame, bg=theme.SURFACE)
        theme_grid.pack(fill=tk.X)
        
        for i, (theme_val, theme_label) in enumerate(themes):
            col = i % 2
            row = i // 2
            
            rb = tk.Radiobutton(
                theme_grid,
                text=theme_label,
                variable=self.theme_var,
                value=theme_val,
                font=("Segoe UI", 10),
                bg=theme.SURFACE,
                fg=theme.TEXT_MAIN,
                selectcolor=theme.SURFACE,
                activebackground=theme.SURFACE,
                activeforeground=theme.PRIMARY_DARK,
                command=self._on_theme_change,
                anchor="w",
                width=35
            )
            rb.grid(row=row, column=col, sticky="w", padx=10, pady=5)
        
        # Configurer les colonnes
        theme_grid.columnconfigure(0, weight=1)
        theme_grid.columnconfigure(1, weight=1)
        
        # Carte Base de données
        db_card = ModernCard(section_content, title="Base de données", padding=20)
        db_card.pack(fill=tk.X, pady=(0, 20))
        db_content = db_card.get_content_frame()
        
        tk.Label(
            db_content,
            text="Chemin de la base de données:",
            font=("Segoe UI", 11, "bold"),
            bg=theme.SURFACE,
            fg=theme.TEXT_MAIN
        ).pack(anchor=tk.W, pady=(0, 5))
        
        from src import config
        db_path_label = tk.Label(
            db_content,
            text=str(config.DB_PATH),
            font=("Consolas", 9),
            bg=theme.SURFACE,
            fg=theme.TEXT_SECONDARY,
            wraplength=800,
            justify=tk.LEFT
        )
        db_path_label.pack(anchor=tk.W, pady=(0, 15))
        
        # Carte Logs
        logs_card = ModernCard(section_content, title="Logs", padding=20)
        logs_card.pack(fill=tk.X, pady=(0, 20))
        logs_content = logs_card.get_content_frame()
        
        tk.Label(
            logs_content,
            text="Niveau de log:",
            font=("Segoe UI", 11, "bold"),
            bg=theme.SURFACE,
            fg=theme.TEXT_MAIN
        ).pack(anchor=tk.W, pady=(0, 10))
        
        log_level_frame = tk.Frame(logs_content, bg=theme.SURFACE)
        log_level_frame.pack(fill=tk.X)
        
        self.log_level_var = tk.StringVar(value=config.LOG_LEVEL)
        log_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        
        log_combo = ttk.Combobox(
            log_level_frame,
            textvariable=self.log_level_var,
            values=log_levels,
            state="readonly",
            width=20,
            bootstyle="primary"
        )
        log_combo.pack(side=tk.LEFT, padx=(0, 10))
        
        # Carte Informations système
        system_card = ModernCard(section_content, title="Informations système", padding=20)
        system_card.pack(fill=tk.X)
        system_content = system_card.get_content_frame()
        
        import sys
        import platform
        
        system_info = f"""
Version Python: {sys.version.split()[0]}
Système d'exploitation: {platform.system()} {platform.release()}
Architecture: {platform.machine()}
        """
        
        tk.Label(
            system_content,
            text=system_info.strip(),
            font=("Consolas", 9),
            bg=theme.SURFACE,
            fg=theme.TEXT_SECONDARY,
            justify=tk.LEFT
        ).pack(anchor=tk.W)
    
    def _on_theme_change(self):
        """Appelé quand le thème change"""
        try:
            theme_name = self.theme_var.get()
            root = self.winfo_toplevel()
            
            # Essayer d'appliquer le thème
            try:
                root.style.theme_use(theme_name)
                logger.info(f"✓ Thème changé: {theme_name}")
                
                # Afficher un message de confirmation dans la status bar
                if hasattr(self, 'controller') and self.controller:
                    if hasattr(self.controller, 'status_bar'):
                        self.controller.status_bar.set_status(f"Thème changé: {theme_name}")
                    # Sauvegarder la préférence via le controller
                    if hasattr(self.controller, '_save_ui_config'):
                        self.controller._save_ui_config(theme_name)
            except Exception as theme_error:
                logger.warning(f"Thème {theme_name} non disponible: {theme_error}")
                # Essayer avec un thème de secours
                try:
                    root.style.theme_use("litera")
                    self.theme_var.set("litera")
                    logger.info("Thème de secours 'litera' appliqué")
                except:
                    pass
        except Exception as e:
            logger.error(f"Erreur changement thème: {e}")


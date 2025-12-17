import tkinter as tk
from tkinter import ttk

class UIBuilder:
    def __init__(self, controller):
        self.controller = controller
        self.root = controller
        self._create_widgets()

    def _create_widgets(self):
        # Create a Notebook widget (for tabs)
        notebook = ttk.Notebook(self.root)
        notebook.pack(expand=True, fill='both', padx=5, pady=5)

        # Create frames for each tab
        live_score_tab = ttk.Frame(notebook, padding="10")
        stats_tab = ttk.Frame(notebook, padding="10")
        overlay_tab = ttk.Frame(notebook, padding="10")
        match_info_tab = ttk.Frame(notebook, padding="10")

        notebook.add(live_score_tab, text='Live Score')
        notebook.add(stats_tab, text='Statistics')
        notebook.add(overlay_tab, text='Overlay Controls')
        notebook.add(match_info_tab, text='Match Info')

        # --- Build Overlay Controls Tab ---
        overlay_controls_frame = ttk.LabelFrame(overlay_tab, text="Overlay Controls", padding="10")
        overlay_controls_frame.pack(fill='both', expand=True, padx=5, pady=5)
        ttk.Label(overlay_controls_frame, text="Player Card overlay can be controlled from the team lists in the 'Live Score' tab.").pack(pady=10)
        
        # Partnership and Runs Comparison buttons
        display_frame = ttk.LabelFrame(overlay_controls_frame, text="Display Options", padding="10")
        display_frame.pack(fill='x', padx=5, pady=10)
        
        button_frame = ttk.Frame(display_frame)
        button_frame.pack(fill='x', pady=5)
        
        self.partnership_btn = ttk.Button(
            button_frame, 
            text="Show Partnership",
            command=lambda: self.toggle_partnership(self.controller)
        )
        self.partnership_btn.pack(side='left', padx=5)
        
        self.target_btn = ttk.Button(
            button_frame,
            text="Show Target",
            command=lambda: self.toggle_target(self.controller)
        )
        self.target_btn.pack(side='left', padx=5)
        
        self.runs_comparison_btn = ttk.Button(
            button_frame,
            text="Show Runs Comparison",
            command=lambda: self.toggle_runs_comparison(self.controller)
        )
        self.runs_comparison_btn.pack(side='left', padx=5)
        
        self.hide_extra_btn = ttk.Button(
            button_frame,
            text="Hide All",
            command=lambda: self.hide_all_extras(self.controller)
        )
        self.hide_extra_btn.pack(side='left', padx=5)

        # --- Build Live Score Tab ---
        # Main layout frames
        left_frame = ttk.Frame(live_score_tab)
        left_frame.grid(row=0, column=0, sticky="nsew")
        right_frame = ttk.Frame(live_score_tab)
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        live_score_tab.grid_columnconfigure(0, weight=60) # 60% width for live score
        live_score_tab.grid_columnconfigure(1, weight=40) # 40% width for setup
        live_score_tab.grid_rowconfigure(0, weight=1)

        # --- Build Live Score Section (Left Side) ---

        # --- Configure Styles ---
        style = ttk.Style()
        # Make Treeview headings bold
        style.configure("Treeview.Heading", font=('TkDefaultFont', 9, 'bold'))
        
        # --- Custom Styles for Buttons and Frames ---
        # Helper function to create a new colored button style
        def create_colored_button_style(name, background_color, foreground_color='white', font=('Segoe UI', 10, 'bold')):
            # This method creates a new style layout that is more robust for applying colors.
            # It's based on the 'Accent.TButton' style for better theme integration.
            style.layout(name, style.layout('TButton'))
            style.map(name, 
                background=[('active', background_color), ('!disabled', background_color)],
                foreground=[('!disabled', foreground_color)])
            style.configure(name, font=font)

        # Create styles for Run buttons with larger font and padding
        run_button_font = ('Segoe UI', 10, 'bold')
        create_colored_button_style('Runs.0.TButton', '#78909C', foreground_color='black', font=run_button_font) # Blue Grey
        create_colored_button_style('Runs.1.TButton', '#42A5F5', foreground_color='black', font=run_button_font) # Blue
        create_colored_button_style('Runs.2.TButton', '#66BB6A', foreground_color='black', font=run_button_font) # Green
        create_colored_button_style('Runs.3.TButton', '#FFA726', foreground_color='black', font=run_button_font) # Orange
        create_colored_button_style('Runs.4.TButton', '#29B6F6', foreground_color='black', font=run_button_font) # Light Blue
        create_colored_button_style('Runs.6.TButton', '#AB47BC', foreground_color='black', font=run_button_font) # Purple

        # Create styles for Extra/Event buttons
        create_colored_button_style('Wicket.TButton', '#EF5350', foreground_color='#EF5350') # Red
        create_colored_button_style('Wide.TButton', '#FFEE58', foreground_color='#424242') # Yellow with dark text
        create_colored_button_style('NoBall.TButton', '#EC407A', foreground_color='#424242') # Pink
        create_colored_button_style('Swap.TButton', '#BDBDBD', foreground_color='#424242') # Grey with dark text

        # Custom styles for colored frames
        style.configure('Score.TFrame', background='#42A5F5')    # Blue 400
        style.configure('Runs.TFrame', background='#F5F5F5')     # Grey 100
        style.configure('Extras.TFrame', background='#F5F5F5')   # Grey 100
        style.configure('Batters.TFrame', background='#66BB6A')  # Green
        style.configure('Bowler.TFrame', background='#E57373')   # Red
        style.configure('Pship.TFrame', background='#FFEE58')    # Yellow
        style.configure('Over.TFrame', background='#26C6DA')     # Cyan

        # Live data ticker (Score, Batters, Bowler)
        live_data_frame = ttk.Frame(left_frame, padding="5")
        live_data_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=5)
        live_data_frame.grid_columnconfigure(0, weight=3) # 30%
        live_data_frame.grid_columnconfigure(1, weight=4) # 40%
        live_data_frame.grid_columnconfigure(2, weight=3) # 30%

        # (Active Match dropdown removed from Live Score per user request)

        # Score and Overs Panel
        score_frame = ttk.LabelFrame(live_data_frame, text="Score / Overs", padding=0)
        score_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        inner_score_frame = ttk.Frame(score_frame, style='Score.TFrame', padding=5)
        inner_score_frame.pack(fill='both', expand=True)
        self.controller.score_label = ttk.Label(inner_score_frame, text="0/0", font=("Segoe UI", 16, "bold"), background=style.lookup('Score.TFrame', 'background'), foreground='white')
        self.controller.score_label.pack(side='left', padx=5)
        self.controller.overs_label = ttk.Label(inner_score_frame, text="(0.0)", font=("Segoe UI", 12), background=style.lookup('Score.TFrame', 'background'), foreground='white')
        self.controller.overs_label.pack(side='left', padx=5)

        # Batters Panel
        batters_frame = ttk.LabelFrame(live_data_frame, text="Batters", padding=0)
        batters_frame.grid(row=0, column=1, sticky="nsew", padx=5)
        inner_batters_frame = ttk.Frame(batters_frame, style='Batters.TFrame', padding=(10, 8))
        inner_batters_frame.pack(fill='both', expand=True)
        self.controller.striker_stats = ttk.Label(inner_batters_frame, text="Striker: - 0(0)", anchor="w", background=style.lookup('Batters.TFrame', 'background'), font=("Segoe UI", 12, "bold"), foreground='white')
        self.controller.striker_stats.pack(side='left')
        self.controller.nonstriker_stats = ttk.Label(inner_batters_frame, text="Non-Striker: - 0(0)", anchor="e", background=style.lookup('Batters.TFrame', 'background'), font=("Segoe UI", 12, "bold"), foreground='white')
        self.controller.nonstriker_stats.pack(side='right')

        # Bowler Panel
        bowler_frame = ttk.LabelFrame(live_data_frame, text="Bowler", padding=0)
        bowler_frame.grid(row=0, column=2, sticky="nsew", padx=(5, 0))
        inner_bowler_frame = ttk.Frame(bowler_frame, style='Bowler.TFrame', padding=(10, 8))
        inner_bowler_frame.pack(fill='both', expand=True)
        self.controller.bowler_stats = ttk.Label(inner_bowler_frame, text="-", background=style.lookup('Bowler.TFrame', 'background'), font=("Segoe UI", 12, "bold"), foreground='white')
        self.controller.bowler_stats.pack(anchor='w')

        # Top info row: Target / Partnership / This Over
        secondary_info_frame = ttk.Frame(left_frame, padding="5")
        secondary_info_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=5)
        # weights: target 25, partnership 25, this over 50
        secondary_info_frame.grid_columnconfigure(0, weight=25)
        secondary_info_frame.grid_columnconfigure(1, weight=25)
        secondary_info_frame.grid_columnconfigure(2, weight=50)

        # Target / Innings Panel
        target_frame = ttk.LabelFrame(secondary_info_frame, text="Target / Innings", padding=0)
        target_frame.grid(row=0, column=0, sticky="nsew", padx=(0,5))
        inner_target_frame = ttk.Frame(target_frame, style='Pship.TFrame', padding=5)
        inner_target_frame.pack(fill='both', expand=True)
        self.controller.target_label = ttk.Label(inner_target_frame, text="Target: - (Innings 1)", background=style.lookup('Pship.TFrame', 'background'), anchor='center', font=("Segoe UI", 10, 'bold'), foreground='#424242')
        self.controller.target_label.pack(fill='both', expand=True)

        # Partnership Panel
        pship_frame = ttk.LabelFrame(secondary_info_frame, text="Partnership", padding=0)
        pship_frame.grid(row=0, column=1, sticky="nsew", padx=(0,5))
        inner_pship_frame = ttk.Frame(pship_frame, style='Pship.TFrame', padding=5)
        inner_pship_frame.pack(fill='both', expand=True)
        self.controller.partnership_label = ttk.Label(inner_pship_frame, text="0 (0)", background=style.lookup('Pship.TFrame', 'background'), anchor='center', font=("Segoe UI", 10, 'bold'), foreground='#424242')
        self.controller.partnership_label.pack(fill='both', expand=True)

        # This Over Panel
        over_frame = ttk.LabelFrame(secondary_info_frame, text="This Over", padding=0)
        over_frame.grid(row=0, column=2, sticky="nsew", padx=(5, 0))
        inner_over_frame = ttk.Frame(over_frame, style='Over.TFrame', padding=5)
        inner_over_frame.pack(fill='both', expand=True)
        self.controller.this_over_label = ttk.Label(inner_over_frame, text="", background=style.lookup('Over.TFrame', 'background'), anchor='center', font=("Segoe UI", 10, 'bold'), foreground='#424242')
        self.controller.this_over_label.pack(fill='both', expand=True)

        # Mid-section for controls
        mid_section_frame = ttk.Frame(left_frame)
        mid_section_frame.grid(row=2, column=0, columnspan=2, sticky="ew", pady=5)
        mid_section_frame.grid_columnconfigure(0, weight=1) # 33%
        mid_section_frame.grid_columnconfigure(1, weight=1) # 33%
        mid_section_frame.grid_columnconfigure(2, weight=1) # 33%

        # Runs (33%)
        self.controller.runs_frame = ttk.LabelFrame(mid_section_frame, text="Runs", padding=10)
        self.controller.runs_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        self.controller.runs_frame.config(style='Runs.TFrame')
        run_buttons = [0, 1, 2, 3, 4, 6]
        for i, runs in enumerate(run_buttons):
            btn_style = f'Runs.{runs}.TButton'
            btn = ttk.Button(self.controller.runs_frame, text=str(runs), command=lambda r=runs: self.controller.add_runs(r), style=btn_style)
            btn.grid(row=i//3, column=i%3, sticky="ew", padx=2, pady=2, ipady=4)

        # Extras / Events (33%)
        self.controller.extra_frame = ttk.LabelFrame(mid_section_frame, text="Extras / Events", padding=10)
        self.controller.extra_frame.grid(row=0, column=1, sticky="nsew", padx=5)
        self.controller.extra_frame.config(style='Extras.TFrame')

        event_buttons = [
            {'text': 'Wicket', 'command': self.controller.show_wicket_dialog, 'style': 'Wicket.TButton'},
            {'text': 'Wide', 'command': lambda: self.controller.add_extra('wide'), 'style': 'Wide.TButton'},
            {'text': 'No Ball', 'command': lambda: self.controller.add_extra('noball'), 'style': 'NoBall.TButton'},
            {'text': 'Swap Strike', 'command': self.controller.swap_strike, 'style': 'Swap.TButton'}
        ]

        for i, btn_info in enumerate(event_buttons):
            btn = ttk.Button(self.controller.extra_frame, text=btn_info['text'], command=btn_info['command'], style=btn_info['style'])
            btn.grid(row=i//2, column=i%2, sticky="ew", padx=2, pady=2, ipady=4)
            self.controller.extra_frame.grid_columnconfigure(i%2, weight=1)


        # Fall of Wickets and Bowling Card will be shown together on the next row

        # Bottom row: Bowling Card (70%) and Fall of Wickets (30%)
        bottom_section = ttk.Frame(left_frame)
        bottom_section.grid(row=3, column=0, columnspan=2, sticky="ew", pady=5)
        bottom_section.grid_columnconfigure(0, weight=70)
        bottom_section.grid_columnconfigure(1, weight=30)

        bowling_frame = ttk.LabelFrame(bottom_section, text="Bowling Card", padding="10")
        bowling_frame.grid(row=0, column=0, sticky="nsew", padx=(0,5))
        cols = ('#', 'Bowler', 'O', 'M', 'R', 'W', 'Econ')
        self.controller.bowling_tree = ttk.Treeview(bowling_frame, columns=cols, show='headings', height=8)
        for col in cols:
            self.controller.bowling_tree.heading(col, text=col)
            self.controller.bowling_tree.column(col, width=50, anchor='center')
        self.controller.bowling_tree.column('Bowler', width=120, anchor='w')
        self.controller.bowling_tree.pack(fill="both", expand=True)

        # Configure Treeview tags for alternating row colors
        self.controller.bowling_tree.tag_configure('oddrow', background='#f0f0f0')
        self.controller.bowling_tree.tag_configure('evenrow', background='#ffffff')

        fow_frame = ttk.LabelFrame(bottom_section, text="Fall of Wickets", padding="10")
        fow_frame.grid(row=0, column=1, sticky="nsew", padx=(5,0))
        self.controller.fow_list = tk.Listbox(fow_frame, height=8, font=("Segoe UI", 9, "bold"))
        self.controller.fow_list.pack(fill="both", expand=True)

        # Global controls (moved from right frame)
        control_frame = ttk.Frame(left_frame, padding="10")
        control_frame.grid(row=4, column=0, columnspan=2, sticky="ew", pady=5)
        self.controller.undo_button = ttk.Button(control_frame, text="Undo", command=self.controller.undo_last_action)
        self.controller.undo_button.pack(side="left", expand=True, fill='x', padx=2)
        ttk.Button(control_frame, text="Reset Innings", command=self.controller.reset_innings).pack(side="left", expand=True, fill='x', padx=2)

        # --- Build Setup Section (Right Side) ---
        # Team Management
        right_frame.grid_columnconfigure(0, weight=0) # Don't expand columns equally
        right_frame.grid_columnconfigure(1, weight=0)
        right_frame.grid_rowconfigure(0, weight=1) # Allow team frames to expand vertically

        self.controller.teamA_frame = ttk.LabelFrame(right_frame, text="Team A", padding="10")
        self.controller.teamA_frame.grid_propagate(False) # Prevent child widgets from resizing the frame
        self.controller.teamA_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5), pady=5)
        self.controller.teamB_frame = ttk.LabelFrame(right_frame, text="Team B", padding="10")
        self.controller.teamB_frame.grid_propagate(False) # Prevent child widgets from resizing the frame
        self.controller.teamB_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 0), pady=5)

        # Team A
        teamA_name_frame = ttk.Frame(self.controller.teamA_frame)
        teamA_name_frame.pack(fill='x', pady=(0, 5))
        self.controller.teamA_name = ttk.Entry(teamA_name_frame)
        self.controller.teamA_name.pack(side='left', fill="x", expand=True)
        ttk.Button(teamA_name_frame, text="Save Name", command=self.controller._save_team_names, style="Accent.TButton").pack(side='left', padx=(5, 2))
        ttk.Button(teamA_name_frame, text="Logo", command=lambda: self.controller.add_team_logo('teamA')).pack(side='left', padx=(2, 0))

        # Player list
        self.controller.teamA_list = tk.Listbox(self.controller.teamA_frame, exportselection=False, font=("Segoe UI", 9, "bold"))
        self.controller.teamA_list.pack(fill="both", expand=True)
        self.controller.teamA_list.bind('<Double-1>', lambda e: self.controller._on_player_select('teamA'))

        # Player management controls
        playerA_controls = ttk.Frame(self.controller.teamA_frame)
        playerA_controls.pack(fill='x', pady=5)
        self.controller.teamA_player = ttk.Entry(playerA_controls)
        self.controller.teamA_player.pack(side='left', fill='x', expand=True)
        self.controller.teamA_player.bind('<Return>', lambda event: self.controller.add_player('teamA'))
        ttk.Button(playerA_controls, text="Add Player", command=lambda: self.controller.add_player('teamA'), style="Accent.TButton").pack(side='left', padx=(5,2))
        ttk.Button(playerA_controls, text="Picture", command=lambda: self.controller.add_player_image('teamA')).pack(side='left', padx=(2,0))

        playerA_buttons_row1 = ttk.Frame(self.controller.teamA_frame)
        playerA_buttons_row1.pack(fill='x', pady=(0,2))
        ttk.Button(playerA_buttons_row1, text="Rename", command=lambda: self.controller.rename_player('teamA')).pack(side='left', expand=True, fill='x', padx=1)
        ttk.Button(playerA_buttons_row1, text="Remove", command=lambda: self.controller.remove_player('teamA')).pack(side='left', expand=True, fill='x', padx=1)

        playerA_buttons_row2 = ttk.Frame(self.controller.teamA_frame)
        playerA_buttons_row2.pack(fill='x', pady=(2,5))
        ttk.Button(playerA_buttons_row2, text="Show Player Card", command=lambda: self.controller.show_player_stats_overlay('teamA'), style="Accent.TButton").pack(side='left', expand=True, fill='x', padx=1)

        # Team B
        teamB_name_frame = ttk.Frame(self.controller.teamB_frame)
        teamB_name_frame.pack(fill='x', pady=(0, 5))
        self.controller.teamB_name = ttk.Entry(teamB_name_frame)
        self.controller.teamB_name.pack(side='left', fill="x", expand=True)
        ttk.Button(teamB_name_frame, text="Save Name", command=self.controller._save_team_names, style="Accent.TButton").pack(side='left', padx=(5, 2))
        ttk.Button(teamB_name_frame, text="Logo", command=lambda: self.controller.add_team_logo('teamB')).pack(side='left', padx=(2, 0))

        # Player list
        self.controller.teamB_list = tk.Listbox(self.controller.teamB_frame, exportselection=False, font=("Segoe UI", 9, "bold"))
        self.controller.teamB_list.pack(fill="both", expand=True)
        self.controller.teamB_list.bind('<Double-1>', lambda e: self.controller._on_player_select('teamB'))

        # Player management controls
        playerB_controls = ttk.Frame(self.controller.teamB_frame)
        playerB_controls.pack(fill='x', pady=5)
        self.controller.teamB_player = ttk.Entry(playerB_controls)
        self.controller.teamB_player.pack(side='left', fill='x', expand=True)
        self.controller.teamB_player.bind('<Return>', lambda event: self.controller.add_player('teamB'))
        ttk.Button(playerB_controls, text="Add Player", command=lambda: self.controller.add_player('teamB'), style="Accent.TButton").pack(side='left', padx=(5,2))
        ttk.Button(playerB_controls, text="Picture", command=lambda: self.controller.add_player_image('teamB')).pack(side='left', padx=(2,0))

        playerB_buttons_row1 = ttk.Frame(self.controller.teamB_frame)
        playerB_buttons_row1.pack(fill='x', pady=(0,2))
        ttk.Button(playerB_buttons_row1, text="Rename", command=lambda: self.controller.rename_player('teamB')).pack(side='left', expand=True, fill='x', padx=1)
        ttk.Button(playerB_buttons_row1, text="Remove", command=lambda: self.controller.remove_player('teamB')).pack(side='left', expand=True, fill='x', padx=1)

        playerB_buttons_row2 = ttk.Frame(self.controller.teamB_frame)
        playerB_buttons_row2.pack(fill='x', pady=(2,5))
        ttk.Button(playerB_buttons_row2, text="Show Player Card", command=lambda: self.controller.show_player_stats_overlay('teamB'), style="Accent.TButton").pack(side='left', expand=True, fill='x', padx=1)

        # Batter Selection
        batter_select_frame = ttk.LabelFrame(right_frame, text="Assign Batters", padding="10")
        batter_select_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=5)
        ttk.Button(batter_select_frame, text="Set Striker", command=self.controller._select_striker, style="Accent.TButton").pack(side='left', expand=True, fill='x', padx=2)
        ttk.Button(batter_select_frame, text="Set Non-Striker", command=self.controller._select_nonstriker, style="Accent.TButton").pack(side='left', expand=True, fill='x', padx=2)

        # Innings Control
        innings_frame = ttk.LabelFrame(right_frame, text="Innings Control", padding="10")
        innings_frame.grid(row=2, column=0, columnspan=2, sticky="ew", pady=5)

        # Use get() to avoid KeyError if state missing during early initialization
        self.controller.batting_var = tk.StringVar(value=self.controller.state.get('battingTeam', 'teamA'))

        # Inline radio buttons
        radio_frame = ttk.Frame(innings_frame)
        radio_frame.pack(fill='x', pady=5)

        self.controller.teamA_radio = ttk.Radiobutton(
            radio_frame, text="Team A", variable=self.controller.batting_var, value='teamA'
        )
        self.controller.teamA_radio.grid(row=0, column=0, padx=10, sticky="w")

        self.controller.teamB_radio = ttk.Radiobutton(
            radio_frame, text="Team B", variable=self.controller.batting_var, value='teamB'
        )
        self.controller.teamB_radio.grid(row=0, column=1, padx=10, sticky="w")

        # start innings button
        ttk.Button(
            innings_frame,
            text="Start Innings",
            command=self.controller.start_innings,
            style="Accent.TButton"
        ).pack(fill='x', pady=5)

        # --- Build Match Info Tab ---
        match_info_tab.grid_columnconfigure(0, weight=1)

        # Match Details
        details_frame = ttk.LabelFrame(match_info_tab, text="Match Details", padding="10")
        details_frame.grid(row=0, column=0, sticky="ew", pady=5)
        details_frame.grid_columnconfigure(1, weight=1)

        ttk.Label(details_frame, text="Match Title:").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.controller.match_title_entry = ttk.Entry(details_frame)
        self.controller.match_title_entry.grid(row=0, column=1, sticky='ew', padx=5, pady=5)

        ttk.Label(details_frame, text="Start Time / Info:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.controller.start_time_entry = ttk.Entry(details_frame)
        self.controller.start_time_entry.grid(row=1, column=1, sticky='ew', padx=5, pady=5)

        ttk.Label(details_frame, text="Max Overs:").grid(row=2, column=0, sticky='w', padx=5, pady=5)
        self.controller.max_overs_entry = ttk.Entry(details_frame)
        self.controller.max_overs_entry.grid(row=2, column=1, sticky='ew', padx=5, pady=5)

        ttk.Label(details_frame, text="Max Wickets:").grid(row=3, column=0, sticky='w', padx=5, pady=5)
        self.controller.max_wickets_entry = ttk.Entry(details_frame)
        self.controller.max_wickets_entry.grid(row=3, column=1, sticky='ew', padx=5, pady=5)

        ttk.Label(details_frame, text="Target:").grid(row=4, column=0, sticky='w', padx=5, pady=5)
        self.controller.target_entry = ttk.Entry(details_frame)
        self.controller.target_entry.grid(row=4, column=1, sticky='ew', padx=5, pady=5)

        # Create / Edit actions placed under Match Title and Start Time and control fields
        ttk.Button(details_frame, text="Create", command=lambda: self._create_match_from_fields(), style="Accent.TButton").grid(row=5, column=0, sticky='ew', padx=5, pady=10)
        ttk.Button(details_frame, text="Edit Selected", command=lambda: self._edit_selected(), style="Accent.TButton").grid(row=5, column=1, sticky='ew', padx=5, pady=10)

        # --- Saved Matches list and actions ---
        saved_frame = ttk.LabelFrame(match_info_tab, text='Saved Matches', padding=10)
        saved_frame.grid(row=1, column=0, sticky='ew', pady=5)
        cols = ('ID', 'Label', 'Start Time', 'Assigned')
        self.controller.match_tree = ttk.Treeview(saved_frame, columns=cols, show='headings', height=6)
        for c in cols:
            self.controller.match_tree.heading(c, text=c)
            if c == 'ID':
                self.controller.match_tree.column(c, width=110, anchor='w')
            else:
                self.controller.match_tree.column(c, width=160, anchor='w')
        self.controller.match_tree.pack(fill='both', expand=True)
        self.controller.match_tree.bind('<<TreeviewSelect>>', lambda e: self._on_match_select())

        btn_row = ttk.Frame(saved_frame)
        btn_row.pack(fill='x', pady=(6,0))
        ttk.Button(btn_row, text='Refresh', command=lambda: self.refresh_match_list()).pack(side='left', padx=2)
        ttk.Button(btn_row, text='Assign & Load', command=lambda: self._assign_selected()).pack(side='left', padx=2)
        ttk.Button(btn_row, text='Unassign', command=lambda: self._unassign()).pack(side='left', padx=2)
        ttk.Button(btn_row, text='Save Current -> Selected', command=lambda: self._save_current_to_selected()).pack(side='left', padx=2)
        ttk.Button(btn_row, text='Delete', command=lambda: self._delete_selected()).pack(side='left', padx=2)

        # populate
        self.refresh_match_list()

        # (Overlay controls moved to the dedicated Overlay Controls tab)

        # (Saved Matches manager removed — only Save Active Match is kept)

        # (Series / Tournament controls removed — only Save Active Match remains)

        # --- Build Statistics Tab ---
        stats_tab.grid_columnconfigure(0, weight=1)
        stats_tab.grid_columnconfigure(1, weight=1)

        # Top Batters
        top_batters_frame = ttk.LabelFrame(stats_tab, text="Top Batters", padding="10")
        top_batters_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5), pady=5)
        top_batters_frame.grid_rowconfigure(0, weight=1)
        top_batters_frame.grid_columnconfigure(0, weight=1)
        batter_cols = ('#', 'Player', 'Team', 'Runs', 'Balls', 'SR')
        self.controller.top_batters_tree = ttk.Treeview(top_batters_frame, columns=batter_cols, show='headings', height=10)
        for col in batter_cols:
            self.controller.top_batters_tree.heading(col, text=col)
        self.controller.top_batters_tree.pack(fill="both", expand=True)
        # Configure tags
        self.controller.top_batters_tree.tag_configure('oddrow', background='#f0f0f0')
        self.controller.top_batters_tree.tag_configure('evenrow', background='#ffffff')


        # Top Bowlers
        top_bowlers_frame = ttk.LabelFrame(stats_tab, text="Top Bowlers", padding="10")
        top_bowlers_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 0), pady=5)
        bowler_cols = ('#', 'Player', 'Team', 'Wkts', 'Runs', 'Overs', 'Econ')
        self.controller.top_bowlers_tree = ttk.Treeview(top_bowlers_frame, columns=bowler_cols, show='headings', height=10)
        for col in bowler_cols:
            self.controller.top_bowlers_tree.heading(col, text=col)
        self.controller.top_bowlers_tree.pack(fill="both", expand=True)
        # Configure tags
        self.controller.top_bowlers_tree.tag_configure('oddrow', background='#f0f0f0')
        self.controller.top_bowlers_tree.tag_configure('evenrow', background='#ffffff')


    def refresh_player_lists(self):
        """Update team player lists and batting/bowling selections"""
        colors = ('#ffffff', '#f0f0f0') # White, light gray

        # Team A players
        self.controller.teamA_list.delete(0, tk.END)
        for i, p in enumerate(self.controller.state['teams']['teamA']['players']):
            self.controller.teamA_list.insert(tk.END, f" {i+1}. {p.get('name', 'N/A')}")
            self.controller.teamA_list.itemconfig(i, {'bg': colors[i % 2]})
        
        # Team B players
        self.controller.teamB_list.delete(0, tk.END)
        for i, p in enumerate(self.controller.state['teams']['teamB']['players']):
            self.controller.teamB_list.insert(tk.END, f" {i+1}. {p.get('name', 'N/A')}")
            self.controller.teamB_list.itemconfig(i, {'bg': colors[i % 2]})

    def _save_active_match(self):
        lbl = tk.simpledialog.askstring('Match Label', 'Enter label for this saved match (optional):', parent=self.controller)
        self.controller.save_active_match_as(label=lbl)

    def toggle_partnership(self, controller):
        """Toggle partnership display on overlay."""
        controller.state['partnership_visible'] = not controller.state['partnership_visible']
        controller.state['runs_comparison_visible'] = False  # Hide runs comparison when showing partnership
        controller.save_state()
        # Update button text
        new_text = "Hide Partnership" if controller.state['partnership_visible'] else "Show Partnership"
        self.partnership_btn.config(text=new_text)
        self.update_ui()

    def toggle_runs_comparison(self, controller):
        """Toggle runs comparison display on overlay."""
        controller.state['runs_comparison_visible'] = not controller.state['runs_comparison_visible']
        controller.state['partnership_visible'] = False  # Hide partnership when showing runs comparison
        controller.save_state()
        # Update button text
        new_text = "Hide Runs Comparison" if controller.state['runs_comparison_visible'] else "Show Runs Comparison"
        self.runs_comparison_btn.config(text=new_text)
        self.update_ui()

    def toggle_target(self, controller):
        """Toggle showing the 2nd-innings target on the overlay."""
        controller.state['target_visible'] = not controller.state.get('target_visible', False)
        controller.save_state()
        new_text = "Hide Target" if controller.state['target_visible'] else "Show Target"
        # If UI hasn't created the button yet, guard
        try:
            self.target_btn.config(text=new_text)
        except Exception:
            pass
        self.update_ui()

    def hide_all_extras(self, controller):
        """Hide all extra overlays."""
        controller.state['partnership_visible'] = False
        controller.state['runs_comparison_visible'] = False
        controller.save_state()
        # Reset button text
        self.partnership_btn.config(text="Show Partnership")
        self.runs_comparison_btn.config(text="Show Runs Comparison")
        self.update_ui()

    def update_ui(self):
        """Refresh all UI components with the current state."""
        # Defensive: if widgets haven't been created/attached yet, skip update.
        if not hasattr(self.controller, 'teamA_name'):
            return
        state = self.controller.state
        # Update overlay control button labels to reflect current state
        try:
            self.partnership_btn.config(text=("Hide Partnership" if state.get('partnership_visible') else "Show Partnership"))
        except Exception:
            pass
        try:
            self.runs_comparison_btn.config(text=("Hide Runs Comparison" if state.get('runs_comparison_visible') else "Show Runs Comparison"))
        except Exception:
            pass
        try:
            self.target_btn.config(text=("Hide Target" if state.get('target_visible') else "Show Target"))
        except Exception:
            pass
        self.controller.teamA_name.delete(0, tk.END); self.controller.teamA_name.insert(0, state['teams']['teamA']['name'])
        self.controller.teamB_name.delete(0, tk.END); self.controller.teamB_name.insert(0, state['teams']['teamB']['name'])
        
        self.controller.teamA_frame.config(text=state['teams']['teamA']['name'])
        self.controller.match_title_entry.delete(0, tk.END); self.controller.match_title_entry.insert(0, state.get('match_title', ''))
        self.controller.start_time_entry.delete(0, tk.END); self.controller.start_time_entry.insert(0, state.get('start_time', ''))
        # populate match control fields
        try:
            mo = state.get('max_overs')
            self.controller.max_overs_entry.delete(0, tk.END)
            self.controller.max_overs_entry.insert(0, '' if mo is None else str(mo))
        except Exception:
            pass
        try:
            mw = state.get('max_wickets')
            self.controller.max_wickets_entry.delete(0, tk.END)
            self.controller.max_wickets_entry.insert(0, '' if mw is None else str(mw))
        except Exception:
            pass
        try:
            tgt = state.get('target')
            self.controller.target_entry.delete(0, tk.END)
            self.controller.target_entry.insert(0, '' if tgt is None else str(tgt))
        except Exception:
            pass

        self.controller.teamB_frame.config(text=state['teams']['teamB']['name'])
        self.controller.teamA_radio.config(text=state['teams']['teamA']['name'])
        self.controller.teamB_radio.config(text=state['teams']['teamB']['name'])

        player_card_btn_text = "Hide Player Card" if state.get('player_card_visible') else "Show Player Card"
        # Find the "Show Player Card" button in each team frame and update its text
        for team_frame in [self.controller.teamA_frame, self.controller.teamB_frame]:
            # This assumes the button is in a frame that is a direct child of the team frame.
            # This might need adjustment if your layout is different.
            for child in team_frame.winfo_children():
                if isinstance(child, ttk.Frame): # Look inside frames
                    for btn in child.winfo_children():
                        if isinstance(btn, ttk.Button) and "Player Card" in btn.cget('text'):
                            btn.config(text=player_card_btn_text)

        self.refresh_player_lists()

        # Update Fall of Wickets list
        self.controller.fow_list.delete(0, tk.END)
        colors = ('#ffffff', '#f0f0f0')
        for i, fow in enumerate(state.get('fall_of_wickets', [])):
            self.controller.fow_list.insert(tk.END, f" {fow}")
            self.controller.fow_list.itemconfig(i, {'bg': colors[i % 2]})

        # Update Bowling Card
        for i in self.controller.bowling_tree.get_children():
            self.controller.bowling_tree.delete(i)
        
        bowling_card = state.get('bowling_card', {})
        for i, (name, stats) in enumerate(bowling_card.items()):
            overs_str = f"{stats.get('balls', 0) // 6}.{stats.get('balls', 0) % 6}"
            
            total_balls = stats.get('balls', 0)
            runs_conceded = stats.get('runs', 0)
            econ = '0.00'
            if total_balls > 0:
                overs_for_econ = total_balls / 6
                econ = f"{runs_conceded / overs_for_econ:.2f}"

            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.controller.bowling_tree.insert('', 'end', values=(i+1, name, overs_str, stats.get('maidens', 0), runs_conceded, stats.get('wickets', 0), econ), tags=(tag,))

        self.controller.score_label.config(text=f"Score: {state['totalRuns']}/{state['wickets']}")
        self.controller.overs_label.config(text=f"({self.controller.overs_completed}.{self.controller.balls_in_over})")
        
        s = state['striker']
        ns = state['nonStriker']
        self.controller.striker_stats.config(text=f"▶ {s.get('name','-')} {s.get('runs',0)}({s.get('balls',0)})")
        self.controller.nonstriker_stats.config(text=f"  {ns.get('name','-')} {ns.get('runs',0)}({ns.get('balls',0)})")
        
        b_name = state.get('bowler','-')
        b_stats_text = b_name
        if b_name != '-':
            bowling_card = state.get('bowling_card', {})
            bowler_stats = bowling_card.get(b_name)
            if bowler_stats:
                balls_bowled = bowler_stats.get('balls', 0)
                overs = balls_bowled // 6
                balls = balls_bowled % 6
                b_stats_text = f"{b_name} ({overs}.{balls})"
        self.controller.bowler_stats.config(text=b_stats_text)

        # Update Partnership and This Over
        partnership = state.get('partnership', {"runs": 0, "balls": 0})
        self.controller.partnership_label.config(text=f"{partnership['runs']} ({partnership['balls']})")

        this_over_events = state.get('this_over_events', [])
        this_over_text = "  ".join(this_over_events)
        self.controller.this_over_label.config(text=this_over_text)

        # Update Target/Innings label
        target = state.get('target')
        innings_num = state.get('innings_number', 1)
        if target and innings_num == 2:
            self.controller.target_label.config(text=f"Target: {target}")
        else:
            self.controller.target_label.config(text=f"Innings {innings_num}")
        
        # Update Statistics Tab
        self._update_top_performers(state)

        self.controller.save_state() # Save state on every UI update
        
        # Disable scoring controls if striker or bowler is not set or innings not active
        striker_set = state.get('striker', {}).get('name') and state['striker']['name'] != '-'
        bowler_set = state.get('bowler') and state.get('bowler') != '-'
        # Require an assigned match id before enabling scoring
        assigned = bool(self.controller.state.get('assigned_match_id'))
        innings_active = bool(self.controller.state.get('innings_active', False))
        scoring_state = 'normal' if striker_set and bowler_set and assigned and innings_active else 'disabled'
        self._set_widget_state(scoring_state)
        self.controller.undo_button.config(state='normal' if self.controller._history else 'disabled')

        # Refresh match selector choices if the widget exists (optional)
        if hasattr(self.controller, 'match_select_combo'):
            try:
                matches = self.controller.get_all_saved_matches()
                choices = [f"{m['id']} - {m['label']}" for m in matches]
                current = self.controller.state.get('assigned_match_id')
                self.controller.match_select_combo['values'] = choices
                if current:
                    for i, m in enumerate(matches):
                        if m['id'] == current:
                            try:
                                self.controller.match_select_combo.current(i)
                            except Exception:
                                pass
                            break
            except Exception:
                pass

    # --- Series UI helpers ---
    def refresh_series_list(self):
        tournaments = self.controller.get_tournaments()
        # Clear tree
        for i in self.controller.series_tree.get_children():
            self.controller.series_tree.delete(i)
        for key, meta in tournaments.items():
            name = meta.get('name', '')
            matches = len(meta.get('matches', []))
            self.controller.series_tree.insert('', 'end', iid=key, values=(key, name, matches))
        # Clear matches list
        self.controller.series_matches_list.delete(0, tk.END)

    def _on_series_select(self):
        sel = self.controller.series_tree.selection()
        if not sel:
            return
        key = sel[0]
        tournaments = self.controller.get_tournaments()
        meta = tournaments.get(key, {})
        self.controller.series_matches_list.delete(0, tk.END)
        for m in meta.get('matches', []):
            label = m.get('label') or m.get('id')
            self.controller.series_matches_list.insert(tk.END, f"{m.get('id')} - {label}")

    # --- Saved Matches helpers ---
    def refresh_match_list(self):
        # Clear tree
        for i in self.controller.match_tree.get_children():
            self.controller.match_tree.delete(i)
        try:
            matches = self.controller.get_all_saved_matches()
            assigned = self.controller.state.get('assigned_match_id')
            for m in matches:
                mid = m.get('id')
                meta = self.controller.get_match_meta(mid) or {}
                label = meta.get('label') or m.get('label')
                start = meta.get('start_time') or ''
                is_assigned = 'Yes' if assigned and assigned == mid else ''
                try:
                    self.controller.match_tree.insert('', 'end', iid=mid, values=(mid, label, start, is_assigned))
                except Exception:
                    pass
        except Exception:
            pass

    def _get_selected_match_id(self):
        sel = self.controller.match_tree.selection()
        if not sel:
            return None
        return sel[0]

    def _on_match_select(self):
        mid = self._get_selected_match_id()
        if not mid:
            return
        s = self.controller.get_match_snapshot(mid)
        if not s:
            return
        # Populate editable fields from snapshot
        self.controller.match_title_entry.delete(0, tk.END)
        self.controller.match_title_entry.insert(0, s.get('match_title',''))
        self.controller.start_time_entry.delete(0, tk.END)
        self.controller.start_time_entry.insert(0, s.get('start_time',''))
        # numeric optional fields
        mo = s.get('max_overs')
        mw = s.get('max_wickets')
        tgt = s.get('target')
        self.controller.max_overs_entry.delete(0, tk.END)
        self.controller.max_overs_entry.insert(0, '' if mo is None else str(mo))
        self.controller.max_wickets_entry.delete(0, tk.END)
        self.controller.max_wickets_entry.insert(0, '' if mw is None else str(mw))
        self.controller.target_entry.delete(0, tk.END)
        self.controller.target_entry.insert(0, '' if tgt is None else str(tgt))

    def _create_match_dialog(self):
        lbl = tk.simpledialog.askstring('Create Match', 'Match label (optional):', parent=self.controller)
        st = tk.simpledialog.askstring('Start Time', 'Start time / info (optional):', parent=self.controller)
        mid = self.controller.create_match(label=lbl, start_time=st)
        if mid:
            self.refresh_match_list()

    def _create_match_from_fields(self):
        """Create a match using the Match Title and Start Time fields (no popup)."""
        lbl = self.controller.match_title_entry.get().strip() or None
        st = self.controller.start_time_entry.get().strip() or None
        mid = self.controller.create_match(label=lbl, start_time=st)
        if mid:
            self.refresh_match_list()

    def _edit_selected(self):
        """Rename/update start time for the selected saved match using the fields."""
        mid = self._get_selected_match_id()
        if not mid:
            tk.messagebox.showerror('Error', 'Select a match from the list to edit.', parent=self.controller)
            return
        new_label = self.controller.match_title_entry.get().strip() or None
        new_time = self.controller.start_time_entry.get().strip() or None
        ok = self.controller.rename_match(mid, new_label, new_time)
        if ok:
            tk.messagebox.showinfo('Updated', f'Match {mid} updated.', parent=self.controller)
            self.refresh_match_list()

    def _assign_selected(self):
        mid = self._get_selected_match_id()
        if not mid:
            tk.messagebox.showerror('Error','Select a match first.', parent=self.controller); return
        ok = self.controller.assign_and_load_match(mid)
        if ok:
            self.refresh_match_list()

    def _unassign(self):
        self.controller.unassign_current_match()
        self.refresh_match_list()

    def _save_current_to_selected(self):
        mid = self._get_selected_match_id()
        if not mid:
            tk.messagebox.showerror('Error','Select a match first.', parent=self.controller); return
        ok = self.controller.save_current_to_match(mid)
        if ok:
            tk.messagebox.showinfo('Saved', f'Saved current match to {mid}', parent=self.controller)
            self.refresh_match_list()
        else:
            tk.messagebox.showerror('Error', 'Failed to save to selected match.', parent=self.controller)

    def _delete_selected(self):
        mid = self._get_selected_match_id()
        if not mid:
            tk.messagebox.showerror('Error','Select a match first.', parent=self.controller); return
        if tk.messagebox.askyesno('Delete', f'Delete match {mid}?', parent=self.controller):
            ok = self.controller.delete_match(mid)
            if ok:
                tk.messagebox.showinfo('Deleted', f'Match {mid} deleted.', parent=self.controller)
            else:
                tk.messagebox.showerror('Error', 'Failed to delete match.', parent=self.controller)
            self.refresh_match_list()
    

    def _create_series(self):
        key = self.controller.series_key_entry.get().strip()
        name = self.controller.series_name_entry.get().strip()
        try:
            best_of = int(self.controller.series_bestof.get())
        except Exception:
            best_of = 1
        if not key:
            messagebox = tk.messagebox
            messagebox.showerror("Error", "Series key is required.", parent=self.controller)
            return
        self.controller.create_series(key, name or None, best_of)
        self.refresh_series_list()

    def _save_match_to_selected_series(self):
        sel = self.controller.series_tree.selection()
        if not sel:
            tk.messagebox.showerror("Error", "Select a series first.", parent=self.controller)
            return
        key = sel[0]
        label = tk.simpledialog.askstring("Match Label", "Enter label for this match:", parent=self.controller)
        self.controller.save_current_match_to_series(key, label)
        self.refresh_series_list()

    def _load_selected_match(self):
        sel = self.controller.series_matches_list.curselection()
        if not sel:
            tk.messagebox.showerror("Error", "Select a match first.", parent=self.controller)
            return
        item = self.controller.series_matches_list.get(sel[0])
        match_id = item.split(' - ')[0]
        self.controller.load_match_snapshot(match_id)

    def _delete_selected_match(self):
        sel = self.controller.series_matches_list.curselection()
        if not sel:
            tk.messagebox.showerror("Error", "Select a match first.", parent=self.controller)
            return
        item = self.controller.series_matches_list.get(sel[0])
        match_id = item.split(' - ')[0]
        self.controller.delete_match(match_id)
        self.refresh_series_list()

    def _delete_selected_series(self):
        sel = self.controller.series_tree.selection()
        if not sel:
            tk.messagebox.showerror("Error", "Select a series first.", parent=self.controller)
            return
        key = sel[0]
        self.controller.delete_series(key)
        self.refresh_series_list()

    def _set_widget_state(self, state):
        """Enable/disable scoring-related widgets."""
        for frame in (self.controller.runs_frame, self.controller.extra_frame):
            for child in frame.winfo_children():
                if isinstance(child, ttk.Button):
                    child.config(state=state)

    def _update_top_performers(self, state):
        """Calculates and displays top batting and bowling performers."""
        # Clear existing data
        for i in self.controller.top_batters_tree.get_children():
            self.controller.top_batters_tree.delete(i)
        for i in self.controller.top_bowlers_tree.get_children():
            self.controller.top_bowlers_tree.delete(i)

        # --- Batting Stats ---
        all_batters = []
        # This is a simplified approach; a more robust solution would track all innings.
        # For now, we check current batters only (striker and non-striker).
        batting_team_name = state['teams'][state['battingTeam']]['name']
        
        # Add current batters (only if they have required keys)
        for batter_key in ['striker', 'nonStriker']:
            batter = state.get(batter_key, {})
            if batter.get('name') and batter['name'] != '-' and 'runs' in batter and 'balls' in batter:
                all_batters.append({'name': batter['name'], 'team': batting_team_name, 'runs': batter.get('runs', 0), 'balls': batter.get('balls', 0)})

        # Sort batters by runs, then balls
        all_batters.sort(key=lambda x: (x['runs'], -x.get('balls', 0)), reverse=True)

        for i, batter in enumerate(all_batters[:10]): # Display top 10
            sr = f"{(batter['runs'] / batter['balls'] * 100):.2f}" if batter['balls'] > 0 else "0.00"
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.controller.top_batters_tree.insert('', 'end', values=(
                i + 1, batter['name'], batter['team'], batter['runs'], batter['balls'], sr
            ), tags=(tag,))

        # --- Bowling Stats ---
        all_bowlers = []
        bowling_card = state.get('bowling_card', {})
        bowling_team_key = 'teamA' if state['battingTeam'] == 'teamB' else 'teamB'
        bowling_team_name = state['teams'][bowling_team_key]['name']

        for name, stats in bowling_card.items():
            stats['name'] = name
            stats['team'] = bowling_team_name
            all_bowlers.append(stats)

        # Sort bowlers by wickets, then runs conceded
        all_bowlers.sort(key=lambda x: (x.get('wickets', 0), -x.get('runs', 0)), reverse=True)

        for i, bowler in enumerate(all_bowlers[:10]): # Display top 10
            overs_str = f"{bowler.get('balls', 0) // 6}.{bowler.get('balls', 0) % 6}"
            econ = f"{(bowler['runs'] / (bowler['balls'] / 6)):.2f}" if bowler['balls'] > 0 else "0.00"
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.controller.top_bowlers_tree.insert('', 'end', values=(
                i + 1, bowler['name'], bowler['team'], bowler.get('wickets', 0), bowler.get('runs', 0), overs_str, econ
            ), tags=(tag,))
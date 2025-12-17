# controller.py
# This file will contain the main logic for the scorecard controller.
# It will likely handle WebSocket communication to update the overlays.
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from ui_builder import UIBuilder
from state_manager import load_state, save_state, save_json_data
import state_manager
from ui_components import WicketDialog, ExtraRunsDialog
import copy
import os
import sys
import asyncio
import websockets
import http.server
import functools
import socketserver
import json
import traceback
import time
from queue import Queue
import threading

clients = set()

class ScorecardController(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cricket Scorecard Controller")
        self.geometry("1200x800")

        self.ws_loop = None
        self.broadcast_queue = Queue()

        self._history = []
        self.state = load_state()
        self.ui = UIBuilder(self)

        # Create application menus (Series management etc.)
        try:
            self._create_menus()
        except Exception:
            pass

        self.protocol("WM_DELETE_WINDOW", self._on_closing)
        self.update_ui()

        # Start WebSocket server in a separate thread
        self.ws_thread = threading.Thread(target=self.start_websocket_server, daemon=True)
        self.ws_thread.start()

        # Start HTTP server in a separate thread
        self.http_thread = threading.Thread(target=self.start_http_server, daemon=True)
        self.http_thread.start()

    @property
    def balls_in_over(self):
        return self.state.get('balls_this_over', 0)

    @property
    def overs_completed(self):
        try:
            return int(float(self.state.get('overs', '0.0')))
        except ValueError:
            return 0

    def _on_closing(self):
        self.save_state()
        self.destroy()

    def _save_history(self):
        """Saves a deep copy of the current state to the history stack."""
        self._history.append(copy.deepcopy(self.state))

    def undo_last_action(self):
        """Restores the previous state from the history stack."""
        if not self._history:
            messagebox.showinfo("Undo", "No more actions to undo.", parent=self)
            return
        self.state = self._history.pop()
        self.update_ui()

    def _process_ws_queue(self):
        """Process broadcast messages from the queue."""
        try:
            while not self.broadcast_queue.empty():
                message = self.broadcast_queue.get_nowait()
                if self.ws_loop and self.ws_loop.is_running():
                    # Create a list of coroutines to run
                    tasks = [client.send(message) for client in clients]
                    if tasks:
                        # Gather all send tasks and schedule them
                        future = asyncio.gather(*tasks)
                        self.ws_loop.call_soon_threadsafe(asyncio.ensure_future, future)
        except Exception as e:
            print(f"Error processing WebSocket queue: {e}")
        finally:
            # Reschedule this method to run again after a short delay
            self.after(100, self._process_ws_queue)

    def broadcast_to_clients(self, message):
        """Sends a message to all connected WebSocket clients."""
        self.broadcast_queue.put(json.dumps(message))

    def start_http_server(self):
        """Sets up and runs a simple HTTP server in a thread to serve overlay files."""
        PORT = 8765

        # Determine directory to serve static overlay files from.
        # When running as a PyInstaller onefile bundle, data files added with --add-data
        # are extracted to `sys._MEIPASS`. For non-frozen runs, use the source tree directory.
        if getattr(sys, 'frozen', False):
            # Prefer serving files from the exe directory when present. This
            # matches folder-based PyInstaller builds where static assets are
            # copied next to the exe (dist\controller\...). If overlay files
            # aren't present there, fall back to runtime _MEIPASS locations
            # created by onefile packaging.
            exe_dir = os.path.dirname(sys.executable)
            # If the overlay entry exists next to the exe, use exe_dir.
            if os.path.exists(os.path.join(exe_dir, 'overlay.html')):
                web_dir = exe_dir
            else:
                meipass = getattr(sys, '_MEIPASS', None)
                candidate = os.path.join(meipass, '_pack_static') if meipass else None
                if candidate and os.path.isdir(candidate):
                    web_dir = candidate
                elif meipass:
                    web_dir = meipass
                else:
                    web_dir = exe_dir
        else:
            web_dir = os.path.dirname(os.path.abspath(__file__))

        # Create a simple logger that writes to a file in the serve directory so
        # double-clicking the exe still produces diagnostics.
        log_path = os.path.join(web_dir, 'controller_http.log')
        def log(msg):
            ts = None
            try:
                ts = time.strftime('%Y-%m-%d %H:%M:%S')
            except Exception:
                ts = ''
            line = f"[{ts}] {msg}"
            # write to file
            try:
                with open(log_path, 'a', encoding='utf-8') as fh:
                    fh.write(line + "\n")
            except Exception:
                pass
            # always also print to stdout for debugging when running from console
            try:
                print(line)
            except Exception:
                pass

        log(f"HTTP server will serve files from: {web_dir}")

        # List files to verify they're present and provide actionable guidance if missing.
        try:
            files = os.listdir(web_dir)
            log(f"Files available: {files[:40]}")  # Show first 40 files
            # Quick check for a common overlay entrypoint
            if 'overlay.html' not in files and 'overlay.html' not in [f.lower() for f in files]:
                log("WARNING: 'overlay.html' not found in the serve directory.")
                log("If you built a onefile exe, ensure static files were bundled with PyInstaller using --add-data.")
                log('Example: pyinstaller --onefile --windowed --add-data "overlay.html;." controller.py')
        except Exception as e:
            log(f"Error listing files: {e}")
        
        # Create a custom handler that logs every request so we can debug issues.
        class LoggingHTTPHandler(http.server.SimpleHTTPRequestHandler):
            def do_GET(self):
                log(f"GET {self.path} from {self.client_address[0]}")
                try:
                    super().do_GET()
                except Exception as e:
                    log(f"  -> ERROR: {e}")
                    raise
            
            def log_message(self, format, *args):
                # Suppress default logging to avoid duplication
                pass
        
        Handler = functools.partial(LoggingHTTPHandler, directory=web_dir)
        # Allow quick reuse of the address where platform permits
        socketserver.TCPServer.allow_reuse_address = True
        try:
            with socketserver.TCPServer(("", PORT), Handler) as httpd:
                log(f"HTTP server for overlays started at http://localhost:{PORT}")
                log(f"Access overlays at: http://localhost:{PORT}/overlay.html")
                httpd.serve_forever()
        except OSError as e:
            log(f"HTTP server failed to start on http://localhost:{PORT}: {e}")
            log("If the port is in use, stop the other process or change the port in controller.py")
        except Exception as e:
            import traceback as _tb
            log(f"Unexpected error starting HTTP server: {e}")
            log(_tb.format_exc())

    def start_websocket_server(self):
        """Sets up and runs the WebSocket server in its own thread with a dedicated event loop."""
        async def server_logic(websocket, path):
            clients.add(websocket)
            try:
                await websocket.wait_closed()
            finally:
                clients.remove(websocket)
        
        self.ws_loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.ws_loop)

        try:
            start_server = websockets.serve(server_logic, "localhost", 8766)
            self.ws_loop.run_until_complete(start_server)
            self.ws_loop.run_forever()
        except Exception as e:
            print(f"Failed to start WebSocket server: {e}")

    def update_ui(self):
        try:
            self.ui.update_ui()
        except Exception as e:
            print(f"UI update skipped/failed: {e}")
            return
        # On every UI update, broadcast the entire current state to all clients.
        self.broadcast_to_clients({
            "type": "state_update",
            "payload": self.state
        })

        # Start the queue processor if it's the first time
        if not hasattr(self, '_ws_queue_processor_started'):
            self.after(100, self._process_ws_queue)
            self._ws_queue_processor_started = True

    def save_state(self):
        """Save current state. If an assigned match id exists, persist to that match snapshot file
        so the active match is recovered when reopening the app. Also write the canonical match_data.json
        for compatibility."""
        try:
            assigned = self.state.get('assigned_match_id')
            if assigned:
                state_manager.save_match_snapshot(assigned, self.state)
            # always save canonical file as well
            save_state(self.state)
        except Exception as e:
            print(f"Failed to save state: {e}")

    def reset_innings(self):
        """Resets the current innings' score, wickets, and overs."""
        if messagebox.askyesno("Reset Innings", "Are you sure you want to reset the current innings? This will reset runs, wickets, and overs to 0.", parent=self):
            self._history = []
            # Reset only the innings-specific data
            self.state['totalRuns'] = 0
            self.state['wickets'] = 0
            self.state['overs'] = "0.0"
            self.state['balls_this_over'] = 0
            self.state['this_over_events'] = []
            self.state['fall_of_wickets'] = []
            self.state['bowling_card'] = {}
            self.state['partnership'] = {"runs": 0, "balls": 0}
            self.state['striker'] = {"name": "-", "runs": 0, "balls": 0, "image": ""}
            self.state['nonStriker'] = {"name": "-", "runs": 0, "balls": 0, "image": ""}
            self.state['bowler'] = "-"
            self.update_ui()
            messagebox.showinfo("Innings Reset", "The current innings has been reset.", parent=self)

    def add_runs(self, runs):
        try:
            # Prevent scoring if innings not active
            if not self.state.get('innings_active', False):
                messagebox.showerror("Innings Ended", "Cannot add runs: this innings has ended.", parent=self)
                return
            # Ensure striker is properly initialized
            if isinstance(self.state['striker'], str) or not isinstance(self.state['striker'], dict):
                messagebox.showerror("Error", "No striker selected. Please select a batter first.")
                return
            if self.state['striker'].get('name') == '-' or not self.state['striker'].get('name'):
                messagebox.showerror("Error", "No striker selected. Please select a batter first.")
                return
                
            self._save_history()
            # Safely access and initialize keys if missing
            if 'runs' not in self.state['striker']:
                self.state['striker']['runs'] = 0
            if 'balls' not in self.state['striker']:
                self.state['striker']['balls'] = 0
            if 'runs' not in self.state['partnership']:
                self.state['partnership']['runs'] = 0
            if 'balls' not in self.state['partnership']:
                self.state['partnership']['balls'] = 0
                
            self.state['totalRuns'] += runs
            self.state['striker']['runs'] += runs
            self.state['striker']['balls'] += 1
            self.state['partnership']['runs'] += runs
            self.state['partnership']['balls'] += 1
            self.state['this_over_events'].append(str(runs))
            self._end_of_ball(runs)
            self.update_ui()
            # After UI update, check for chase/winner
            try:
                self.check_match_end()
            except Exception:
                pass
        except Exception as e:
            print(f"ERROR in add_runs: {e}")
            traceback.print_exc()
            messagebox.showerror("Error", f"Error adding runs: {e}")

    def add_extra(self, extra_type):
        try:
            # Prevent scoring if innings not active
            if not self.state.get('innings_active', False):
                messagebox.showerror("Innings Ended", "Cannot add extras: this innings has ended.", parent=self)
                return
            dialog = ExtraRunsDialog(self, extra_type)
            self.wait_window(dialog)
            if dialog.result:
                self._save_history()
                additional_runs = dialog.result['additional_runs']
                total_extra_runs = 1 + additional_runs
                self.state['totalRuns'] += total_extra_runs
                
                # Safely initialize partnership if missing keys
                if 'runs' not in self.state['partnership']:
                    self.state['partnership']['runs'] = 0
                self.state['partnership']['runs'] += total_extra_runs

                if extra_type == 'wide':
                    self.state['this_over_events'].append(f'{additional_runs}wd' if additional_runs > 0 else 'wd')
                else: # noball
                    # Ensure striker is properly initialized
                    if isinstance(self.state['striker'], str) or not isinstance(self.state['striker'], dict):
                        messagebox.showerror("Error", "No striker selected. Please select a batter first.")
                        return
                    if 'runs' not in self.state['striker']:
                        self.state['striker']['runs'] = 0
                    if 'balls' not in self.state['striker']:
                        self.state['striker']['balls'] = 0
                    if 'balls' not in self.state['partnership']:
                        self.state['partnership']['balls'] = 0
                        
                    self.state['striker']['runs'] += additional_runs
                    self.state['striker']['balls'] += 1
                    self.state['partnership']['balls'] += 1
                    self.state['this_over_events'].append(f'{additional_runs}nb' if additional_runs > 0 else 'nb')
                
                self.update_ui()
                try:
                    self.check_match_end()
                except Exception:
                    pass
        except Exception as e:
            print(f"ERROR in add_extra: {e}")
            traceback.print_exc()
            messagebox.showerror("Error", f"Error adding extra: {e}")

    def show_wicket_dialog(self):
        try:
            # Prevent scoring if innings not active
            if not self.state.get('innings_active', False):
                messagebox.showerror("Innings Ended", "Cannot add wicket: this innings has ended.", parent=self)
                return
            dialog = WicketDialog(self)
            self.wait_window(dialog)
            if dialog.result:
                self._save_history()
                self.state['wickets'] += 1
                self.state['this_over_events'].append('W')
                
                batter_out_key = dialog.result['batter_out_key']
                batter_out = self.state[batter_out_key]
                
                fow_string = f"{self.state['totalRuns']}/{self.state['wickets']} ({batter_out.get('name', 'N/A')}, {self.overs_completed}.{self.balls_in_over})"
                self.state['fall_of_wickets'].append(fow_string)

                # Reset the player who is out
                self.state[batter_out_key] = {"name": "-", "runs": 0, "balls": 0, "image": ""}
                self.state['partnership'] = {"runs": 0, "balls": 0}

                self._end_of_ball(0) # Wicket is a ball bowled
                try:
                    self.check_match_end()
                except Exception:
                    pass
        except Exception as e:
            print(f"ERROR in show_wicket_dialog: {e}")
            traceback.print_exc()
            messagebox.showerror("Error", f"Error in wicket dialog: {e}")

    def _end_of_ball(self, runs):
        self.state['balls_this_over'] = self.balls_in_over + 1
        
        # Update bowler stats
        bowler_name = self.state.get('bowler')
        if bowler_name and bowler_name != '-':
            if bowler_name not in self.state['bowling_card']:
                self.state['bowling_card'][bowler_name] = {'balls': 0, 'runs': 0, 'wickets': 0, 'maidens': 0}
            self.state['bowling_card'][bowler_name]['balls'] += 1
            self.state['bowling_card'][bowler_name]['runs'] += runs

        # Check for end of over
        if self.balls_in_over >= 6:
            self.state['overs'] = f"{self.overs_completed + 1}.0"
            self.state['balls_this_over'] = 0
            self.state['this_over_events'] = []
            self.state['bowler'] = '-' # Clear the bowler at the end of the over
            self.swap_strike()

        else:
            self.state['overs'] = f"{self.overs_completed}.{self.balls_in_over}"
            if runs % 2 != 0:
                self.swap_strike()
        
        # After updating over/wicket counters, check for configured match limits
        try:
            # compute total completed balls
            total_balls = self.overs_completed * 6 + self.balls_in_over
            max_overs = self.state.get('max_overs')
            max_wickets = self.state.get('max_wickets')

            innings_should_end = False
            if max_wickets and self.state.get('wickets', 0) >= max_wickets:
                innings_should_end = True
            if max_overs and self.overs_completed >= int(max_overs):
                # If overs are complete (e.g., 8 overs -> overs_completed == 8)
                innings_should_end = True

            if innings_should_end and self.state.get('innings_active', True):
                # mark innings finished and set target for opponent
                self.state['innings_active'] = False
                try:
                    self.state['target'] = int(self.state.get('totalRuns', 0)) + 1
                except Exception:
                    self.state['target'] = None
                # Inform the user
                messagebox.showinfo('Innings Finished', f"Innings finished. Target set: {self.state.get('target')}", parent=self)
                # Advance innings counter
                self.state['innings_number'] = int(self.state.get('innings_number', 1)) + 1
                # Auto-start second innings if this was the first innings
                if self.state['innings_number'] == 2:
                    # switch batting team
                    prev = self.state.get('battingTeam')
                    other = 'teamA' if prev == 'teamB' else 'teamB'
                    self._save_history()
                    self.state['battingTeam'] = other
                    # Reset scoring variables for chasing team
                    self.state['totalRuns'] = 0
                    self.state['wickets'] = 0
                    self.state['overs'] = "0.0"
                    self.state['balls_this_over'] = 0
                    self.state['fall_of_wickets'] = []
                    self.state['bowling_card'] = {}
                    self.state['this_over_events'] = []
                    self.state['partnership'] = {"runs": 0, "balls": 0}
                    self.state['innings_active'] = True
                    messagebox.showinfo('Second Innings', f"Second innings started for {self.state['teams'][other]['name']}. Target: {self.state.get('target')}", parent=self)
        except Exception:
            pass

        self.update_ui()

    def swap_strike(self):
        try:
            self._save_history()
            self.state['striker'], self.state['nonStriker'] = self.state['nonStriker'], self.state['striker']
            self.update_ui()
        except Exception as e:
            print(f"ERROR in swap_strike: {e}")
            traceback.print_exc()
            messagebox.showerror("Error", f"Error swapping strike: {e}")

    def start_innings(self):
        self._save_history()
        self.state['battingTeam'] = self.batting_var.get()
        # Reset scoring variables
        self.state['totalRuns'] = 0
        self.state['wickets'] = 0
        self.state['overs'] = "0.0"
        self.state['balls_this_over'] = 0
        self.state['fall_of_wickets'] = []
        self.state['bowling_card'] = {}
        self.state['this_over_events'] = []
        self.state['partnership'] = {"runs": 0, "balls": 0}
        # Mark innings active and clear any existing target when starting a fresh innings
        self.state['innings_active'] = True
        # If starting first innings, clear target; if starting second innings target likely already set
        if not self.state.get('target'):
            self.state['target'] = None
        messagebox.showinfo("Innings Started", f"Innings started for {self.state['teams'][self.state['battingTeam']]['name']}.", parent=self)
        self.update_ui()

    def check_match_end(self):
        """Check for chase win during second innings and finalize match."""
        try:
            target = self.state.get('target')
            innings = int(self.state.get('innings_number', 1))
            if innings == 2 and target is not None:
                total = int(self.state.get('totalRuns', 0))
                if total >= int(target):
                    # chasing team won
                    winner_key = self.state.get('battingTeam')
                    winner_name = self.state['teams'].get(winner_key, {}).get('name', winner_key)
                    self._save_history()
                    self.state['innings_active'] = False
                    self.state['winner'] = winner_name
                    messagebox.showinfo('Match Finished', f"{winner_name} has reached the target and won the match!", parent=self)
                    # persist and refresh UI
                    self.save_state()
                    try:
                        self.update_ui()
                    except Exception:
                        pass
        except Exception:
            pass

    def _save_team_names(self):
        self._save_history()
        self.state['teams']['teamA']['name'] = self.teamA_name.get()
        self.state['teams']['teamB']['name'] = self.teamB_name.get()
        self.update_ui()

    def _save_match_info(self):
        self._save_history()
        self.state['match_title'] = self.match_title_entry.get()
        self.state['start_time'] = self.start_time_entry.get()
        # optional numeric fields
        try:
            mo = self.max_overs_entry.get().strip()
            self.state['max_overs'] = int(mo) if mo != '' else None
        except Exception:
            self.state['max_overs'] = None
        try:
            mw = self.max_wickets_entry.get().strip()
            self.state['max_wickets'] = int(mw) if mw != '' else None
        except Exception:
            self.state['max_wickets'] = None
        # target is editable
        t = self.target_entry.get().strip()
        try:
            self.state['target'] = int(t) if t != '' else None
        except Exception:
            self.state['target'] = None
        self.update_ui()

    def add_player(self, team_key):
        entry_widget = self.teamA_player if team_key == 'teamA' else self.teamB_player
        player_name = entry_widget.get()
        if player_name:
            self._save_history()
            self.state['teams'][team_key]['players'].append({'name': player_name, 'runs': 0, 'balls': 0, 'image': ''})
            entry_widget.delete(0, tk.END)
            self.update_ui()

    def remove_player(self, team_key):
        listbox = self.teamA_list if team_key == 'teamA' else self.teamB_list
        selected_indices = listbox.curselection()
        if not selected_indices:
            messagebox.showerror("Error", "Please select a player to remove.", parent=self)
            return
        
        self._save_history()
        # Reverse sort indices to avoid index shifting issues while deleting
        for i in sorted(selected_indices, reverse=True):
            del self.state['teams'][team_key]['players'][i]
        self.update_ui()

    def _on_player_select(self, team_key):
        """Handles double-click on a player list. Sets the bowler if a player from the bowling team is selected."""
        batting_team = self.state.get('battingTeam')
        
        # Do nothing if the selected player is from the team that is currently batting.
        if team_key == batting_team:
            messagebox.showinfo("Info", "This player is on the batting team. Use 'Set Striker' or 'Set Non-Striker' buttons to assign batters.", parent=self)
            return

        # Determine which listbox was clicked and get the selection
        listbox = self.teamA_list if team_key == 'teamA' else self.teamB_list
        selected_indices = listbox.curselection()

        if not selected_indices:
            return # Nothing selected

        player_index = selected_indices[0]
        player_data = self.state['teams'][team_key]['players'][player_index]
        player_name = player_data.get('name')

        self._save_history()
        self.state['bowler'] = player_name

        # Ensure the bowler has an entry in the bowling card immediately
        if player_name not in self.state['bowling_card']:
            self.state['bowling_card'][player_name] = {'balls': 0, 'runs': 0, 'wickets': 0, 'maidens': 0}

        self.update_ui()

    def _select_striker(self):
        self._select_batter('striker')

    def _select_nonstriker(self):
        self._select_batter('nonStriker')

    def _select_batter(self, role):
        # Determine which listbox is active
        team_key = None
        listbox = None
        if self.teamA_list.curselection():
            team_key, listbox = 'teamA', self.teamA_list
        elif self.teamB_list.curselection():
            team_key, listbox = 'teamB', self.teamB_list
        
        if not listbox:
            messagebox.showerror("Error", "Please select a player from a team list.", parent=self)
            return

        player_index = listbox.curselection()[0]
        player_data = self.state['teams'][team_key]['players'][player_index]

        self._save_history()
        self.state[role] = player_data.copy()
        self.update_ui()

    # Placeholder methods for unimplemented features
    def add_team_logo(self, team_key):
        """Opens a file dialog to select and save a team logo."""
        filepath = filedialog.askopenfilename(
            title="Select Team Logo",
            filetypes=(("Image files", "*.png *.jpg *.jpeg *.gif"), ("All files", "*.*")),
            parent=self
        )
        if filepath:
            self._save_history()
            filename = os.path.basename(filepath)
            self.state['teams'][team_key]['logo'] = filename
            self.update_ui()
            messagebox.showinfo("Logo Updated", f"Logo for {self.state['teams'][team_key]['name']} has been updated.", parent=self)

    def add_player_image(self, team_key):
        """Opens a file dialog to select and save a player's image."""
        listbox = self.teamA_list if team_key == 'teamA' else self.teamB_list
        selected_indices = listbox.curselection()
        if not selected_indices:
            messagebox.showerror("Error", "Please select a player from the list before adding a picture.", parent=self)
            return

        player_index = selected_indices[0]
        filepath = filedialog.askopenfilename(
            title=f"Select Picture for {self.state['teams'][team_key]['players'][player_index]['name']}",
            filetypes=(("Image files", "*.png *.jpg *.jpeg *.gif"), ("All files", "*.*")),
            parent=self
        )
        if filepath:
            self._save_history()
            self.state['teams'][team_key]['players'][player_index]['image'] = os.path.basename(filepath)
            self.update_ui()
    
    def rename_player(self, team_key):
        """Renames a selected player in the list."""
        listbox = self.teamA_list if team_key == 'teamA' else self.teamB_list
        selected_indices = listbox.curselection()
        if not selected_indices:
            messagebox.showerror("Error", "Please select a player to rename.", parent=self)
            return

        player_index = selected_indices[0]
        old_name = self.state['teams'][team_key]['players'][player_index]['name']

        new_name = simpledialog.askstring("Rename Player", "Enter new name:", initialvalue=old_name, parent=self)

        if new_name and new_name != old_name:
            self._save_history()
            # Update in the main player list
            self.state['teams'][team_key]['players'][player_index]['name'] = new_name
            # Update if the player is the current striker, non-striker, or bowler
            if self.state['striker']['name'] == old_name:
                self.state['striker']['name'] = new_name
            if self.state['nonStriker']['name'] == old_name:
                self.state['nonStriker']['name'] = new_name
            if self.state['bowler'] == old_name:
                self.state['bowler'] = new_name
            # Update the key in the bowling card
            if old_name in self.state['bowling_card']:
                self.state['bowling_card'][new_name] = self.state['bowling_card'].pop(old_name)
            self.update_ui()

    def show_player_stats_overlay(self, team_key):
        """Shows or hides the player statistics card overlay for the selected player."""
        listbox = self.teamA_list if team_key == 'teamA' else self.teamB_list
        selected_indices = listbox.curselection()
        if not selected_indices:
            messagebox.showerror("Error", "Please select a player to show their card.", parent=self)
            return

        player_index = selected_indices[0]
        player_data = self.state['teams'][team_key]['players'][player_index]
        player_name = player_data.get('name')

        self._save_history()
        
        # Toggle visibility: if the same player is clicked, hide; otherwise, show.
        if self.state.get('player_card_visible') and self.state.get('player_card_player_name') == player_name:
            self.state['player_card_visible'] = False
            self.state['player_card_player_name'] = None
        else:
            self.state['player_card_visible'] = True
            self.state['player_card_player_name'] = player_name

        self.update_ui()

    # --- Menu and migration helpers ---
    def _create_menus(self):
        menubar = tk.Menu(self)
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Exit", command=self._on_closing)
        menubar.add_cascade(label="File", menu=file_menu)
        self.config(menu=menubar)

    # Series/menu helpers removed — app provides Save/Load match functions via the Match Info tab.

    def load_match_into_main(self, match_id):
        """Loads a saved snapshot and writes it to the main match_data.json file.

        This effectively migrates a saved tournament match into the active match file.
        """
        snapshot = state_manager.load_match_snapshot(match_id)
        if not snapshot:
            messagebox.showerror("Error", f"Snapshot {match_id} not found.", parent=self)
            return False
        self._save_history()
        # Merge with defaults to ensure UI keys exist
        base = state_manager.default_state()
        base.update(snapshot)
        self.state = base
        # Persist to the authoritative match file
        try:
            state_manager.save_state(self.state)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to write match_data.json: {e}", parent=self)
            return False
        self.update_ui()
        messagebox.showinfo("Loaded", f"Loaded match {match_id} into active match_data.json", parent=self)
        return True

    def save_active_match_as(self, label=None, match_id=None):
        """Save the current active state into a new match snapshot and assign it.

        If `match_id` is None, a timestamp-based id is created. `label` is optional.
        """
        try:
            import time
            mid = match_id or str(int(time.time()))
            self._save_history()
            state_manager.save_match_snapshot(mid, self.state)
            # set assigned id so scoring auto-saves to this snapshot
            self.state['assigned_match_id'] = mid
            # store label in a simple tournaments-like index file for discoverability
            # ensure index entry exists (no duplicates)
            self._index_add_or_update(mid, label or self.state.get('match_title') or mid)
            self.save_state()
            messagebox.showinfo('Saved', f'Saved match as {mid}', parent=self)
            return mid
        except Exception as e:
            messagebox.showerror('Error', f'Failed to save match: {e}', parent=self)
            return None

    def load_saved_match_dialog(self):
        matches = self.get_all_saved_matches()
        if not matches:
            messagebox.showinfo('No Matches', 'No saved matches found.', parent=self)
            return False
        prompt = 'Saved matches:\n' + '\n'.join([f"{m['id']} - {m['label']}" for m in matches]) + '\n\nEnter match id to load:'
        mid = simpledialog.askstring('Load Match', prompt, parent=self)
        if not mid:
            return False
        return self.load_match_into_main(mid)

    def get_all_saved_matches(self):
        """Returns a list of saved matches across tournaments with {'id','label'} entries."""
        # Collect unique matches from tournaments index (preserve order) then filesystem
        from collections import OrderedDict
        unique = OrderedDict()
        tournaments = state_manager.load_tournaments()
        for key, meta in tournaments.items():
            for m in meta.get('matches', []):
                mid = m.get('id')
                if not mid:
                    continue
                if mid not in unique:
                    unique[mid] = m.get('label') or mid

        # include any match_*.json files that might exist but are not in tournaments
        try:
            match_data_basename = os.path.basename(state_manager.MATCH_FILE)
            for fname in sorted(os.listdir(state_manager.BASE_DIR)):
                # skip the canonical match_data.json file
                if fname == match_data_basename:
                    continue
                if fname.startswith('match_') and fname.endswith('.json'):
                    mid = fname[len('match_'):-len('.json')]
                    if mid not in unique:
                        s = state_manager.load_match_snapshot(mid)
                        lbl = s.get('match_title') if isinstance(s, dict) else mid
                        unique[mid] = lbl or mid
        except Exception:
            pass

        return [{'id': k, 'label': v} for k, v in unique.items()]

    def _index_add_or_update(self, match_id, label=None):
        """Ensure the saved-matches index contains a single entry for match_id, set label if provided."""
        tours = state_manager.load_tournaments()
        key = '_saved_matches'
        if key not in tours:
            tours[key] = {'name': 'Saved Matches', 'best_of': 1, 'matches': []}
        # find existing entry
        found = False
        for m in tours[key].setdefault('matches', []):
            if m.get('id') == match_id:
                if label is not None:
                    m['label'] = label
                found = True
                break
        if not found:
            tours[key]['matches'].append({'id': match_id, 'label': label or match_id})
        state_manager.save_tournaments(tours)

    def get_match_meta(self, match_id):
        """Return metadata for a saved match snapshot: id, match_title, start_time."""
        s = state_manager.load_match_snapshot(match_id)
        if not s:
            return None
        return {'id': match_id, 'label': s.get('match_title') or match_id, 'start_time': s.get('start_time')}

    def get_match_snapshot(self, match_id):
        """Return the raw saved snapshot dict for a match id (or None)."""
        return state_manager.load_match_snapshot(match_id)

    def create_match(self, label=None, start_time=None, match_id=None):
        """Create a new match snapshot and add to saved matches index.

        Returns the new match id.
        """
        import time
        mid = match_id or str(int(time.time()))
        new_state = state_manager.default_state()
        if label:
            new_state['match_title'] = label
        if start_time:
            new_state['start_time'] = start_time
        # preserve optional controls if present in the fields
        try:
            mo = int(self.max_overs_entry.get().strip()) if hasattr(self, 'max_overs_entry') and self.max_overs_entry.get().strip() != '' else None
        except Exception:
            mo = None
        try:
            mw = int(self.max_wickets_entry.get().strip()) if hasattr(self, 'max_wickets_entry') and self.max_wickets_entry.get().strip() != '' else None
        except Exception:
            mw = None
        try:
            t = int(self.target_entry.get().strip()) if hasattr(self, 'target_entry') and self.target_entry.get().strip() != '' else None
        except Exception:
            t = None
        new_state['max_overs'] = mo
        new_state['max_wickets'] = mw
        new_state['target'] = t
        state_manager.save_match_snapshot(mid, new_state)
        # add/update index entry without duplicating
        self._index_add_or_update(mid, label or new_state.get('match_title') or mid)
        return mid

    def delete_match(self, match_id):
        """Delete match snapshot and remove from index."""
        ok = state_manager.delete_match_snapshot(match_id)
        if ok:
            tours = state_manager.load_tournaments()
            changed = False
            for k, v in list(tours.items()):
                matches = v.get('matches', [])
                new_matches = [m for m in matches if m.get('id') != match_id]
                if len(new_matches) != len(matches):
                    tours[k]['matches'] = new_matches
                    changed = True
            if changed:
                state_manager.save_tournaments(tours)
        return ok

    def rename_match(self, match_id, new_label=None, new_start_time=None):
        s = state_manager.load_match_snapshot(match_id)
        if not s:
            return False
        if new_label is not None:
            s['match_title'] = new_label
        if new_start_time is not None:
            s['start_time'] = new_start_time
        # allow updating max_overs, max_wickets and target when editing
        try:
            if hasattr(self, 'max_overs_entry'):
                mo = self.max_overs_entry.get().strip()
                s['max_overs'] = int(mo) if mo != '' else None
        except Exception:
            s['max_overs'] = s.get('max_overs')
        try:
            if hasattr(self, 'max_wickets_entry'):
                mw = self.max_wickets_entry.get().strip()
                s['max_wickets'] = int(mw) if mw != '' else None
        except Exception:
            s['max_wickets'] = s.get('max_wickets')
        try:
            if hasattr(self, 'target_entry'):
                t = self.target_entry.get().strip()
                s['target'] = int(t) if t != '' else None
        except Exception:
            s['target'] = s.get('target')
        state_manager.save_match_snapshot(match_id, s)
        # update index
        tours = state_manager.load_tournaments()
        changed = False
        for k, v in tours.items():
            for m in v.get('matches', []):
                if m.get('id') == match_id:
                    if new_label is not None:
                        m['label'] = new_label
                        changed = True
        if changed:
            state_manager.save_tournaments(tours)
        return True

    def assign_and_load_match(self, match_id):
        """Load a saved snapshot into active state and mark it assigned (auto-save target)."""
        snapshot = state_manager.load_match_snapshot(match_id)
        if not snapshot:
            messagebox.showerror('Error', f'Match {match_id} not found.', parent=self)
            return False
        self._save_history()
        base = state_manager.default_state()
        base.update(snapshot)
        self.state = base
        self.state['assigned_match_id'] = match_id
        self.save_state()
        self.update_ui()
        return True

    def unassign_current_match(self):
        if 'assigned_match_id' in self.state:
            self._save_history()
            self.state.pop('assigned_match_id', None)
            self.save_state()
            self.update_ui()
            return True
        return False

    def save_current_to_match(self, match_id):
        try:
            state_manager.save_match_snapshot(match_id, self.state)
            # update index label if necessary
            # ensure index entry exists and label updated
            self._index_add_or_update(match_id, self.state.get('match_title') or None)
            return True
        except Exception:
            return False

    # Match-management helpers removed; use Save/Load match controls only.
    
    def load_match_snapshot(self, match_id):
        """Loads a saved match snapshot and replaces the current state with it."""
        snapshot = state_manager.load_match_snapshot(match_id)
        if not snapshot:
            messagebox.showerror("Error", f"Match snapshot '{match_id}' not found.", parent=self)
            return False
        # Save current state to history and replace
        self._save_history()
        base = state_manager.default_state()
        base.update(snapshot)
        self.state = base
        self.update_ui()
        messagebox.showinfo("Loaded", f"Loaded match snapshot {match_id}.", parent=self)
        return True

    def get_tournaments(self):
        return state_manager.load_tournaments()
    # --- Tournament / Series helpers ---
    # Series helpers removed.

    def delete_match(self, match_id):
        if messagebox.askyesno("Delete Match", f"Delete match snapshot '{match_id}'?", parent=self):
            ok = state_manager.delete_match_snapshot(match_id)
            if ok:
                # also remove from any tournaments
                tournaments = state_manager.load_tournaments()
                changed = False
                for k, v in list(tournaments.items()):
                    matches = v.get('matches', [])
                    new_matches = [m for m in matches if m.get('id') != match_id]
                    if len(new_matches) != len(matches):
                        tournaments[k]['matches'] = new_matches
                        changed = True
                if changed:
                    state_manager.save_tournaments(tournaments)
                messagebox.showinfo("Deleted", "Match snapshot deleted.", parent=self)
            else:
                messagebox.showerror("Error", "Failed to delete match snapshot.", parent=self)
            return ok
        return False

if __name__ == "__main__":
    print("Controller starting...")
    app = ScorecardController()
    app.mainloop()
    print("Controller stopped.")
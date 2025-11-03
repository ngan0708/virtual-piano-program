import pygame
from pygame import mixer
import piano_lists as pl
import time
from music21 import note, stream, environment

pygame.init()
pygame.mixer.set_num_channels(50)

# Configure music21 for MuseScore
us = environment.UserSettings()
us['midiPath'] = '/Applications/MuseScore 4.app/Contents/MacOS/mscore'


# Constants
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 400

# Game states
SHOWING_MENU = 0
PLAYING_PIANO = 1

# ----------------------------- MIDI RECORDER -----------------------------
class MidiRecorder:
    def __init__(self):
        self.track = []
        self.start_time = None
        self.melody = None

    def start(self):
        self.start_time = time.time()

    def record_note_on(self, note_name, velocity=64):
        if self.start_time is None:
            self.start()
        elapsed = time.time() - self.start_time
        self.track.append(('on', note_name, velocity, elapsed))

    def record_note_off(self, note_name, velocity=64):
        if self.start_time is None:
            self.start()
        elapsed = time.time() - self.start_time
        self.track.append(('off', note_name, velocity, elapsed))

    def save(self, filename="recording.mid"):
        # Create melody using music21
        self.melody = stream.Stream()
        
        # Process recorded notes
        current_notes = {}
        for ev in self.track:
            msg_type, note_name, vel, t = ev
            
            if msg_type == 'on':
                current_notes[note_name] = t
            elif msg_type == 'off' and note_name in current_notes:
                start_time = current_notes[note_name]
                duration = t - start_time
                
                # Create music21 note with proper duration
                quarter_length = max(0.25, duration * 2)  # Convert to quarter note lengths
                music_note = note.Note(note_name, quarterLength=quarter_length)
                music_note.offset = start_time * 2  # Set offset in quarter lengths
                
                self.melody.append(music_note)
                del current_notes[note_name]
        
        # Save using music21
        if len(self.melody.notes) > 0:
            self.melody.write('midi', fp=filename)
            print(f"✅ Saved MIDI file as {filename} with {len(self.melody.notes)} notes")
            return True
        else:
            print("❌ No notes recorded to save")
            return False

    def open_in_musescore(self):
        if self.melody and len(self.melody.notes) > 0:
            try:
                self.melody.show('midi')
                print("🎵 Opening in MuseScore...")
                return True
            except Exception as e:
                print(f"Could not open MuseScore: {e}")
                return False
        else:
            print("❌ No melody to show. Please save a recording first.")
            return False
        
    def reset(self):
        self.track.clear()
        self.start_time = None
        self.melody = None

# ----------------------------- CLASS: Hand -----------------------------
class Hand:
   def __init__(self, name, octave, labels, is_left_hand=True):
       self.name = name
       self.octave = octave
       self.labels = labels
       self.is_left_hand = is_left_hand


   def draw(self, screen, font, height, camera_x=0):
       x_base = (self.octave * 245) - 175 - camera_x 
      
       # Check if hand rectangle is visible on screen
       screen_width = screen.get_width()
       if x_base + 245 < 0 or x_base > screen_width:
           return
          
       fill_color = 'lightblue' if self.is_left_hand else 'lightcoral'
       border_color = 'darkblue' if self.is_left_hand else 'darkred'


       pygame.draw.rect(screen, fill_color, [x_base, height - 60, 245, 30], 0, 4)
       pygame.draw.rect(screen, border_color, [x_base, height - 60, 245, 30], 4, 4)


       white_indices = [0, 2, 4, 5, 7, 9, 11]
       black_indices = [1, 3, 6, 8, 10]


       for i in white_indices:
           text = font.render(self.labels[i], True, 'black')
           screen.blit(text, (x_base + 10 + i * 20, height - 50))


       for i in black_indices:
           text = font.render(self.labels[i], True, 'midnightblue')
           screen.blit(text, (x_base + 10 + i * 20, height - 50))

# ----------------------------- CLASS: Piano -----------------------------
class Piano:
   def __init__(self, screen, fonts):
       self.screen = screen
       self.font, self.medium_font, self.small_font = fonts
       self.key_width = 35
       self.TOTAL_WIDTH = len(pl.white_notes) * self.key_width
       self.HEIGHT = 400
       self.camera_x = 0

       # Notes
       self.white_notes = pl.white_notes
       self.black_notes = pl.black_notes
       self.black_labels = pl.black_labels

       # Sounds
       self.white_sounds = [mixer.Sound(f'assets/notes/assets_notes_{n}.wav') for n in self.white_notes]
       self.black_sounds = [mixer.Sound(f'assets/notes/assets_notes_{n}.wav') for n in self.black_notes]

       self.active_whites = []
       self.active_blacks = []


   def draw(self):
       white_rects, black_rects = [], []
       piano_top = self.HEIGHT - 300

       # --- Draw white keys ---
       for i in range(len(self.white_notes)):
           x = i * self.key_width - self.camera_x
           rect = pygame.Rect(x, piano_top, self.key_width, 300)
           pygame.draw.rect(self.screen, 'white', rect, 0, 2)
           pygame.draw.rect(self.screen, 'black', rect, 2, 2)
           white_rects.append(rect)
           if x + self.key_width > 0 and x < self.screen.get_width():
               lbl = self.medium_font.render(self.white_notes[i % len(self.white_notes)], True, 'black')
               self.screen.blit(lbl, (x + 3, self.HEIGHT - 20))
           # Highlight active whites
           for w in self.active_whites:
               if w[0] == i and w[1] > 0:
                   pygame.draw.rect(self.screen, 'green', rect, 2, 2)
                   w[1] -= 1

       # --- Draw black keys ---
       skip_count, last_skip, skip_track = 0, 2, 2
       black_w, black_h = max(8, int(self.key_width * 0.7)), 200
       for i in range(len(self.black_notes)):
           x = 23 + (i * self.key_width) + (skip_count * self.key_width) - self.camera_x
           rect = pygame.Rect(x, piano_top, black_w, black_h)
           pygame.draw.rect(self.screen, 'black', rect, 0, 2)
           black_rects.append(rect)
           if x + black_w > 0 and x < self.screen.get_width():
               lbl = self.small_font.render(self.black_labels[i % len(self.black_labels)], True, 'white')
               self.screen.blit(lbl, (x + 2, self.HEIGHT - 120))
           # Highlight active blacks
           for b in self.active_blacks:
               if b[0] == i and b[1] > 0:
                   pygame.draw.rect(self.screen, 'green', rect, 2, 2)
                   b[1] -= 1

           skip_track += 1
           if last_skip == 2 and skip_track == 3:
               last_skip, skip_track, skip_count = 3, 0, skip_count + 1
           elif last_skip == 3 and skip_track == 2:
               last_skip, skip_track, skip_count = 2, 0, skip_count + 1

       return white_rects, black_rects

# ----------------------------- CLASS: PianoApp -----------------------------
class PianoApp:
   def __init__(self):
       self.WIDTH, self.HEIGHT = 1200, 400
       self.screen = pygame.display.set_mode([self.WIDTH, self.HEIGHT])
       pygame.display.set_caption("The First Piano")


       font = pygame.font.Font('assets/Biscuit.ttf', 48)
       medium_font = pygame.font.Font('assets/Biscuit.ttf', 15)
       small_font = pygame.font.Font('assets/Biscuit.ttf', 10)
       self.menu_font = pygame.font.Font('assets/Biscuit.ttf', 20)  
       self.fonts = (font, medium_font, small_font)

       self.piano = Piano(self.screen, self.fonts)
       self.left_hand = Hand("Left", 4, pl.left_hand, is_left_hand=True)
       self.right_hand = Hand("Right", 5, pl.right_hand, is_left_hand=False)

       # Camera dragging
       self.is_dragging = False
       self.drag_last_x = 0
       self.scroll_speed = 60

       # Octaves
       self.left_oct = 4
       self.right_oct = 5

       # Clock and state management
       self.clock = pygame.time.Clock()
       self.quit = False  # Changed from run to quit for menu system
       self.current_state = SHOWING_MENU  # Start with menu
       
       # MIDI recorder
       self.recorder = MidiRecorder()
       self.recording = True
       self.recording_count = 1  # Counter for sequential MIDI filenames

   def draw_menu(self):
       self.screen.fill('khaki')
       title_text = self.fonts[0].render("PIANO GAME", False, 'darkred')
       user_text = self.fonts[1].render("Press SPACE to play piano, Q to quit", False, 'darkred')
       self.screen.blit(title_text, (SCREEN_WIDTH//4 - 10  - title_text.get_width()//2, SCREEN_HEIGHT//2 - 50))
       self.screen.blit(user_text, (SCREEN_WIDTH//4 - 10  - user_text.get_width()//2, SCREEN_HEIGHT//2))
       draw_box = pygame.draw.rect(self.screen, 'darkred', (SCREEN_WIDTH//2 - 30, 0, 630, 600))
       instruction = self.fonts[0].render("How to play??", False, 'khaki')
       self.screen.blit(instruction, (SCREEN_WIDTH//2 + 300 - instruction.get_width()//2, SCREEN_HEIGHT//2 - 155))
       menu_text = ["- Use the computer keyboard or mouse to play notes", 
                    "- Each rectangle is labeled with a keyboard key",
                    "- You can use both hands: ",
                    "      + Right hand: red rectangle",
                    "      + Left hand: blue rectangle",
                    "- Octave shifting:",
                    "      + Right hand: LEFT arrow to shift octave down, RIGHT arrow to shift octave up",
                    "      + Left hand: DOWN arrow to shift octave down, UP arrow to shift octave up" ]
       for i, line in enumerate(menu_text):
           text_surf = self.fonts[1].render(line, True, 'khaki')
           self.screen.blit(text_surf, (SCREEN_WIDTH//2 + 30, SCREEN_HEIGHT//2 - 80 + i * 30))

   def draw_title(self):
       lbl = self.fonts[0].render('Play the keys, Feel the vibes!', False, 'white')
       self.screen.blit(lbl, (350, 18))
       lbl = self.fonts[0].render('Play the keys, Feel the vibes!', False, 'black')
       self.screen.blit(lbl, (352, 20))

   def scroll_to_octave(self, octave):
       """Auto scroll camera to show the specified octave in the center of screen"""
       # Each octave has 7 white keys, and each white key is 35 pixels wide
       octave_start_x = (octave - 1) * 7 * self.piano.key_width 
       octave_center_x = octave_start_x + (3.5 * self.piano.key_width) 
      
       # Center the octave on screen
       target_camera_x = octave_center_x - (self.WIDTH // 2)
      
       # Clamp to valid camera bounds
       self.piano.camera_x = max(0, min(target_camera_x, self.piano.TOTAL_WIDTH - self.WIDTH))

   def handle_piano_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit = True
                return

            # Return to menu with key 1
            if event.type == pygame.KEYDOWN and event.key == pygame.K_1:
                self.current_state = SHOWING_MENU
                return
                
            # Save MIDI file with key 2
            if event.type == pygame.KEYDOWN and event.key == pygame.K_2:
                filename = f"piano_recording_{self.recording_count}.mid"
                self.recorder.save(filename)
                self.recording_count += 1
                return

            # Open in MuseScore with key 3
            if event.type == pygame.KEYDOWN and event.key == pygame.K_3:
                self.recorder.open_in_musescore()
                return
            
            if event.type == pygame.KEYDOWN and event.key == pygame.K_4:
                self.recorder.reset()
                return
            
            # Mouse handling for piano
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 3:
                    self.is_dragging = True
                    self.drag_last_x = event.pos[0]
                if event.button == 1:
                    white_keys, black_keys = self.piano.draw()
                    for i, rect in enumerate(black_keys):
                        if rect.collidepoint(event.pos):
                            if self.piano.black_sounds[i] is not None:
                                self.piano.black_sounds[i].play()
                                self.piano.active_blacks.append([i, 60])
                                if self.recording:
                                    self.recorder.record_note_on(pl.black_labels[i])
                            break
                    else:
                        for i, rect in enumerate(white_keys):
                            if rect.collidepoint(event.pos):
                                if self.piano.white_sounds[i] is not None:
                                    self.piano.white_sounds[i].play()
                                    self.piano.active_whites.append([i, 60])
                                    if self.recording:
                                        self.recorder.record_note_on(pl.white_notes[i])

            if event.type == pygame.MOUSEBUTTONUP and event.button == 3:
                self.is_dragging = False

            if event.type == pygame.MOUSEMOTION and self.is_dragging:
                self.piano.camera_x -= event.rel[0]

            if event.type == pygame.MOUSEWHEEL:
                self.piano.camera_x -= event.x * self.scroll_speed
                self.piano.camera_x -= event.y * (self.scroll_speed // 2)
             # Keyboard input for piano
            if event.type == pygame.KEYDOWN:
                # Left hand keys mapping
                left_key_mapping = {
                    pygame.K_z: 'Z', pygame.K_s: 'S', pygame.K_x: 'X',
                    pygame.K_d: 'D', pygame.K_c: 'C', pygame.K_v: 'V',
                    pygame.K_g: 'G', pygame.K_b: 'B', pygame.K_h: 'H',
                    pygame.K_n: 'N', pygame.K_j: 'J', pygame.K_m: 'M'
                }
                
                # Right hand keys mapping 
                right_key_mapping = {
                    pygame.K_r: 'R', pygame.K_5: '5', pygame.K_t: 'T',
                    pygame.K_6: '6', pygame.K_y: 'Y', pygame.K_u: 'U',
                    pygame.K_8: '8', pygame.K_i: 'I', pygame.K_9: '9',
                    pygame.K_o: 'O', pygame.K_0: '0', pygame.K_p: 'P'
                }
                
                # Check left hand keys
                if event.key in left_key_mapping:
                    key_char = left_key_mapping[event.key]
                    left_dict = {
                        'Z': f'C{self.left_oct}', 'S': f'C#{self.left_oct}', 'X': f'D{self.left_oct}',
                        'D': f'D#{self.left_oct}', 'C': f'E{self.left_oct}', 'V': f'F{self.left_oct}',
                        'G': f'F#{self.left_oct}', 'B': f'G{self.left_oct}', 'H': f'G#{self.left_oct}',
                        'N': f'A{self.left_oct}', 'J': f'A#{self.left_oct}', 'M': f'B{self.left_oct}'
                    }
                    if key_char in left_dict:
                        note = left_dict[key_char]
                        if '#' in note:
                            try:
                                index = pl.black_labels.index(note)
                                if self.piano.black_sounds[index] is not None:
                                    self.piano.black_sounds[index].play(0, 1000)
                                    self.piano.active_blacks.append([index, 60])
                                    if self.recording:
                                        self.recorder.record_note_on(note)
                            except ValueError:
                                pass
                        else:
                            try:
                                index = pl.white_notes.index(note)
                                if self.piano.white_sounds[index] is not None:
                                    self.piano.white_sounds[index].play(0, 1000)
                                    self.piano.active_whites.append([index, 60])
                                    if self.recording:
                                        self.recorder.record_note_on(note)
                            except ValueError:
                                pass
                # Check right hand keys
                if event.key in right_key_mapping:
                    key_char = right_key_mapping[event.key]
                    right_dict = {
                        'R': f'C{self.right_oct}', '5': f'C#{self.right_oct}', 'T': f'D{self.right_oct}',
                        '6': f'D#{self.right_oct}', 'Y': f'E{self.right_oct}', 'U': f'F{self.right_oct}',
                        '8': f'F#{self.right_oct}', 'I': f'G{self.right_oct}', '9': f'G#{self.right_oct}',
                        'O': f'A{self.right_oct}', '0': f'A#{self.right_oct}', 'P': f'B{self.right_oct}'
                    }
                    
                    if key_char in right_dict:
                        note = right_dict[key_char]
                        if '#' in note:
                            try:
                                index = pl.black_labels.index(note)
                                if self.piano.black_sounds[index] is not None:
                                    self.piano.black_sounds[index].play(0, 1000)
                                    self.piano.active_blacks.append([index, 60])
                                    if self.recording:
                                        self.recorder.record_note_on(note)
                            except ValueError:
                                pass
                        else:
                            try:
                                index = pl.white_notes.index(note)
                                if self.piano.white_sounds[index] is not None:
                                    self.piano.white_sounds[index].play(0, 1000)
                                    self.piano.active_whites.append([index, 60])
                                    if self.recording:
                                        self.recorder.record_note_on(note)
                            except ValueError:
                                pass

                # Octave shifting
                if event.key == pygame.K_RIGHT and self.right_oct < 8:
                    self.right_oct += 1
                    self.right_hand.octave = self.right_oct
                    self.scroll_to_octave(self.right_oct)
                if event.key == pygame.K_LEFT and self.right_oct > 0:
                    self.right_oct -= 1
                    self.right_hand.octave = self.right_oct
                    self.scroll_to_octave(self.right_oct)
                if event.key == pygame.K_UP and self.left_oct < 8:
                    self.left_oct += 1
                    self.left_hand.octave = self.left_oct
                    self.scroll_to_octave(self.left_oct)
                if event.key == pygame.K_DOWN and self.left_oct > 0:
                    self.left_oct -= 1
                    self.left_hand.octave = self.left_oct
                    self.scroll_to_octave(self.left_oct)

            # Handle key releases for note_off events
            if event.type == pygame.KEYUP:
                left_key_mapping = {
                    pygame.K_z: 'Z', pygame.K_s: 'S', pygame.K_x: 'X',
                    pygame.K_d: 'D', pygame.K_c: 'C', pygame.K_v: 'V',
                    pygame.K_g: 'G', pygame.K_b: 'B', pygame.K_h: 'H',
                    pygame.K_n: 'N', pygame.K_j: 'J', pygame.K_m: 'M'
                }
                
                right_key_mapping = {
                    pygame.K_r: 'R', pygame.K_5: '5', pygame.K_t: 'T',
                    pygame.K_6: '6', pygame.K_y: 'Y', pygame.K_u: 'U',
                    pygame.K_8: '8', pygame.K_i: 'I', pygame.K_9: '9',
                    pygame.K_o: 'O', pygame.K_0: '0', pygame.K_p: 'P'
                }

                for mapping in [left_key_mapping, right_key_mapping]:
                    if event.key in mapping:
                        key_char = mapping[event.key]
                        left_dict = {
                            'Z': f'C{self.left_oct}', 'S': f'C#{self.left_oct}', 'X': f'D{self.left_oct}',
                            'D': f'D#{self.left_oct}', 'C': f'E{self.left_oct}', 'V': f'F{self.left_oct}',
                            'G': f'F#{self.left_oct}', 'B': f'G{self.left_oct}', 'H': f'G#{self.left_oct}',
                            'N': f'A{self.left_oct}', 'J': f'A#{self.left_oct}', 'M': f'B{self.left_oct}'
                        }
                        right_dict = {
                            'R': f'C{self.right_oct}', '5': f'C#{self.right_oct}', 'T': f'D{self.right_oct}',
                            '6': f'D#{self.right_oct}', 'Y': f'E{self.right_oct}', 'U': f'F{self.right_oct}',
                            '8': f'F#{self.right_oct}', 'I': f'G{self.right_oct}', '9': f'G#{self.right_oct}',
                            'O': f'A{self.right_oct}', '0': f'A#{self.right_oct}', 'P': f'B{self.right_oct}'
                        }
                        note_name = left_dict.get(key_char, right_dict.get(key_char, None))
                        if note_name and self.recording:
                            self.recorder.record_note_off(note_name)

   def handle_menu_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit = True
                return
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.current_state = PLAYING_PIANO
                elif event.key == pygame.K_q:
                    self.quit = True

   def draw_piano_screen(self):
        self.screen.fill('white')
        white_keys, black_keys = self.piano.draw()
        self.left_hand.draw(self.screen, self.fonts[1], self.HEIGHT, self.piano.camera_x)
        self.right_hand.draw(self.screen, self.fonts[1], self.HEIGHT, self.piano.camera_x)
        self.draw_title()
        
        # Draw return to menu instruction
        menu_text = self.fonts[1].render('Press 1 to return to Menu', True, 'black')
        self.screen.blit(menu_text, (10, self.HEIGHT - 390))
        
        # Draw save MIDI instruction
        save_text = self.fonts[1].render('Press 2 to save MIDI file', True, 'black')
        self.screen.blit(save_text, (10, self.HEIGHT - 370))
        
        # Draw open MuseScore instruction
        musescore_text = self.fonts[1].render('Press 3 to open in MuseScore', True, 'black')
        self.screen.blit(musescore_text, (10, self.HEIGHT - 350))

        # Draw reset instruction
        reset_text = self.fonts[1].render('Press 4 to reset sheet', True, 'black')
        self.screen.blit(reset_text, (10, self.HEIGHT - 330))

   def main_loop(self):
        while not self.quit:
            self.clock.tick(60)

            if self.current_state == SHOWING_MENU:
                self.handle_menu_events()
                self.draw_menu()
            elif self.current_state == PLAYING_PIANO:
                self.handle_piano_events()
                self.draw_piano_screen()
                # Clamp camera
                self.piano.camera_x = max(0, min(self.piano.camera_x, self.piano.TOTAL_WIDTH - self.WIDTH))

            pygame.display.flip()
        
        pygame.quit()

# ----------------------------- RUN APP -----------------------------
if __name__ == "__main__":
    app = PianoApp()
    app.main_loop()

    
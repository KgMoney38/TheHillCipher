#Kody Graham
#Linear Algebra
#11/25/2025

import tkinter as tk
from tkinter import messagebox
import math

#This gets the determinant of a 2x2 matrix mod m
def det_mod_2x2(mat, m):
    a, b = mat[0]
    c, d = mat[1]
    return (a * d - b * c) % m

#This finds the modular inverse of a mod m
def mod_inverse(a, m):
    a = a % m
    for x in range(1, m):
        if (a * x) % m == 1:
            return x
    raise ValueError(f"{a} has no inverse modulo {m}")

#This splits our list of numbers into blocks
def blocks_from_numbers(nums, block_size):
    blocks = []
    for i in range(0, len(nums), block_size):
        block = nums[i:i + block_size]
        if len(block) == block_size:
            blocks.append(block)
    return blocks

#This does matrix * vector mod m and also returns our raw sums
def mat_vec_mul_mod(mat, vec, m):
    raw = []
    reduced = []
    for row in mat:
        total = sum(row[c] * vec[c] for c in range(len(vec)))
        raw.append(total)
        reduced.append(total % m)
    return raw, reduced

#This is our main visualizer window
class HillVisualizer:
    def __init__(self, root):
        self.root = root
        root.title("Hill Cipher Visualizer – y = Kx (mod n)")
        try:
            root.state('zoomed')
        except tk.TclError:
            root.attributes('-zoomed', True)

        self.fullscreen = False
        self.encrypt_info = None
        self.decrypt_info = None
        self.mode = None
        self.phase = 'IDLE'
        self.anim_after_id = None
        self.current_numbers = []
        self.current_modulus = 26
        self.box_cells = []
        self.row_label_id = None

        #This sets up our two color themes
        self.theme_classic = {
            'bg':          '#020617',
            'accent_red':  '#ef4444',
            'accent_blue': '#3b82f6',
            'accent_soft': '#bfdbfe',
            'text_primary':'#ffffff',
            'text_dim':    '#9ca3af',
        }
        self.theme_extended = {
            'bg':          '#000000',
            'accent_red':  '#ff3333',
            'accent_blue': '#ff3333',
            'accent_soft': '#ff6666',
            'text_primary':'#ffffff',
            'text_dim':    '#aaaaaa',
        }

        self.bg_color     = self.theme_classic['bg']
        self.accent_red   = self.theme_classic['accent_red']
        self.accent_blue  = self.theme_classic['accent_blue']
        self.accent_soft  = self.theme_classic['accent_soft']
        self.text_primary = self.theme_classic['text_primary']
        self.text_dim     = self.theme_classic['text_dim']

        #This chooses either classic or our extended alphabet
        self.variant = tk.StringVar(value='CLASSIC')

        self.root.configure(bg=self.bg_color)

        #Top bar
        self.top = tk.Frame(root, bg=self.bg_color)
        self.top.pack(fill='x', padx=10, pady=5)

        self.lbl_entry = tk.Label(
            self.top,
            text="Plaintext / Ciphertext:",
            font=("Segoe UI", 11),
            fg=self.accent_soft,
            bg=self.bg_color,
        )
        self.lbl_entry.pack(side='left')

        self.entry_text = tk.Entry(
            self.top,
            width=40,
            font=("Consolas", 14),
            bg=self.bg_color,
            fg=self.text_primary,
            insertbackground=self.text_primary,
            highlightthickness=1,
            highlightbackground=self.accent_blue,
            bd=1,
            relief='flat',
        )
        self.entry_text.pack(side='left', padx=8, expand=True, fill='x')

        #The key matrix inputs
        self.key_frame = tk.Frame(self.top, bg=self.bg_color)
        self.key_frame.pack(side='left', padx=15)
        self.lbl_key = tk.Label(
            self.key_frame,
            text="Key matrix K (2×2):",
            font=("Segoe UI", 10, "bold"),
            fg=self.accent_soft,
            bg=self.bg_color,
        )
        self.lbl_key.grid(row=0, column=0, columnspan=2, sticky='w')

        self.key_entries = []
        default_key = [[3, 3], [2, 5]]
        for r in range(2):
            row_entries = []
            for c in range(2):
                e = tk.Entry(
                    self.key_frame,
                    width=3,
                    font=("Consolas", 14),
                    justify='center',
                    bg=self.bg_color,
                    fg=self.accent_soft,
                    insertbackground=self.accent_soft,
                    highlightthickness=1,
                    highlightbackground=self.accent_blue,
                    bd=1,
                    relief='flat',
                )
                e.grid(row=r + 1, column=c, padx=2, pady=1)
                e.insert(0, str(default_key[r][c]))
                row_entries.append(e)
            self.key_entries.append(row_entries)

        #Alphabet mode (classic vs ours)
        self.mode_frame = tk.Frame(self.top, bg=self.bg_color)
        self.mode_frame.pack(side='left', padx=15)

        self.lbl_mode = tk.Label(
            self.mode_frame,
            text="Alphabet mode:",
            font=("Segoe UI", 10, "bold"),
            fg=self.accent_soft,
            bg=self.bg_color,
        )
        self.lbl_mode.pack(anchor='w')

        self.rb_classic = tk.Radiobutton(
            self.mode_frame,
            text="Classic A–Z (mod 26)",
            variable=self.variant,
            value='CLASSIC',
            command=self.apply_theme,
        )
        self.rb_classic.pack(anchor='w')

        self.rb_extended = tk.Radiobutton(
            self.mode_frame,
            text="Our Extended Version: All Printable Chars (mod 95)",
            variable=self.variant,
            value='EXTENDED',
            command=self.apply_theme,
        )
        self.rb_extended.pack(anchor='w')

        #Buttons
        self.btn_frame = tk.Frame(self.top, bg=self.bg_color)
        self.btn_frame.pack(side='left', padx=10)

        self.btn_encrypt = tk.Button(
            self.btn_frame,
            text="Encrypt ->",
            width=10,
            command=self.handle_encrypt,
            bd=1,
            relief='flat',
            highlightthickness=0,
        )
        self.btn_encrypt.pack(side='top', pady=2)

        self.btn_decrypt = tk.Button(
            self.btn_frame,
            text="Decrypt <-",
            width=10,
            command=self.handle_decrypt,
            bd=1,
            relief='flat',
            highlightthickness=0,
        )
        self.btn_decrypt.pack(side='top', pady=2)

        self.btn_continue = tk.Button(
            self.btn_frame,
            text="Continue ->",
            width=14,
            command=self.handle_continue,
            state='disabled',
            bd=1,
            relief='flat',
            highlightthickness=1,
        )
        self.btn_continue.pack(side='top', pady=2)

        self.btn_fullscreen = tk.Button(
            self.btn_frame,
            text="Fullscreen [ + ]",
            width=14,
            command=self.toggle_fullscreen,
            bd=1,
            relief='flat',
            highlightthickness=0,
        )
        self.btn_fullscreen.pack(side='top', pady=2)

        #Status line
        self.status_label = tk.Label(
            root,
            text="",
            anchor='w',
            fg=self.accent_soft,
            bg=self.bg_color,
            font=("Segoe UI", 10),
        )
        self.status_label.pack(fill='x', padx=10)

        #Canvas with our boxes
        self.canvas = tk.Canvas(root, bg=self.bg_color, highlightthickness=0)
        self.canvas.pack(fill='both', expand=True)

        #Text area for our steps
        self.process_text = tk.Text(
            root,
            height=8,
            font=("Consolas", 11),
            bg=self.bg_color,
            fg=self.accent_soft,
            insertbackground=self.accent_soft,
            highlightthickness=1,
            highlightbackground=self.accent_blue,
            bd=1,
            relief='flat',
        )
        self.process_text.pack(fill='x')
        self.process_text.insert('1.0', "Encryption / decryption steps will display here. \n")
        self.process_text.configure(state='disabled')

        #Legend for classic vs ours
        self.legend_label = tk.Label(
            root,
            text="",
            anchor='w',
            justify='left',
            fg=self.accent_soft,
            bg=self.bg_color,
            font=("Segoe UI", 9),
        )
        self.legend_label.pack(fill='x', padx=10, pady=(2, 6))

        self.root.after(200, self.redraw_canvas)

        self.root.bind('<F11>', lambda e: self.toggle_fullscreen())
        self.root.bind('<Escape>', lambda e: self.exit_fullscreen())

        self.apply_theme()

    #This describes our alphabet for each mode
    def get_variant_config(self):
        if self.variant.get() == 'CLASSIC':
            alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
            modulus = 26
            pad_char = 'X'

            def clean_fn(text):
                return ''.join(ch for ch in text.upper() if ch.isalpha())

            mapping_desc = "A=0,...,Z=25: Classic Hill Cypher -> Simple Map: Only A-Z"
        else:
            alphabet = ''.join(chr(i) for i in range(32, 127))
            modulus = len(alphabet)
            pad_char = ' '

            def clean_fn(text):
                return ''.join(ch for ch in text if ch in alphabet)

            mapping_desc = "space=0,...,~=94: Our Version -> Still a Simple Map Just More Options: All printable ASCII characters"

        return {
            'alphabet': alphabet,
            'modulus': modulus,
            'pad_char': pad_char,
            'mapping_desc': mapping_desc,
            'clean_fn': clean_fn,
        }

    #This updates our legend text under the steps
    def update_legend(self):
        if self.variant.get() == 'CLASSIC':
            text = (
                "Classic version (red / white / blue):\n"
                " - Alphabet: A–Z only, math mod 26.\n"
                " - Input is uppercased and non-letters are removed.\n"
                " - If length is odd, an 'X' is padded at the end."
            )
        else:
            text = (
                "Our Extended version (black / red):\n"
                " - Alphabet: all printable ASCII, math mod 95.\n"
                " - Keeps letters, digits, spaces, and punctuation as is.\n"
                " - If length is odd, one extra space is padded at the end."
            )
        self.legend_label.config(text=text)

    #This switches themes and recolors our widgets
    def apply_theme(self):
        theme = self.theme_classic if self.variant.get() == 'CLASSIC' else self.theme_extended
        self.bg_color     = theme['bg']
        self.accent_red   = theme['accent_red']
        self.accent_blue  = theme['accent_blue']
        self.accent_soft  = theme['accent_soft']
        self.text_primary = theme['text_primary']
        self.text_dim     = theme['text_dim']

        self.root.configure(bg=self.bg_color)
        for f in (self.top, self.key_frame, self.mode_frame, self.btn_frame):
            f.configure(bg=self.bg_color)

        self.lbl_entry.configure(bg=self.bg_color, fg=self.accent_soft)
        self.lbl_key.configure(bg=self.bg_color, fg=self.accent_soft)
        self.lbl_mode.configure(bg=self.bg_color, fg=self.accent_soft)

        border_color = self.accent_blue if self.variant.get() == 'CLASSIC' else self.accent_red
        self.entry_text.configure(
            bg=self.bg_color,
            fg=self.text_primary,
            insertbackground=self.text_primary,
            highlightbackground=border_color,
        )

        for row in self.key_entries:
            for e in row:
                e.configure(
                    bg=self.bg_color,
                    fg=self.accent_soft,
                    insertbackground=self.accent_soft,
                    highlightbackground=border_color,
                )

        for rb in (self.rb_classic, self.rb_extended):
            rb.configure(
                bg=self.bg_color,
                fg=self.text_primary,
                activebackground=self.bg_color,
                activeforeground=self.text_primary,
                selectcolor=self.bg_color,
            )

        if self.variant.get() == 'CLASSIC':
            enc_bg, enc_act = '#7f1d1d', '#b91c1c'
            dec_bg, dec_act = '#1d3557', '#2563eb'
            cont_bg, cont_fg = '#f9fafb', '#111827'
            cont_act_bg, cont_act_fg = '#e5e7eb', '#111827'
        else:
            enc_bg, enc_act = '#330000', '#660000'
            dec_bg, dec_act = '#330000', '#660000'
            cont_bg, cont_fg = '#550000', self.text_primary
            cont_act_bg, cont_act_fg = '#880000', self.text_primary

        self.btn_encrypt.configure(
            bg=enc_bg, fg=self.text_primary,
            activebackground=enc_act, activeforeground=self.text_primary,
        )
        self.btn_decrypt.configure(
            bg=dec_bg, fg=self.text_primary,
            activebackground=dec_act, activeforeground=self.text_primary,
        )
        self.btn_continue.configure(
            bg=cont_bg, fg=cont_fg,
            activebackground=cont_act_bg, activeforeground=cont_act_fg,
            highlightbackground=border_color,
        )
        self.btn_fullscreen.configure(
            bg=self.bg_color, fg=self.accent_soft,
            activebackground='#111827', activeforeground=self.text_primary,
        )

        self.status_label.configure(bg=self.bg_color, fg=self.accent_soft)
        self.canvas.configure(bg=self.bg_color)
        self.process_text.configure(
            bg=self.bg_color,
            fg=self.accent_soft,
            insertbackground=self.accent_soft,
            highlightbackground=border_color,
        )
        self.legend_label.configure(
            bg=self.bg_color,
            fg=self.accent_soft,
        )

        if self.box_cells:
            letters = [self.canvas.itemcget(cell['text'], 'text') for cell in self.box_cells]
            label = self.canvas.itemcget(self.row_label_id, 'text') if self.row_label_id else ""
            self.draw_boxes_one_row(letters, label)
        else:
            self.redraw_canvas()

        self.update_legend()

    #This updates our status line
    def set_status(self, msg, ok=False):
        self.status_label.config(
            text=msg,
            fg=self.accent_blue if ok else self.accent_red,
        )

    #This sets the text in our steps panel
    def set_process_text(self, text):
        self.process_text.configure(state='normal')
        self.process_text.delete('1.0', 'end')
        self.process_text.insert('1.0', text)
        self.process_text.configure(state='disabled')

    #This reads the key matrix from our entries
    def get_key_matrix(self, modulus):
        mat = []
        try:
            for r in range(2):
                row = []
                for c in range(2):
                    val = int(self.key_entries[r][c].get()) % modulus
                    row.append(val)
                mat.append(row)
        except ValueError:
            raise ValueError("Key entries must be integers.")
        return mat

    #This computes the inverse key matrix mod modulus for the given formula of the hill cipher
    def compute_key_inverse(self, key, modulus):
        det = det_mod_2x2(key, modulus)
        if math.gcd(det, modulus) != 1:
            raise ValueError(f"det(K) = {det} is not coprime with {modulus}, key is not invertible.")
        det_inv = mod_inverse(det, modulus)
        a, b = key[0]
        c, d = key[1]
        adj = [[d, -b], [-c, a]]
        inv = [[(det_inv * adj[r][c]) % modulus for c in range(2)] for r in range(2)]
        return det, det_inv, inv

    #This draws the default canvas message for our window regardless of version
    def redraw_canvas(self):
        self.canvas.delete('all')
        w = self.canvas.winfo_width() or 800
        h = self.canvas.winfo_height() or 400
        self.canvas.create_text(
            w / 2,
            h / 2,
            text="Enter text above and click either Encrypt or Decrypt to walk through the steps of The Hill Cipher.",
            fill=self.text_dim,
            font=("Segoe UI", 14),
        )
        self.canvas.create_text(
            w / 2,
            40,
            text="Hill Cipher Visualizer",
            fill=self.accent_red,
            font=("Segoe UI", 22, "bold"),
        )

    #This draws the row of our boxes in the middle
    def draw_boxes_one_row(self, content, label_text):
        self.canvas.delete('all')
        w = self.canvas.winfo_width() or 800
        h = self.canvas.winfo_height() or 400

        self.canvas.create_text(
            w / 2,
            40,
            text="Hill Cipher Visualizer",
            fill=self.accent_red,
            font=("Segoe UI", 22, "bold"),
        )

        row_y = h * 0.55
        if self.row_label_id is not None:
            try:
                self.canvas.delete(self.row_label_id)
            except tk.TclError:
                pass
        self.row_label_id = self.canvas.create_text(
            w / 2,
            row_y - 70,
            text=label_text,
            fill=self.accent_blue,
            font=("Segoe UI", 16, "bold"),
        )

        self.box_cells = []
        n = max(1, len(content))
        margin_x = 50
        gap = 10
        total_w = w - 2 * margin_x
        cell_w = (total_w - (n - 1) * gap) / n if n > 0 else 60
        cell_w = max(40, min(cell_w, 120))
        cell_h = 60

        for i, ch in enumerate(content):
            x_center = margin_x + cell_w / 2 + i * (cell_w + gap)
            x1 = x_center - cell_w / 2
            x2 = x_center + cell_w / 2
            y1 = row_y - cell_h / 2
            y2 = row_y + cell_h / 2
            rect = self.canvas.create_rectangle(
                x1, y1, x2, y2,
                outline=self.accent_red,
                width=2,
                fill=self.bg_color,
            )
            text = self.canvas.create_text(
                x_center,
                row_y,
                text=ch,
                font=("Consolas", 24, "bold"),
                fill=self.text_primary,
            )
            self.box_cells.append({'rect': rect, 'text': text})

    #This updates the numbers inside each of our boxes
    def update_box_numbers(self, values):
        for i, val in enumerate(values):
            if i < len(self.box_cells):
                self.canvas.itemconfig(
                    self.box_cells[i]['text'],
                    text=str(val),
                    fill=self.accent_blue,
                )

    #This updates the letters/characters inside each box
    def update_box_letters(self, letters):
        for i, ch in enumerate(letters):
            if i < len(self.box_cells):
                self.canvas.itemconfig(
                    self.box_cells[i]['text'],
                    text=ch,
                    fill=self.text_primary,
                )

    #This updates the label above our row
    def update_row_label(self, text):
        if self.row_label_id is not None:
            self.canvas.itemconfig(self.row_label_id, text=text)

    #This encrypts the text and returns all of its info
    def encrypt_text(self, text):
        cfg = self.get_variant_config()
        alphabet = cfg['alphabet']
        modulus = cfg['modulus']
        pad_char = cfg['pad_char']
        clean_fn = cfg['clean_fn']

        self.current_modulus = modulus

        clean = clean_fn(text)
        if not clean:
            raise ValueError("No valid characters found in the input box  for this alphabet.")

        nums = [alphabet.index(ch) for ch in clean]
        original_len = len(nums)

        padded = False
        if len(nums) % 2 == 1:
            nums.append(alphabet.index(pad_char))
            clean_padded = clean + pad_char
            padded = True
        else:
            clean_padded = clean

        blocks = blocks_from_numbers(nums, 2)

        key = self.get_key_matrix(modulus)
        det, det_inv, inv_key = self.compute_key_inverse(key, modulus)

        cipher_nums = []
        block_explanations = []
        a, b = key[0]
        c, d = key[1]

        for i, block in enumerate(blocks):
            x0, x1 = block
            letters = ''.join(alphabet[n] for n in block)
            raw, reduced = mat_vec_mul_mod(key, block, modulus)
            y0, y1 = reduced
            cipher_nums.extend(reduced)

            total1 = raw[0]
            total2 = raw[1]
            lines = []
            lines.append(f"Block {i+1}: '{letters}' -> [{x0}, {x1}]")
            lines.append(
                f"  Row 1: {a}*{x0} + {b}*{x1} = {total1} -> {total1 % modulus} ({alphabet[y0]})"
            )
            lines.append(
                f"  Row 2: {c}*{x0} + {d}*{x1} = {total2} -> {total2 % modulus} ({alphabet[y1]})"
            )
            block_explanations.append('\n'.join(lines))

        cipher_text = ''.join(alphabet[n] for n in cipher_nums)

        mapping_lines = [f"{ch} -> {alphabet.index(ch)}" for ch in clean_padded]
        mapping_text = (
            f"Character -> number mapping ({cfg['mapping_desc']}):\n" +
            ",  ".join(mapping_lines)
        )

        matrix_text = (
            f"Key matrix K = [[{key[0][0]}, {key[0][1]}], [{key[1][0]}, {key[1][1]}]]\n"
            f"det(K) ≡ {det} (mod {modulus}),  det(K)^(-1) ≡ {det_inv} (mod {modulus})\n\n"
            f"Encryption  y = Kx (mod {modulus}), block by block:\n\n"
            + "\n\n".join(block_explanations)
            + f"\n\nFinal ciphertext: {cipher_text}"
        )

        return {
            'variant': self.variant.get(),
            'alphabet': alphabet,
            'modulus': modulus,
            'key': key,
            'det': det,
            'det_inv': det_inv,
            'inv_key': inv_key,
            'clean': clean,
            'clean_padded': clean_padded,
            'padded': padded,
            'plain_nums': nums,
            'cipher_nums': cipher_nums,
            'cipher_text': cipher_text,
            'mapping_text': mapping_text,
            'matrix_text': matrix_text,
            'original_len': original_len,
        }

    #This decrypts our text and returns all info
    def decrypt_text(self, text):
        cfg = self.get_variant_config()
        alphabet = cfg['alphabet']
        modulus = cfg['modulus']
        clean_fn = cfg['clean_fn']

        self.current_modulus = modulus

        clean = clean_fn(text)
        if not clean:
            raise ValueError("No valid characters found in the input box for this alphabet. ")

        nums = [alphabet.index(ch) for ch in clean]
        if len(nums) % 2 == 1:
            raise ValueError("Ciphertext length must be even for our 2x2 Hill. Pad with one extra character.")

        blocks = blocks_from_numbers(nums, 2)

        key = self.get_key_matrix(modulus)
        det, det_inv, inv_key = self.compute_key_inverse(key, modulus)

        plain_nums = []
        block_explanations = []
        a, b = inv_key[0]
        c, d = inv_key[1]

        for i, block in enumerate(blocks):
            y0, y1 = block
            letters = ''.join(alphabet[n] for n in block)
            raw, reduced = mat_vec_mul_mod(inv_key, block, modulus)
            x0, x1 = reduced
            plain_nums.extend(reduced)

            total1 = raw[0]
            total2 = raw[1]
            lines = []
            lines.append(f"Block {i+1}: '{letters}' -> [{y0}, {y1}]")
            lines.append(
                f"  Row 1: {a}*{y0} + {b}*{y1} = {total1} -> {total1 % modulus} ({alphabet[x0]})"
            )
            lines.append(
                f"  Row 2: {c}*{y0} + {d}*{y1} = {total2} -> {total2 % modulus} ({alphabet[x1]})"
            )
            block_explanations.append('\n'.join(lines))

        plain_text = ''.join(alphabet[n] for n in plain_nums)

        mapping_lines = [f"{ch} -> {alphabet.index(ch)}" for ch in clean]
        mapping_text = (
            f"Cipher character -> number mapping ({cfg['mapping_desc']}):\n" +
            ",  ".join(mapping_lines)
        )

        matrix_text = (
            f"Key matrix K = [[{key[0][0]}, {key[0][1]}], [{key[1][0]}, {key[1][1]}]]\n"
            f"Inverse K^(-1) mod {modulus} = [[{inv_key[0][0]}, {inv_key[0][1]}], [{inv_key[1][0]}, {inv_key[1][1]}]]\n"
            f"det(K) ≡ {det} (mod {modulus}),  det(K)^(-1) ≡ {det_inv} (mod {modulus})\n\n"
            f"Decryption  x = K^(-1)y (mod {modulus}), block by block:\n\n"
            + "\n\n".join(block_explanations)
            + f"\n\nRecovered plaintext: {plain_text}"
        )

        return {
            'variant': self.variant.get(),
            'alphabet': alphabet,
            'modulus': modulus,
            'key': key,
            'det': det,
            'det_inv': det_inv,
            'inv_key': inv_key,
            'cipher_clean': clean,
            'cipher_nums': nums,
            'plain_nums': plain_nums,
            'plain_text': plain_text,
            'mapping_text': mapping_text,
            'matrix_text': matrix_text,
        }

    #This stops any running animation
    def stop_animation(self):
        if self.anim_after_id is not None:
            try:
                self.root.after_cancel(self.anim_after_id)
            except tk.TclError:
                pass
            self.anim_after_id = None

    #This animates numbers from start to target
    def animate_numbers(self, start_vals, target_vals, on_done, delay=90):
        self.current_numbers = list(start_vals)
        self.anim_target = list(target_vals)

        def step():
            done = True
            for i in range(len(self.current_numbers)):
                if i >= len(self.anim_target):
                    continue
                if self.current_numbers[i] != self.anim_target[i]:
                    self.current_numbers[i] = (self.current_numbers[i] + 1) % self.current_modulus
                    done = False
            self.update_box_numbers(self.current_numbers)
            if done:
                self.anim_after_id = None
                on_done()
            else:
                self.anim_after_id = self.root.after(delay, step)

        step()

    #This starts our encryption flow
    def handle_encrypt(self):
        if self.anim_after_id is not None or self.phase not in ('IDLE',):
            return
        text = self.entry_text.get()
        try:
            info = self.encrypt_text(text)
        except ValueError as e:
            self.set_status(str(e), ok=False)
            messagebox.showerror("Encryption Error", str(e))
            return

        self.encrypt_info = info
        self.decrypt_info = None
        self.mode = 'ENC'
        self.phase = 'ENC_PLAIN'

        letters = info['clean_padded']
        self.draw_boxes_one_row(letters, label_text="Plaintext Characters")

        msg = f"Plaintext (cleaned): {info['clean']}\n"
        if info['padded']:
            msg += f"Note: length is odd -> a padding character was added: '{letters[-1]}'.\n\n"
        else:
            msg += "\n"
        msg += "Step 1: Convert each character to its number.\n"
        msg += "Click CONTINUE to start the conversion. "
        self.set_process_text(msg)
        self.set_status("Plaintext loaded. Click CONTINUE to convert to numbers. ", ok=True)
        self.btn_continue.config(state='normal')

    #This starts the letters to numbers animation for encryption
    def enc_start_stage1(self):
        info = self.encrypt_info
        self.phase = 'ENC_STAGE1'
        self.btn_continue.config(state='disabled')

        self.update_row_label("Plaintext Numbers")
        zeros = [0] * len(info['clean_padded'])
        self.update_box_numbers(zeros)

        self.set_status("Converting characters to numbers...", ok=True)
        self.set_process_text(info['mapping_text'])

        self.animate_numbers(
            start_vals=zeros,
            target_vals=info['plain_nums'],
            on_done=self.enc_stage1_done,
            delay=110
        )

    #This waits for our user after stage 1 of encryption
    def enc_stage1_done(self):
        self.phase = 'ENC_WAIT_STAGE2'
        self.set_status("Characters -> numbers complete. Click CONTINUE to apply the matrix.", ok=True)
        self.set_process_text(
            self.encrypt_info['mapping_text'] +
            "\n\nNext: we'll apply the key matrix K to these numbers in 2-character blocks.\n"
            "Click CONTINUE when you're ready."
        )
        self.btn_continue.config(state='normal')

    #This animates the matrix multiplication step our encryption
    def enc_start_stage2(self):
        info = self.encrypt_info
        self.phase = 'ENC_STAGE2'
        self.btn_continue.config(state='disabled')

        self.update_row_label("Cipher Numbers (after y = Kx mod n)")
        self.set_status("Applying matrix K: y = Kx (mod n)...", ok=True)
        self.set_process_text(info['matrix_text'])

        start = list(self.current_numbers)
        target = info['cipher_nums']

        self.animate_numbers(
            start_vals=start,
            target_vals=target,
            on_done=self.enc_stage2_done,
            delay=90
        )

    #This waits for our user after stage 2 of encryption
    def enc_stage2_done(self):
        self.phase = 'ENC_WAIT_STAGE3'
        self.set_status("Matrix step complete. Click CONTINUE to see ciphertext characters. ", ok=True)
        self.set_process_text(
            self.encrypt_info['matrix_text'] +
            "\n\nNumbers are now ciphertext numbers.\n"
            "Click CONTINUE to convert them back to characters. "
        )
        self.btn_continue.config(state='normal')

    #This finishes encryption by showing our ciphertext characters
    def enc_start_stage3(self):
        info = self.encrypt_info
        self.phase = 'IDLE'
        self.btn_continue.config(state='disabled')

        self.update_row_label("Ciphertext Characters")
        self.update_box_letters(info['cipher_text'])

        self.set_status("Encryption complete.", ok=True)
        self.set_process_text(
            self.encrypt_info['matrix_text'] +
            f"\n\nFinal ciphertext: {info['cipher_text']}\n"
        )

    #This starts our decryption flow
    def handle_decrypt(self):
        if self.anim_after_id is not None or self.phase not in ('IDLE',):
            return

        raw_text = self.entry_text.get()
        text_to_decrypt = raw_text

        if self.encrypt_info is not None and self.encrypt_info.get('variant') == self.variant.get():
            cfg = self.get_variant_config()
            clean_fn = cfg['clean_fn']
            entry_clean = clean_fn(raw_text)
            if entry_clean == self.encrypt_info['clean'] or entry_clean == self.encrypt_info['clean_padded']:
                text_to_decrypt = self.encrypt_info['cipher_text']

        try:
            info = self.decrypt_text(text_to_decrypt)
        except ValueError as e:
            self.set_status(str(e), ok=False)
            messagebox.showerror("Decryption Error", str(e))
            return

        self.decrypt_info = info
        self.encrypt_info = None
        self.mode = 'DEC'
        self.phase = 'DEC_CIPHER'

        letters = info['cipher_clean']
        self.draw_boxes_one_row(letters, label_text="Ciphertext Characters")

        msg = f"Ciphertext (cleaned): {info['cipher_clean']}\n\n"
        msg += "Step 1: Convert each cipher character to its number.\n"
        msg += "Click CONTINUE to start the conversion. "
        self.set_process_text(msg)
        self.set_status("Ciphertext loaded. Click CONTINUE to convert to numbers. ", ok=True)
        self.btn_continue.config(state='normal')

    #This starts the letters to numbers animation for decryption
    def dec_start_stage1(self):
        info = self.decrypt_info
        self.phase = 'DEC_STAGE1'
        self.btn_continue.config(state='disabled')

        self.update_row_label("Cipher Numbers")
        zeros = [0] * len(info['cipher_clean'])
        self.update_box_numbers(zeros)

        self.set_status("Converting cipher characters to numbers...", ok=True)
        self.set_process_text(info['mapping_text'])

        self.animate_numbers(
            start_vals=zeros,
            target_vals=info['cipher_nums'],
            on_done=self.dec_stage1_done,
            delay=110
        )

    #This waits for the user after stage 1 of decryption
    def dec_stage1_done(self):
        self.phase = 'DEC_WAIT_STAGE2'
        self.set_status("Cipher characters -> numbers complete. Click CONTINUE to apply K^(-1). ", ok=True)
        self.set_process_text(
            self.decrypt_info['mapping_text'] +
            "\n\nNext: we'll apply the inverse matrix K^(-1) to recover plaintext numbers. \n"
            "Click CONTINUE when you're ready. "
        )
        self.btn_continue.config(state='normal')

    #This animates our matrix multiplication step for decryption
    def dec_start_stage2(self):
        info = self.decrypt_info
        self.phase = 'DEC_STAGE2'
        self.btn_continue.config(state='disabled')

        self.update_row_label("Plaintext Numbers (after x = K^(-1)y mod n)")
        self.set_status("Applying K^(-1): x = K^(-1)y (mod n)...", ok=True)
        self.set_process_text(info['matrix_text'])

        start = list(self.current_numbers)
        target = info['plain_nums']

        self.animate_numbers(
            start_vals=start,
            target_vals=target,
            on_done=self.dec_stage2_done,
            delay=90
        )

    #This waits for the user after stage 2 of decryption
    def dec_stage2_done(self):
        self.phase = 'DEC_WAIT_STAGE3'
        self.set_status("Matrix inverse step complete. Click CONTINUE to see plaintext characters.", ok=True)
        self.set_process_text(
            self.decrypt_info['matrix_text'] +
            "\n\nNumbers are now plaintext numbers. \n"
            "Click CONTINUE to convert them back to characters. "
        )
        self.btn_continue.config(state='normal')

    #This finishes our decryption by showing plaintext characters
    def dec_start_stage3(self):
        info = self.decrypt_info
        self.phase = 'IDLE'
        self.btn_continue.config(state='disabled')

        self.update_row_label("Plaintext Characters")
        self.update_box_letters(info['plain_text'])

        self.set_status("Decryption complete.", ok=True)
        self.set_process_text(
            self.decrypt_info['matrix_text'] +
            f"\n\nRecovered plaintext: {info['plain_text']}"
        )

    #This handles the continue button
    def handle_continue(self):
        if self.anim_after_id is not None:
            return
        if self.mode == 'ENC':
            if self.phase == 'ENC_PLAIN':
                self.enc_start_stage1()
            elif self.phase == 'ENC_WAIT_STAGE2':
                self.enc_start_stage2()
            elif self.phase == 'ENC_WAIT_STAGE3':
                self.enc_start_stage3()
        elif self.mode == 'DEC':
            if self.phase == 'DEC_CIPHER':
                self.dec_start_stage1()
            elif self.phase == 'DEC_WAIT_STAGE2':
                self.dec_start_stage2()
            elif self.phase == 'DEC_WAIT_STAGE3':
                self.dec_start_stage3()

    #This toggles fullscreen mode
    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        self.root.attributes('-fullscreen', self.fullscreen)

    #This exits our fullscreen if it is on
    def exit_fullscreen(self):
        if self.fullscreen:
            self.fullscreen = False
            self.root.attributes('-fullscreen', False)

#This runs our app
def main():
    root = tk.Tk()
    app = HillVisualizer(root)
    root.mainloop()

if __name__ == '__main__':
    main()

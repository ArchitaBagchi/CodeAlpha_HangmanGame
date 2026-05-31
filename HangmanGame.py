import random
import string
import os

# --- Word Bank with Categories ---
WORD_BANK = {
    "1": {"name": "Movies", "words": ["INCEPTION", "GLADIATOR", "TITANIC", "AVATAR", "MATRIX", "JAWS"]},
    "2": {"name": "Science", "words": ["PHYSICS", "BIOLOGY", "CHEMISTRY", "ASTRONOMY", "GRAVITY"]},
    "3": {"name": "Geography", "words": ["MOUNTAIN", "OCEAN", "CONTINENT", "VOLCANO", "EQUATOR"]},
    "4": {"name": "Animals", "words": ["ELEPHANT", "GIRAFFE", "KANGAROO", "PENGUIN", "DOLPHIN"]}
}

# --- ASCII Art for Gallows (Supports up to 8 lives for Easy Mode) ---
GALLOWS = [
    """
       -----
       |   |
           |
           |
           |
           |
    --------""",
    """
       -----
       |   |
       O   |
           |
           |
           |
    --------""",
    """
       -----
       |   |
       O   |
       |   |
           |
           |
    --------""",
    """
       -----
       |   |
       O   |
      /|   |
           |
           |
    --------""",
    """
       -----
       |   |
       O   |
      /|\\  |
           |
           |
    --------""",
    """
       -----
       |   |
       O   |
      /|\\  |
      /    |
           |
    --------""",
    """
       -----
       |   |
       O   |
      /|\\  |
      / \\  |
           |
    --------""",
    """
       -----
       |   |
      (O)  |  <-- (Extra Life 1 lost)
      /|\\  |
      / \\  |
           |
    --------""",
    """
       -----
       |   |
      (X)  |  <-- (Extra Life 2 lost)
      /|\\  |
      / \\  |
           |
    --------"""
]

class TerminalHangman:
    def __init__(self):
        self.score = 0
        self.streak = 0
        self.word = ""
        self.guessed_letters = set()
        self.incorrect_guesses = 0
        self.max_lives = 6
        self.category_name = ""

    def clear_screen(self):
        # FIXED: Actually clears the terminal screen for a cleaner UI
        os.system('cls' if os.name == 'nt' else 'clear')
        print("=" * 60)

    def draw_keyboard(self):
        """Creates a visual text-based keyboard showing available and used letters."""
        keyboard_display = ""
        for i, char in enumerate(string.ascii_uppercase):
            if char in self.guessed_letters:
                keyboard_display += " .  " # Grayed out/used
            else:
                keyboard_display += f"[{char}] " # Available
            
            # Break to new line halfway through the alphabet
            if i == 12: 
                keyboard_display += "\n"
        return keyboard_display

    def setup_game(self):
        """Handles category and difficulty selection."""
        self.clear_screen()
        print("=== ADVANCED HANGMAN ===")
        print("\nSelect a Category:")
        for key, data in WORD_BANK.items():
            print(f"[{key}] {data['name']}")
        
        cat_choice = ""
        while cat_choice not in WORD_BANK.keys():
            cat_choice = input("Enter number (1-4): ").strip()

        self.category_name = WORD_BANK[cat_choice]["name"]
        self.word = random.choice(WORD_BANK[cat_choice]["words"])

        print("\nSelect Difficulty:")
        print("[1] Easy (8 Lives)")
        print("[2] Hard (6 Lives)")
        
        diff_choice = ""
        while diff_choice not in ["1", "2"]:
            diff_choice = input("Enter number (1-2): ").strip()
            
        self.max_lives = 8 if diff_choice == "1" else 6
        self.guessed_letters.clear()
        self.incorrect_guesses = 0

    def play_round(self):
        """The main game loop for a single word."""
        while self.incorrect_guesses < self.max_lives:
            self.clear_screen()
            
            # 1. Print Stats
            lives_left = self.max_lives - self.incorrect_guesses
            print(f"Category: {self.category_name}  |  Difficulty: {'Easy' if self.max_lives == 8 else 'Hard'}")
            print(f"Score: {self.score}  |  Streak: {self.streak}  |  Lives: {lives_left}")
            print("-" * 60)

            # 2. Print Gallows
            # FIXED: incorrect_guesses matches perfectly with the GALLOWS index
            print(GALLOWS[self.incorrect_guesses])

            # 3. Print Word
            display_word = " ".join([char if char in self.guessed_letters else "_" for char in self.word])
            print(f"\nWORD:  {display_word}\n")

            # 4. Check Win Condition
            if "_" not in display_word:
                self.score += (lives_left * 10) + 50
                self.streak += 1
                print(f"🎉 CONGRATULATIONS! You guessed the word: {self.word}")
                return True

            # 5. Print Keyboard
            print("Letters Available:")
            print(self.draw_keyboard())
            print("-" * 60)

            # 6. Get Input
            print("Type a letter, or type '*' to use a hint (-20 points).")
            guess = input("Your choice: ").upper().strip()

            if guess == "*":
                self.use_hint()
                continue

            if len(guess) != 1 or not guess.isalpha():
                input("Invalid input. Press Enter to try again...")
                continue

            if guess in self.guessed_letters:
                input(f"You already guessed '{guess}'. Press Enter to try again...")
                continue

            # 7. Process valid guess
            self.guessed_letters.add(guess)
            if guess not in self.word:
                self.incorrect_guesses += 1

        # Loss Condition (loop exited due to max lives)
        self.clear_screen()
        print(GALLOWS[self.max_lives]) # Dynamically prints the final failure state
        print("\n💀 GAME OVER 💀")
        print(f"You ran out of lives! The word was: {self.word}")
        self.streak = 0
        return False

    def use_hint(self):
        """Reveals one random un-guessed letter for a point cost."""
        # FIXED: Converted to a set first to prevent duplicate letters from skewing the random choice
        unrevealed = list(set([char for char in self.word if char not in self.guessed_letters]))
        
        if not unrevealed:
            input("All letters revealed! Press Enter to continue...")
            return
            
        if self.score >= 20:
            self.score -= 20
            hint_letter = random.choice(unrevealed)
            self.guessed_letters.add(hint_letter)
            input(f"Hint used! The letter '{hint_letter}' was revealed. Press Enter to continue...")
        else:
            input("Not enough points! You need 20 pts for a hint. Press Enter to continue...")

    def start(self):
        """Main application loop allowing multiple games."""
        while True:
            self.setup_game()
            self.play_round()
            
            print("\n" + "=" * 60)
            replay = input("Play again? (Y/N): ").upper().strip()
            if replay != 'Y':
                self.clear_screen()
                print(f"\nThanks for playing! Final Score: {self.score}\n")
                break

# --- Run the game ---
if __name__ == "__main__":
    game = TerminalHangman()
    game.start()

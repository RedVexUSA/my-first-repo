import tkinter as tk
from tkinter import ttk, messagebox, font
import random
import json
import os
from datetime import datetime
import threading
import time
from typing import List, Dict, Tuple
try:
    import customtkinter as ctk
    CTK_AVAILABLE = True
except ImportError:
    CTK_AVAILABLE = False
    print("CustomTkinter not available, using standard Tkinter")

class Card:
    """Represents a playing card with suit and rank"""
    
    SUITS = ['♠', '♥', '♦', '♣']
    RANKS = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
    SUIT_COLORS = {'♠': 'black', '♣': 'black', '♥': 'red', '♦': 'red'}
    
    def __init__(self, suit: str, rank: str):
        self.suit = suit
        self.rank = rank
        self.color = self.SUIT_COLORS[suit]
    
    def value(self) -> int:
        """Returns the blackjack value of the card"""
        if self.rank in ['J', 'Q', 'K']:
            return 10
        elif self.rank == 'A':
            return 11  # Ace high by default
        else:
            return int(self.rank)
    
    def __str__(self):
        return f"{self.rank}{self.suit}"
    
    def __repr__(self):
        return f"Card({self.suit}, {self.rank})"

class Deck:
    """Represents a deck of playing cards"""
    
    def __init__(self, num_decks: int = 6):
        self.num_decks = num_decks
        self.cards = []
        self.reset()
    
    def reset(self):
        """Reset and shuffle the deck"""
        self.cards = []
        for _ in range(self.num_decks):
            for suit in Card.SUITS:
                for rank in Card.RANKS:
                    self.cards.append(Card(suit, rank))
        self.shuffle()
    
    def shuffle(self):
        """Shuffle the deck"""
        random.shuffle(self.cards)
    
    def deal_card(self) -> Card:
        """Deal a card from the deck"""
        if len(self.cards) < 20:  # Reshuffle when running low
            self.reset()
        return self.cards.pop()

class Hand:
    """Represents a hand of cards"""
    
    def __init__(self):
        self.cards: List[Card] = []
        self.bet = 0
    
    def add_card(self, card: Card):
        """Add a card to the hand"""
        self.cards.append(card)
    
    def value(self) -> int:
        """Calculate the best possible value of the hand"""
        total = 0
        aces = 0
        
        for card in self.cards:
            if card.rank == 'A':
                aces += 1
                total += 11
            else:
                total += card.value()
        
        # Adjust for aces
        while total > 21 and aces > 0:
            total -= 10
            aces -= 1
        
        return total
    
    def is_blackjack(self) -> bool:
        """Check if hand is a blackjack (21 with 2 cards)"""
        return len(self.cards) == 2 and self.value() == 21
    
    def is_bust(self) -> bool:
        """Check if hand is bust (over 21)"""
        return self.value() > 21
    
    def can_split(self) -> bool:
        """Check if hand can be split"""
        return len(self.cards) == 2 and self.cards[0].rank == self.cards[1].rank
    
    def clear(self):
        """Clear the hand"""
        self.cards = []
        self.bet = 0

class Achievement:
    """Represents a game achievement"""
    
    def __init__(self, name: str, description: str, condition_func, icon: str = "🏆"):
        self.name = name
        self.description = description
        self.condition_func = condition_func
        self.icon = icon
        self.unlocked = False
        self.unlock_date = None
    
    def check(self, game_state: Dict) -> bool:
        """Check if achievement should be unlocked"""
        if not self.unlocked and self.condition_func(game_state):
            self.unlocked = True
            self.unlock_date = datetime.now()
            return True
        return False

class BlackjackGame:
    """Main Blackjack game logic and UI"""
    
    def __init__(self):
        self.setup_window()
        self.init_game_state()
        self.setup_achievements()
        self.load_stats()
        self.create_widgets()
        self.new_game()
    
    def setup_window(self):
        """Setup the main game window"""
        if CTK_AVAILABLE:
            ctk.set_appearance_mode("dark")
            ctk.set_default_color_theme("blue")
            self.root = ctk.CTk()
        else:
            self.root = tk.Tk()
            self.root.configure(bg='#2b2b2b')
        
        self.root.title("🎰 Elite Blackjack Casino 🎰")
        self.root.geometry("1200x800")
        self.root.resizable(True, True)
        
        # Custom fonts
        self.title_font = font.Font(family="Arial", size=24, weight="bold")
        self.card_font = font.Font(family="Arial", size=16, weight="bold")
        self.button_font = font.Font(family="Arial", size=12, weight="bold")
        
    def init_game_state(self):
        """Initialize game state variables"""
        self.deck = Deck(6)
        self.player_hands = [Hand()]
        self.dealer_hand = Hand()
        self.current_hand_index = 0
        self.game_over = False
        self.dealer_hidden = True
        
        # Player stats
        self.chips = 1000
        self.current_bet = 10
        self.total_games = 0
        self.wins = 0
        self.losses = 0
        self.pushes = 0
        self.blackjacks = 0
        self.busts = 0
        
        # Advanced features
        self.card_count = 0  # Hi-Lo counting system
        self.streak = 0
        self.max_streak = 0
        self.insurance_available = False
        
    def setup_achievements(self):
        """Setup achievement system"""
        self.achievements = [
            Achievement("First Win", "Win your first hand", 
                       lambda gs: gs['wins'] > 0, "🥇"),
            Achievement("Lucky Seven", "Win 7 hands in a row", 
                       lambda gs: gs['streak'] >= 7, "🍀"),
            Achievement("Blackjack Master", "Get 10 blackjacks", 
                       lambda gs: gs['blackjacks'] >= 10, "🃏"),
            Achievement("High Roller", "Bet 100 chips or more", 
                       lambda gs: gs['current_bet'] >= 100, "💰"),
            Achievement("Card Counter", "Use the card counting feature", 
                       lambda gs: gs['used_card_count'], "🧮"),
            Achievement("Comeback Kid", "Win after being down to 100 chips", 
                       lambda gs: gs['comeback'], "📈"),
            Achievement("Century Club", "Play 100 games", 
                       lambda gs: gs['total_games'] >= 100, "💯"),
        ]
        
        # Achievement tracking variables
        self.used_card_count = False
        self.comeback = False
        self.lowest_chips = self.chips
    
    def load_stats(self):
        """Load player statistics from file"""
        try:
            if os.path.exists('blackjack_stats.json'):
                with open('blackjack_stats.json', 'r') as f:
                    stats = json.load(f)
                    self.chips = stats.get('chips', 1000)
                    self.total_games = stats.get('total_games', 0)
                    self.wins = stats.get('wins', 0)
                    self.losses = stats.get('losses', 0)
                    self.pushes = stats.get('pushes', 0)
                    self.blackjacks = stats.get('blackjacks', 0)
                    self.busts = stats.get('busts', 0)
                    self.max_streak = stats.get('max_streak', 0)
                    
                    # Load achievements
                    achievement_data = stats.get('achievements', {})
                    for achievement in self.achievements:
                        if achievement.name in achievement_data:
                            achievement.unlocked = achievement_data[achievement.name]['unlocked']
                            if achievement.unlocked:
                                achievement.unlock_date = datetime.fromisoformat(
                                    achievement_data[achievement.name]['unlock_date']
                                )
        except Exception as e:
            print(f"Error loading stats: {e}")
    
    def save_stats(self):
        """Save player statistics to file"""
        try:
            achievement_data = {}
            for achievement in self.achievements:
                achievement_data[achievement.name] = {
                    'unlocked': achievement.unlocked,
                    'unlock_date': achievement.unlock_date.isoformat() if achievement.unlock_date else None
                }
            
            stats = {
                'chips': self.chips,
                'total_games': self.total_games,
                'wins': self.wins,
                'losses': self.losses,
                'pushes': self.pushes,
                'blackjacks': self.blackjacks,
                'busts': self.busts,
                'max_streak': self.max_streak,
                'achievements': achievement_data
            }
            
            with open('blackjack_stats.json', 'w') as f:
                json.dump(stats, f, indent=2)
        except Exception as e:
            print(f"Error saving stats: {e}")
    
    def create_widgets(self):
        """Create all UI widgets"""
        self.create_header()
        self.create_game_area()
        self.create_controls()
        self.create_stats_panel()
        self.create_achievement_panel()
    
    def create_header(self):
        """Create the header with title and chip display"""
        if CTK_AVAILABLE:
            header_frame = ctk.CTkFrame(self.root)
        else:
            header_frame = tk.Frame(self.root, bg='#1e1e1e', relief='raised', bd=2)
        header_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Title
        if CTK_AVAILABLE:
            title_label = ctk.CTkLabel(header_frame, text="🎰 Elite Blackjack Casino 🎰", 
                                     font=ctk.CTkFont(size=24, weight="bold"))
        else:
            title_label = tk.Label(header_frame, text="🎰 Elite Blackjack Casino 🎰", 
                                 font=self.title_font, bg='#1e1e1e', fg='gold')
        title_label.pack(side=tk.LEFT, padx=20, pady=10)
        
        # Chip display
        if CTK_AVAILABLE:
            self.chips_label = ctk.CTkLabel(header_frame, text=f"💰 Chips: {self.chips}", 
                                          font=ctk.CTkFont(size=18, weight="bold"))
        else:
            self.chips_label = tk.Label(header_frame, text=f"💰 Chips: {self.chips}", 
                                      font=("Arial", 18, "bold"), bg='#1e1e1e', fg='lime')
        self.chips_label.pack(side=tk.RIGHT, padx=20, pady=10)
    
    def create_game_area(self):
        """Create the main game playing area"""
        if CTK_AVAILABLE:
            game_frame = ctk.CTkFrame(self.root)
        else:
            game_frame = tk.Frame(self.root, bg='#0d4f0d', relief='sunken', bd=3)
        game_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Dealer area
        if CTK_AVAILABLE:
            dealer_frame = ctk.CTkFrame(game_frame)
        else:
            dealer_frame = tk.Frame(game_frame, bg='#0d4f0d')
        dealer_frame.pack(fill=tk.X, padx=20, pady=10)
        
        if CTK_AVAILABLE:
            ctk.CTkLabel(dealer_frame, text="🎯 Dealer", 
                        font=ctk.CTkFont(size=16, weight="bold")).pack()
        else:
            tk.Label(dealer_frame, text="🎯 Dealer", font=("Arial", 16, "bold"), 
                    bg='#0d4f0d', fg='white').pack()
        
        if CTK_AVAILABLE:
            self.dealer_cards_label = ctk.CTkLabel(dealer_frame, text="", 
                                                 font=ctk.CTkFont(size=14))
        else:
            self.dealer_cards_label = tk.Label(dealer_frame, text="", font=self.card_font, 
                                              bg='#0d4f0d', fg='white')
        self.dealer_cards_label.pack(pady=5)
        
        if CTK_AVAILABLE:
            self.dealer_value_label = ctk.CTkLabel(dealer_frame, text="", 
                                                 font=ctk.CTkFont(size=12))
        else:
            self.dealer_value_label = tk.Label(dealer_frame, text="", font=("Arial", 12), 
                                             bg='#0d4f0d', fg='yellow')
        self.dealer_value_label.pack()
        
        # Player area
        if CTK_AVAILABLE:
            player_frame = ctk.CTkFrame(game_frame)
        else:
            player_frame = tk.Frame(game_frame, bg='#0d4f0d')
        player_frame.pack(fill=tk.X, padx=20, pady=10)
        
        if CTK_AVAILABLE:
            ctk.CTkLabel(player_frame, text="🎲 Player", 
                        font=ctk.CTkFont(size=16, weight="bold")).pack()
        else:
            tk.Label(player_frame, text="🎲 Player", font=("Arial", 16, "bold"), 
                    bg='#0d4f0d', fg='white').pack()
        
        if CTK_AVAILABLE:
            self.player_cards_label = ctk.CTkLabel(player_frame, text="", 
                                                 font=ctk.CTkFont(size=14))
        else:
            self.player_cards_label = tk.Label(player_frame, text="", font=self.card_font, 
                                              bg='#0d4f0d', fg='white')
        self.player_cards_label.pack(pady=5)
        
        if CTK_AVAILABLE:
            self.player_value_label = ctk.CTkLabel(player_frame, text="", 
                                                 font=ctk.CTkFont(size=12))
        else:
            self.player_value_label = tk.Label(player_frame, text="", font=("Arial", 12), 
                                             bg='#0d4f0d', fg='yellow')
        self.player_value_label.pack()
        
        # Card count hint (advanced feature)
        if CTK_AVAILABLE:
            self.count_label = ctk.CTkLabel(game_frame, text="", 
                                          font=ctk.CTkFont(size=10))
        else:
            self.count_label = tk.Label(game_frame, text="", font=("Arial", 10), 
                                      bg='#0d4f0d', fg='cyan')
        self.count_label.pack(pady=5)
    
    def create_controls(self):
        """Create game control buttons"""
        if CTK_AVAILABLE:
            controls_frame = ctk.CTkFrame(self.root)
        else:
            controls_frame = tk.Frame(self.root, bg='#2b2b2b')
        controls_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Betting controls
        if CTK_AVAILABLE:
            bet_frame = ctk.CTkFrame(controls_frame)
        else:
            bet_frame = tk.Frame(controls_frame, bg='#2b2b2b')
        bet_frame.pack(side=tk.LEFT, padx=10, pady=5)
        
        if CTK_AVAILABLE:
            ctk.CTkLabel(bet_frame, text="💰 Bet:", 
                        font=ctk.CTkFont(size=12, weight="bold")).pack(side=tk.LEFT)
        else:
            tk.Label(bet_frame, text="💰 Bet:", font=("Arial", 12, "bold"), 
                    bg='#2b2b2b', fg='white').pack(side=tk.LEFT)
        
        if CTK_AVAILABLE:
            self.bet_var = tk.StringVar(value=str(self.current_bet))
            self.bet_entry = ctk.CTkEntry(bet_frame, textvariable=self.bet_var, width=80)
        else:
            self.bet_var = tk.StringVar(value=str(self.current_bet))
            self.bet_entry = tk.Entry(bet_frame, textvariable=self.bet_var, width=10, 
                                    font=("Arial", 12), bg='#404040', fg='white')
        self.bet_entry.pack(side=tk.LEFT, padx=5)
        
        # Quick bet buttons
        bet_amounts = [10, 25, 50, 100]
        for amount in bet_amounts:
            if CTK_AVAILABLE:
                btn = ctk.CTkButton(bet_frame, text=f"{amount}", width=50,
                                   command=lambda a=amount: self.set_bet(a))
            else:
                btn = tk.Button(bet_frame, text=f"{amount}", width=4,
                               command=lambda a=amount: self.set_bet(a),
                               bg='#404040', fg='white', font=("Arial", 10))
            btn.pack(side=tk.LEFT, padx=2)
        
        # Game action buttons
        if CTK_AVAILABLE:
            action_frame = ctk.CTkFrame(controls_frame)
        else:
            action_frame = tk.Frame(controls_frame, bg='#2b2b2b')
        action_frame.pack(side=tk.RIGHT, padx=10, pady=5)
        
        # Button definitions with colors
        buttons = [
            ("🎯 Deal", self.deal_cards, "#4CAF50"),
            ("👍 Hit", self.hit, "#2196F3"),
            ("✋ Stand", self.stand, "#FF9800"),
            ("✌️ Split", self.split_hand, "#9C27B0"),
            ("💰 Double", self.double_down, "#FF5722"),
            ("🔄 New Game", self.new_game, "#607D8B")
        ]
        
        self.action_buttons = {}
        for text, command, color in buttons:
            if CTK_AVAILABLE:
                btn = ctk.CTkButton(action_frame, text=text, command=command,
                                   font=ctk.CTkFont(size=12, weight="bold"))
            else:
                btn = tk.Button(action_frame, text=text, command=command,
                               font=self.button_font, bg=color, fg='white',
                               relief='raised', bd=2, padx=10, pady=5)
            btn.pack(side=tk.LEFT, padx=5)
            self.action_buttons[text.split()[1].lower()] = btn
    
    def create_stats_panel(self):
        """Create statistics display panel"""
        if CTK_AVAILABLE:
            stats_frame = ctk.CTkFrame(self.root)
        else:
            stats_frame = tk.Frame(self.root, bg='#1e1e1e', relief='ridge', bd=2)
        stats_frame.pack(fill=tk.X, padx=10, pady=5)
        
        if CTK_AVAILABLE:
            ctk.CTkLabel(stats_frame, text="📊 Statistics", 
                        font=ctk.CTkFont(size=14, weight="bold")).pack()
        else:
            tk.Label(stats_frame, text="📊 Statistics", font=("Arial", 14, "bold"), 
                    bg='#1e1e1e', fg='white').pack()
        
        if CTK_AVAILABLE:
            self.stats_label = ctk.CTkLabel(stats_frame, text="", 
                                          font=ctk.CTkFont(size=10))
        else:
            self.stats_label = tk.Label(stats_frame, text="", font=("Arial", 10), 
                                      bg='#1e1e1e', fg='lightgray')
        self.stats_label.pack(pady=5)
        
        # Advanced features toggle
        if CTK_AVAILABLE:
            features_frame = ctk.CTkFrame(stats_frame)
        else:
            features_frame = tk.Frame(stats_frame, bg='#1e1e1e')
        features_frame.pack(pady=5)
        
        self.show_count = tk.BooleanVar()
        if CTK_AVAILABLE:
            count_check = ctk.CTkCheckBox(features_frame, text="🧮 Show Card Count", 
                                        variable=self.show_count,
                                        command=self.toggle_card_count)
        else:
            count_check = tk.Checkbutton(features_frame, text="🧮 Show Card Count", 
                                       variable=self.show_count,
                                       command=self.toggle_card_count,
                                       bg='#1e1e1e', fg='white', selectcolor='#404040')
        count_check.pack(side=tk.LEFT, padx=10)
        
        if CTK_AVAILABLE:
            achievements_btn = ctk.CTkButton(features_frame, text="🏆 Achievements",
                                           command=self.show_achievements)
        else:
            achievements_btn = tk.Button(features_frame, text="🏆 Achievements",
                                       command=self.show_achievements,
                                       bg='#FFD700', fg='black', font=("Arial", 10, "bold"))
        achievements_btn.pack(side=tk.LEFT, padx=10)
    
    def create_achievement_panel(self):
        """Create achievement notification area"""
        if CTK_AVAILABLE:
            self.achievement_frame = ctk.CTkFrame(self.root)
        else:
            self.achievement_frame = tk.Frame(self.root, bg='#FFD700', relief='raised', bd=3)
        # Initially hidden
        
        if CTK_AVAILABLE:
            self.achievement_label = ctk.CTkLabel(self.achievement_frame, text="", 
                                                font=ctk.CTkFont(size=12, weight="bold"))
        else:
            self.achievement_label = tk.Label(self.achievement_frame, text="", 
                                            font=("Arial", 12, "bold"), 
                                            bg='#FFD700', fg='#8B4513')
        self.achievement_label.pack(pady=10)
    
    def set_bet(self, amount: int):
        """Set the current bet amount"""
        if amount <= self.chips:
            self.current_bet = amount
            self.bet_var.set(str(amount))
        else:
            messagebox.showwarning("Insufficient Chips", "You don't have enough chips for this bet!")
    
    def update_display(self):
        """Update all game displays"""
        # Update card displays
        if self.dealer_hidden and len(self.dealer_hand.cards) > 1:
            dealer_display = f"{self.dealer_hand.cards[0]} [Hidden]"
            dealer_value = f"Value: {self.dealer_hand.cards[0].value()} + ?"
        else:
            dealer_display = " ".join([str(card) for card in self.dealer_hand.cards])
            dealer_value = f"Value: {self.dealer_hand.value()}"
        
        self.dealer_cards_label.configure(text=dealer_display)
        self.dealer_value_label.configure(text=dealer_value)
        
        # Current hand display
        current_hand = self.player_hands[self.current_hand_index]
        player_display = " ".join([str(card) for card in current_hand.cards])
        if len(self.player_hands) > 1:
            player_display = f"Hand {self.current_hand_index + 1}: {player_display}"
        
        self.player_cards_label.configure(text=player_display)
        self.player_value_label.configure(text=f"Value: {current_hand.value()}")
        
        # Update chips display
        self.chips_label.configure(text=f"💰 Chips: {self.chips}")
        
        # Update statistics
        win_rate = (self.wins / max(self.total_games, 1)) * 100
        stats_text = (f"Games: {self.total_games} | Wins: {self.wins} | "
                     f"Losses: {self.losses} | Pushes: {self.pushes} | "
                     f"Win Rate: {win_rate:.1f}% | Streak: {self.streak} | "
                     f"Blackjacks: {self.blackjacks}")
        self.stats_label.configure(text=stats_text)
        
        # Update card count if enabled
        if self.show_count.get():
            count_advice = self.get_count_advice()
            self.count_label.configure(text=f"Count: {self.card_count} | {count_advice}")
        else:
            self.count_label.configure(text="")
        
        # Update button states
        self.update_button_states()
    
    def get_count_advice(self) -> str:
        """Get advice based on card count (Hi-Lo system)"""
        if self.card_count <= -2:
            return "Deck favorable to dealer 📉"
        elif self.card_count >= 2:
            return "Deck favorable to player 📈"
        else:
            return "Neutral deck ➖"
    
    def update_card_count(self, card: Card):
        """Update Hi-Lo card count"""
        if card.rank in ['2', '3', '4', '5', '6']:
            self.card_count += 1
        elif card.rank in ['10', 'J', 'Q', 'K', 'A']:
            self.card_count -= 1
        # 7, 8, 9 are neutral (0)
    
    def toggle_card_count(self):
        """Toggle card counting display"""
        if self.show_count.get():
            self.used_card_count = True
        self.update_display()
    
    def update_button_states(self):
        """Enable/disable buttons based on game state"""
        if self.game_over:
            states = {'deal': 'disabled', 'hit': 'disabled', 'stand': 'disabled', 
                     'split': 'disabled', 'double': 'disabled', 'new': 'normal'}
        else:
            current_hand = self.player_hands[self.current_hand_index]
            can_split = (current_hand.can_split() and self.chips >= self.current_bet 
                        and len(self.player_hands) == 1)
            can_double = (len(current_hand.cards) == 2 and self.chips >= self.current_bet)
            
            states = {
                'deal': 'disabled' if len(current_hand.cards) > 0 else 'normal',
                'hit': 'normal' if len(current_hand.cards) > 0 else 'disabled',
                'stand': 'normal' if len(current_hand.cards) > 0 else 'disabled',
                'split': 'normal' if can_split else 'disabled',
                'double': 'normal' if can_double else 'disabled',
                'new': 'normal'
            }
        
        for action, state in states.items():
            if action in self.action_buttons:
                if CTK_AVAILABLE:
                    self.action_buttons[action].configure(state=state)
                else:
                    self.action_buttons[action].configure(state=state)
    
    def deal_cards(self):
        """Deal initial cards"""
        try:
            bet = int(self.bet_var.get())
            if bet <= 0 or bet > self.chips:
                messagebox.showwarning("Invalid Bet", "Please enter a valid bet amount!")
                return
            self.current_bet = bet
        except ValueError:
            messagebox.showwarning("Invalid Bet", "Please enter a valid bet amount!")
            return
        
        # Clear hands
        self.player_hands = [Hand()]
        self.dealer_hand.clear()
        self.current_hand_index = 0
        self.game_over = False
        self.dealer_hidden = True
        self.insurance_available = False
        
        # Place bet
        self.chips -= self.current_bet
        self.player_hands[0].bet = self.current_bet
        
        # Deal cards
        for _ in range(2):
            card = self.deck.deal_card()
            self.player_hands[0].add_card(card)
            self.update_card_count(card)
            
            card = self.deck.deal_card()
            self.dealer_hand.add_card(card)
            self.update_card_count(card)
        
        # Check for insurance
        if self.dealer_hand.cards[0].rank == 'A':
            self.insurance_available = True
            if messagebox.askyesno("Insurance", "Dealer shows Ace. Buy insurance?"):
                self.buy_insurance()
        
        # Check for blackjacks
        if self.player_hands[0].is_blackjack():
            self.dealer_hidden = False
            if self.dealer_hand.is_blackjack():
                self.end_hand("push")
            else:
                self.blackjacks += 1
                self.end_hand("blackjack")
        elif self.dealer_hand.is_blackjack():
            self.dealer_hidden = False
            self.end_hand("dealer_blackjack")
        
        self.update_display()
    
    def hit(self):
        """Player takes a card"""
        if not self.game_over:
            current_hand = self.player_hands[self.current_hand_index]
            card = self.deck.deal_card()
            current_hand.add_card(card)
            self.update_card_count(card)
            
            if current_hand.is_bust():
                self.busts += 1
                if self.current_hand_index < len(self.player_hands) - 1:
                    self.current_hand_index += 1
                else:
                    self.end_hand("bust")
            
            self.update_display()
    
    def stand(self):
        """Player stands"""
        if not self.game_over:
            if self.current_hand_index < len(self.player_hands) - 1:
                self.current_hand_index += 1
                self.update_display()
            else:
                self.dealer_play()
    
    def double_down(self):
        """Player doubles down"""
        if (not self.game_over and len(self.player_hands[self.current_hand_index].cards) == 2 
            and self.chips >= self.current_bet):
            
            current_hand = self.player_hands[self.current_hand_index]
            self.chips -= self.current_bet
            current_hand.bet *= 2
            
            card = self.deck.deal_card()
            current_hand.add_card(card)
            self.update_card_count(card)
            
            if current_hand.is_bust():
                self.busts += 1
                if self.current_hand_index < len(self.player_hands) - 1:
                    self.current_hand_index += 1
                else:
                    self.end_hand("bust")
            else:
                self.stand()
            
            self.update_display()
    
    def split_hand(self):
        """Split the current hand"""
        if (not self.game_over and len(self.player_hands) == 1 
            and self.player_hands[0].can_split() and self.chips >= self.current_bet):
            
            original_hand = self.player_hands[0]
            new_hand = Hand()
            new_hand.bet = self.current_bet
            self.chips -= self.current_bet
            
            # Move one card to new hand
            new_hand.add_card(original_hand.cards.pop())
            
            # Add cards to both hands
            card1 = self.deck.deal_card()
            original_hand.add_card(card1)
            self.update_card_count(card1)
            
            card2 = self.deck.deal_card()
            new_hand.add_card(card2)
            self.update_card_count(card2)
            
            self.player_hands.append(new_hand)
            self.update_display()
    
    def buy_insurance(self):
        """Buy insurance against dealer blackjack"""
        insurance_cost = self.current_bet // 2
        if self.chips >= insurance_cost:
            self.chips -= insurance_cost
            if self.dealer_hand.is_blackjack():
                self.chips += insurance_cost * 3  # 2:1 payout plus original bet
                messagebox.showinfo("Insurance", "Insurance pays! Dealer has blackjack.")
            else:
                messagebox.showinfo("Insurance", "No blackjack. Insurance lost.")
    
    def dealer_play(self):
        """Dealer plays according to rules"""
        self.dealer_hidden = False
        
        while self.dealer_hand.value() < 17:
            card = self.deck.deal_card()
            self.dealer_hand.add_card(card)
            self.update_card_count(card)
            self.update_display()
            self.root.update()
            time.sleep(0.5)  # Dramatic pause
        
        self.determine_winners()
    
    def determine_winners(self):
        """Determine winners for each hand"""
        dealer_value = self.dealer_hand.value()
        dealer_bust = self.dealer_hand.is_bust()
        
        total_winnings = 0
        results = []
        
        for hand in self.player_hands:
            player_value = hand.value()
            
            if hand.is_bust():
                result = "bust"
            elif dealer_bust:
                result = "win"
                total_winnings += hand.bet * 2
            elif player_value > dealer_value:
                result = "win"
                total_winnings += hand.bet * 2
            elif player_value < dealer_value:
                result = "lose"
            else:
                result = "push"
                total_winnings += hand.bet
            
            results.append(result)
        
        self.chips += total_winnings
        self.end_hand(results[0] if len(results) == 1 else "split_result")
    
    def end_hand(self, result: str):
        """End the current hand and update statistics"""
        self.game_over = True
        self.total_games += 1
        
        # Track lowest chips for comeback achievement
        if self.chips < self.lowest_chips:
            self.lowest_chips = self.chips
        
        if self.chips > 1000 and self.lowest_chips <= 100:
            self.comeback = True
        
        # Update win/loss statistics
        if result in ["win", "blackjack"]:
            self.wins += 1
            self.streak += 1
            if self.streak > self.max_streak:
                self.max_streak = self.streak
        elif result == "push":
            self.pushes += 1
        else:
            self.losses += 1
            self.streak = 0
        
        # Check achievements
        self.check_achievements()
        
        self.update_display()
        self.save_stats()
        
        # Show result message
        messages = {
            "win": "🎉 You Win! 🎉",
            "lose": "😞 You Lose 😞",
            "push": "🤝 Push! 🤝",
            "bust": "💥 Bust! 💥",
            "blackjack": "🃏 BLACKJACK! 🃏",
            "dealer_blackjack": "🎯 Dealer Blackjack 🎯"
        }
        
        if result in messages:
            self.show_result_animation(messages[result])
    
    def show_result_animation(self, message: str):
        """Show animated result message"""
        def animate():
            original_title = self.root.title()
            for i in range(3):
                self.root.title(f"🎰 {message} 🎰")
                time.sleep(0.5)
                self.root.title("🎰 Elite Blackjack Casino 🎰")
                time.sleep(0.5)
            self.root.title(original_title)
        
        threading.Thread(target=animate, daemon=True).start()
    
    def check_achievements(self):
        """Check and unlock achievements"""
        game_state = {
            'wins': self.wins,
            'losses': self.losses,
            'pushes': self.pushes,
            'total_games': self.total_games,
            'blackjacks': self.blackjacks,
            'streak': self.streak,
            'current_bet': self.current_bet,
            'used_card_count': self.used_card_count,
            'comeback': self.comeback
        }
        
        for achievement in self.achievements:
            if achievement.check(game_state):
                self.show_achievement_notification(achievement)
    
    def show_achievement_notification(self, achievement: Achievement):
        """Show achievement unlock notification"""
        self.achievement_label.configure(
            text=f"{achievement.icon} Achievement Unlocked: {achievement.name}!"
        )
        self.achievement_frame.pack(fill=tk.X, padx=10, pady=5)
        
        def hide_notification():
            time.sleep(3)
            self.achievement_frame.pack_forget()
        
        threading.Thread(target=hide_notification, daemon=True).start()
    
    def show_achievements(self):
        """Show achievements window"""
        achievement_window = tk.Toplevel(self.root)
        achievement_window.title("🏆 Achievements")
        achievement_window.geometry("500x400")
        achievement_window.configure(bg='#2b2b2b')
        
        # Scrollable frame for achievements
        canvas = tk.Canvas(achievement_window, bg='#2b2b2b')
        scrollbar = ttk.Scrollbar(achievement_window, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#2b2b2b')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Add achievements
        for achievement in self.achievements:
            frame = tk.Frame(scrollable_frame, bg='#404040', relief='raised', bd=2)
            frame.pack(fill=tk.X, padx=10, pady=5)
            
            status = "✅" if achievement.unlocked else "❌"
            title_text = f"{status} {achievement.icon} {achievement.name}"
            
            tk.Label(frame, text=title_text, font=("Arial", 12, "bold"), 
                    bg='#404040', fg='white').pack(anchor='w', padx=10, pady=2)
            
            tk.Label(frame, text=achievement.description, font=("Arial", 10), 
                    bg='#404040', fg='lightgray').pack(anchor='w', padx=10)
            
            if achievement.unlocked and achievement.unlock_date:
                date_text = f"Unlocked: {achievement.unlock_date.strftime('%Y-%m-%d %H:%M')}"
                tk.Label(frame, text=date_text, font=("Arial", 8), 
                        bg='#404040', fg='yellow').pack(anchor='w', padx=10, pady=2)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def new_game(self):
        """Start a new game"""
        if self.chips <= 0:
            if messagebox.askyesno("Game Over", 
                                 "You're out of chips! Start over with 1000 chips?"):
                self.chips = 1000
                self.save_stats()
            else:
                return
        
        self.player_hands = [Hand()]
        self.dealer_hand.clear()
        self.current_hand_index = 0
        self.game_over = False
        self.dealer_hidden = True
        self.insurance_available = False
        
        self.update_display()
    
    def run(self):
        """Start the game"""
        self.root.mainloop()

if __name__ == "__main__":
    # Create and run the game
    game = BlackjackGame()
    game.run()
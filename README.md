# 🎰 Elite Blackjack Casino 🎰

An innovative and feature-rich Blackjack game with an exceptional user interface and engaging gameplay mechanics. This isn't just another card game - it's a complete casino experience with achievements, statistics tracking, card counting assistance, and modern UI design.

![Python](https://img.shields.io/badge/python-v3.8+-blue.svg)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## 🌟 Innovative Features

### 🎮 Core Gameplay
- **Professional Blackjack Rules**: Full implementation with proper Ace handling, splitting, doubling down
- **6-Deck Shoe**: Realistic casino environment with automatic reshuffling
- **Insurance Option**: Available when dealer shows an Ace
- **Hand Splitting**: Split pairs with individual betting on each hand
- **Double Down**: Double your bet on favorable hands

### 🧠 Advanced Features
- **🧮 Card Counting Assistant**: Hi-Lo counting system with strategic advice
- **📊 Real-time Statistics**: Win rate, streak tracking, and comprehensive game history
- **🏆 Achievement System**: 7 unique achievements to unlock with progress tracking
- **💰 Flexible Betting**: Quick bet buttons and custom bet amounts
- **🎯 Strategic Hints**: Deck favorability indicators based on card count

### 🎨 User Experience Excellence
- **Modern Dark Theme**: Eye-friendly design with professional casino aesthetics
- **🎭 Animated Results**: Title bar animations for wins, losses, and blackjacks
- **🔔 Achievement Notifications**: Real-time popups when achievements are unlocked
- **📈 Persistent Progress**: Automatic save/load of statistics and achievements
- **⚡ Responsive UI**: Smart button states and real-time display updates

### 🏆 Achievement System
Unlock these exciting achievements as you play:

1. **🥇 First Win** - Win your first hand
2. **🍀 Lucky Seven** - Win 7 hands in a row
3. **🃏 Blackjack Master** - Get 10 blackjacks
4. **💰 High Roller** - Bet 100 chips or more
5. **🧮 Card Counter** - Use the card counting feature
6. **📈 Comeback Kid** - Win after being down to 100 chips
7. **💯 Century Club** - Play 100 games

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Quick Start

1. **Clone or download the project**
   ```bash
   git clone <repository-url>
   cd elite-blackjack-casino
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the game**
   ```bash
   python blackjack_game.py
   ```

### Alternative Setup (if CustomTkinter fails)
The game gracefully falls back to standard Tkinter if CustomTkinter isn't available:
```bash
pip install pillow numpy
python blackjack_game.py
```

## 🎯 How to Play

### Basic Controls
- **💰 Set Bet**: Use quick buttons (10, 25, 50, 100) or enter custom amount
- **🎯 Deal**: Start a new hand
- **👍 Hit**: Take another card
- **✋ Stand**: Keep current hand
- **✌️ Split**: Split pairs (when available)
- **💰 Double**: Double bet and take one card
- **🔄 New Game**: Reset and start fresh

### Advanced Features
- **Card Counting**: Enable the "🧮 Show Card Count" checkbox to see the running count and strategic advice
- **Statistics**: View your performance metrics in real-time
- **Achievements**: Click "🏆 Achievements" to see your progress

### Game Rules
- Goal: Get as close to 21 as possible without going over
- Face cards (J, Q, K) = 10 points
- Aces = 1 or 11 (automatically optimized)
- Dealer must hit on 16, stand on 17
- Blackjack (21 with 2 cards) pays 3:2
- Insurance pays 2:1 when dealer has blackjack

## 📊 Technical Features

### Architecture
- **Object-Oriented Design**: Clean separation of Card, Deck, Hand, and Game classes
- **Modern Python**: Type hints, proper exception handling, and clean code structure
- **Dual UI Support**: CustomTkinter for modern look, graceful fallback to standard Tkinter
- **Persistent Storage**: JSON-based statistics and achievement tracking

### Performance
- **Efficient Algorithms**: Optimized card dealing and hand evaluation
- **Memory Management**: Proper cleanup and resource management
- **Threading**: Non-blocking UI updates and animations
- **Responsive Design**: Adaptive layout that works on different screen sizes

### Security & Reliability
- **Input Validation**: Robust error handling for all user inputs
- **Save System**: Automatic backup of game progress
- **Graceful Degradation**: Continues working even if optional features fail

## 🎨 Customization

### UI Themes
The game automatically detects and uses:
- **CustomTkinter**: Modern dark theme with rounded corners
- **Standard Tkinter**: Classic theme with custom colors

### Color Scheme
- Background: Dark gray (#2b2b2b)
- Game Table: Casino green (#0d4f0d)
- Accents: Gold (#FFD700) for achievements
- Text: High contrast white/yellow for readability

## 📁 File Structure

```
elite-blackjack-casino/
├── blackjack_game.py          # Main game file
├── requirements.txt           # Python dependencies
├── README.md                 # This file
├── blackjack_stats.json     # Auto-generated statistics (created on first run)
└── hello.py                  # Original file (can be removed)
```

## 🔧 Configuration

### Default Settings
- Starting chips: 1000
- Default bet: 10
- Number of decks: 6
- Dealer hits on soft 17: Yes
- Blackjack pays: 3:2

### Customizable Options
You can modify these in the code:
- Starting chip amount
- Deck count
- Achievement conditions
- UI colors and fonts
- Animation speeds

## 🎲 Game Statistics

The game tracks comprehensive statistics including:
- Total games played
- Wins, losses, and pushes
- Win percentage
- Current and maximum win streaks
- Number of blackjacks achieved
- Achievement progress
- Chip balance history

## 🛟 Troubleshooting

### Common Issues

**Game won't start:**
- Ensure Python 3.8+ is installed
- Install required packages: `pip install -r requirements.txt`

**CustomTkinter not working:**
- Game will automatically use standard Tkinter
- All features remain functional

**Statistics not saving:**
- Ensure write permissions in the game directory
- Check for `blackjack_stats.json` file creation

**Performance issues:**
- Close other applications to free memory
- Reduce window size if needed

## 🎯 Future Enhancements

Potential additions for future versions:
- 🔊 Sound effects and background music
- 🌐 Online multiplayer support
- 🎨 Multiple UI themes
- 📱 Mobile-friendly version
- 🤖 AI opponents
- 📈 Advanced analytics dashboard

## 🏅 Credits

Created with passion for an exceptional gaming experience. Features include:
- Professional game logic implementation
- Modern UI design principles
- Comprehensive user experience design
- Achievement and progression systems

## 📄 License

This project is licensed under the MIT License - feel free to modify and distribute as needed.

---

## 🎮 Ready to Play?

Start your Elite Blackjack Casino experience now:

```bash
python blackjack_game.py
```

**Good luck at the tables! 🍀**
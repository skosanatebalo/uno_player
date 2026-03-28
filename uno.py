import random

# UNO colours
colours = ["green", "red", "blue", "yellow"]

# Normal UNO cards
number_cards = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
action_cards = ["skip", "draw 2", "reverse"]

# Wild cards
wild_cards = ["wild", "wild draw 4"]

deck = []

# Add coloured cards
for colour in colours:
    for number in number_cards:
        deck.append((colour, number))

    for action in action_cards:
        deck.append((colour, action))

# Add wild cards
for i in range(4):
    deck.append(("black", "wild"))
    deck.append(("black", "wild draw 4"))


# Shuffle the deck
random.shuffle(deck)

# Players
player1 = []
player2 = []

# Deal 7 cards to each player
for i in range(7):
    player1.append(deck.pop())
    player2.append(deck.pop())

# Start discard pile with one card
discard_pile = [deck.pop()]

# Remaining cards become draw pile
draw_pile = deck

# Show game setup
print("Player 1 cards:", player1)
print("Player 2 cards:", player2)
print("Top of discard pile:", discard_pile[-1])
print("Cards left in draw pile:", len(draw_pile))
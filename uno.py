import random


def create_uno_deck():
    colours = ["red", "yellow", "green", "blue"]
    deck = []

    for colour in colours:
        # One 0 card per colour
        deck.append((colour, 0))

        # Two of each 1-9 card per colour
        for number in range(1, 10):
            deck.append((colour, number))
            deck.append((colour, number))

        # Two of each action card per colour
        for action in ["skip", "reverse", "draw 2"]:
            deck.append((colour, action))
            deck.append((colour, action))

    # 4 wild and 4 wild draw 4 cards
    for _ in range(4):
        deck.append(("wild", "wild"))
        deck.append(("wild", "wild draw 4"))

    random.shuffle(deck)
    return deck


def card_to_string(card):
    colour, value = card
    return f"{colour} {value}"


def show_hand(hand):
    print("\nYour cards:")
    for index, card in enumerate(hand):
        print(f"{index}: {card_to_string(card)}")


def can_play(card, top_card, current_colour):
    colour, value = card
    top_colour, top_value = top_card

    if colour == "wild":
        return True

    if colour == current_colour:
        return True

    if value == top_value:
        return True

    return False


def refill_draw_pile(draw_pile, discard_pile):
    if len(draw_pile) == 0 and len(discard_pile) > 1:
        top_card = discard_pile.pop()
        cards_to_shuffle = discard_pile[:]
        random.shuffle(cards_to_shuffle)
        draw_pile.extend(cards_to_shuffle)
        discard_pile.clear()
        discard_pile.append(top_card)


def choose_colour():
    while True:
        colour = input("Choose a colour (red, yellow, green, blue): ").strip().lower()
        if colour in ["red", "yellow", "green", "blue"]:
            return colour
        print("Invalid colour. Try again.")


def apply_card_effect(card, players, current_index, direction, draw_pile, discard_pile):
    colour, value = card
    skip_steps = 1

    if value == "skip":
        print("Next player is skipped.")
        skip_steps = 2

    elif value == "reverse":
        print("Direction has changed.")
        if len(players) == 2:
            skip_steps = 2
        direction *= -1

    elif value == "draw 2":
        next_index = (current_index + direction) % len(players)
        print(f"{players[next_index]['name']} draws 2 cards and loses a turn.")

        for _ in range(2):
            refill_draw_pile(draw_pile, discard_pile)
            if draw_pile:
                players[next_index]["hand"].append(draw_pile.pop())

        skip_steps = 2

    elif value == "wild":
        new_colour = choose_colour()
        print(f"Colour changed to {new_colour}.")
        colour = new_colour

    elif value == "wild draw 4":
        new_colour = choose_colour()
        print(f"Colour changed to {new_colour}.")

        next_index = (current_index + direction) % len(players)
        print(f"{players[next_index]['name']} draws 4 cards and loses a turn.")

        for _ in range(4):
            refill_draw_pile(draw_pile, discard_pile)
            if draw_pile:
                players[next_index]["hand"].append(draw_pile.pop())

        colour = new_colour
        skip_steps = 2

    return direction, skip_steps, colour


def setup_game():
    while True:
        try:
            num_players = int(input("Enter number of players (2-10): "))
            if 2 <= num_players <= 10:
                break
            print("Please enter a number from 2 to 10.")
        except ValueError:
            print("Please enter a valid number.")

    players = []
    for i in range(num_players):
        name = input(f"Enter name for player {i + 1}: ").strip()
        if not name:
            name = f"Player {i + 1}"
        players.append({"name": name, "hand": []})

    deck = create_uno_deck()

    for _ in range(7):
        for player in players:
            player["hand"].append(deck.pop())

    discard_pile = []
    while True:
        first_card = deck.pop()
        if first_card[0] != "wild" and first_card[1] not in ["skip", "reverse", "draw 2"]:
            discard_pile.append(first_card)
            current_colour = first_card[0]
            break
        else:
            deck.insert(0, first_card)
            random.shuffle(deck)

    draw_pile = deck
    return players, draw_pile, discard_pile, current_colour


def play_game():
    players, draw_pile, discard_pile, current_colour = setup_game()

    current_index = 0
    direction = 1

    while True:
        player = players[current_index]
        hand = player["hand"]
        top_card = discard_pile[-1]

        print("\n" + "=" * 50)
        print(f"Top card: {card_to_string(top_card)}")
        print(f"Current colour: {current_colour}")
        print(f"{player['name']}'s turn")
        print(f"Cards in hand: {len(hand)}")

        playable_indexes = []
        for i, card in enumerate(hand):
            if can_play(card, top_card, current_colour):
                playable_indexes.append(i)

        show_hand(hand)

        if playable_indexes:
            print("\nPlayable card indexes:", playable_indexes)
            print("Type the card index to play it, or type 'draw' to draw a card.")

            choice = input("Your move: ").strip().lower()

            if choice == "draw":
                refill_draw_pile(draw_pile, discard_pile)
                if draw_pile:
                    drawn_card = draw_pile.pop()
                    hand.append(drawn_card)
                    print(f"You drew: {card_to_string(drawn_card)}")

                    if can_play(drawn_card, top_card, current_colour):
                        play_drawn = input("Do you want to play this card? (yes/no): ").strip().lower()
                        if play_drawn == "yes":
                            card = hand.pop(-1)
                            discard_pile.append(card)

                            if card[0] != "wild":
                                current_colour = card[0]

                            direction, skip_steps, chosen_colour = apply_card_effect(
                                card, players, current_index, direction, draw_pile, discard_pile
                            )

                            if card[0] == "wild":
                                current_colour = chosen_colour

                            if len(hand) == 1:
                                print(f"{player['name']} says UNO!")

                            if len(hand) == 0:
                                print(f"\n{player['name']} wins the game!")
                                break

                            current_index = (current_index + direction * skip_steps) % len(players)
                        else:
                            current_index = (current_index + direction) % len(players)
                    else:
                        current_index = (current_index + direction) % len(players)
                else:
                    print("No cards left to draw.")
                    current_index = (current_index + direction) % len(players)

            else:
                try:
                    chosen_index = int(choice)

                    if chosen_index < 0 or chosen_index >= len(hand):
                        print("That card does not exist.")
                        continue

                    chosen_card = hand[chosen_index]

                    if not can_play(chosen_card, top_card, current_colour):
                        print("You cannot play that card.")
                        continue

                    card = hand.pop(chosen_index)
                    discard_pile.append(card)

                    if card[0] != "wild":
                        current_colour = card[0]

                    direction, skip_steps, chosen_colour = apply_card_effect(
                        card, players, current_index, direction, draw_pile, discard_pile
                    )

                    if card[0] == "wild":
                        current_colour = chosen_colour

                    if len(hand) == 1:
                        print(f"{player['name']} says UNO!")

                    if len(hand) == 0:
                        print(f"\n{player['name']} wins the game!")
                        break

                    current_index = (current_index + direction * skip_steps) % len(players)

                except ValueError:
                    print("Please enter a valid card index or 'draw'.")

        else:
            print("\nNo playable cards. You must draw.")
            refill_draw_pile(draw_pile, discard_pile)

            if draw_pile:
                drawn_card = draw_pile.pop()
                hand.append(drawn_card)
                print(f"You drew: {card_to_string(drawn_card)}")

                if can_play(drawn_card, top_card, current_colour):
                    play_drawn = input("Do you want to play this card? (yes/no): ").strip().lower()
                    if play_drawn == "yes":
                        card = hand.pop(-1)
                        discard_pile.append(card)

                        if card[0] != "wild":
                            current_colour = card[0]

                        direction, skip_steps, chosen_colour = apply_card_effect(
                            card, players, current_index, direction, draw_pile, discard_pile
                        )

                        if card[0] == "wild":
                            current_colour = chosen_colour

                        if len(hand) == 1:
                            print(f"{player['name']} says UNO!")

                        if len(hand) == 0:
                            print(f"\n{player['name']} wins the game!")
                            break

                        current_index = (current_index + direction * skip_steps) % len(players)
                    else:
                        current_index = (current_index + direction) % len(players)
                else:
                    current_index = (current_index + direction) % len(players)
            else:
                print("No cards left to draw.")
                current_index = (current_index + direction) % len(players)


play_game()
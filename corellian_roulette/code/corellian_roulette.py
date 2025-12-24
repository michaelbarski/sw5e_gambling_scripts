import random
from dataclasses import dataclass, field
from typing import Dict, List
import pandas as pd

# --- Dataclasses ---
@dataclass
class PlayerBet:
    name: str
    bets: Dict[str, int]  # Example: {"6": 10, "Doubles": 5, "Evens": 5}
    total_winnings: int = 0

# --- Payout table (2d6 outcomes) ---
PAYOUTS = {
    "2": 35, "3": 17, "4": 11, "5": 8, "6": 6,
    "7": 5, "8": 6, "9": 8, "10": 11, "11": 17, "12": 35,
    "Doubles": 5, "Evens": 1, "Odds": 1, "Critical Failure": 18
}

# --- Main Game Class ---
class CorellianRoulette:
    def __init__(self, players: List[PlayerBet]):
        self.players = players

    def roll_dice(self):
        d6_1 = random.randint(1, 6)
        d6_2 = random.randint(1, 6)
        d20 = random.randint(1, 20)
        return d6_1, d6_2, d20

    def play_round(self, d6_1=None, d6_2=None, d20=None):
        if not all([d6_1, d6_2, d20]):
            d6_1, d6_2, d20 = self.roll_dice()
        total = d6_1 + d6_2
        is_doubles = d6_1 == d6_2
        is_even = total % 2 == 0
        is_crit_fail = d20 == 1

        print(f"\n🎲 Rolling the dice...")
        print(f"  2d6: {d6_1} + {d6_2} = {total}")
        print(f"  d20: {d20} {'(Critical Failure!)' if is_crit_fail else ''}")

        # Record winnings for this round
        round_results = []

        for player in self.players:
            winnings = 0
            bet_summary = []

            for bet, amount in player.bets.items():
                payout = 0

                # Handle critical failure
                if is_crit_fail and bet == "Critical Failure":
                    payout = amount * PAYOUTS["Critical Failure"]
                elif is_crit_fail:
                    payout = 0  # All other bets lose
                else:
                    # Handle regular outcomes
                    if bet == str(total):
                        payout = amount * PAYOUTS[bet]
                    elif bet == "Doubles" and is_doubles:
                        payout = amount * PAYOUTS["Doubles"]
                    elif bet == "Evens" and is_even:
                        payout = amount * PAYOUTS["Evens"]
                    elif bet == "Odds" and not is_even:
                        payout = amount * PAYOUTS["Odds"]

                # Update totals
                if payout > 0:
                    player.total_winnings += payout
                    winnings += payout
                    bet_summary.append(f"{bet} won {payout}cr")
                else:
                    player.total_winnings -= amount  # Lose bet
                    bet_summary.append(f"{bet} lost ({amount}cr)")

            print(f"\n💰 {player.name}'s results:")
            for b in bet_summary:
                print(f"   - {b}")

            round_results.append({
                "Player": player.name,
                "Round Winnings": winnings,
                "Total Winnings": player.total_winnings
            })

        # --- Display DataFrames ---
        round_df = pd.DataFrame(round_results)[["Player", "Round Winnings"]]
        totals_df = pd.DataFrame(round_results)[["Player", "Total Winnings"]]

        print("\n📊 Round Summary:")
        display(round_df)

        print("\n🏆 Total Winnings:")
        display(totals_df)

        return round_df, totals_df

#!/usr/bin/env python3
"""
Terminal Pet -- Your ASCII companion lives in the terminal!
A Tamagotchi-style pet with stats, emotions, and animations.

Usage: python3 main.py
"""

import time
import math
import random
import sys
import json
import os

# ─── Frame constants ───

FRAMES = {
    "happy": [
        "  ╱|、\n (˚ˎ 。7\n  |、˜〵\n  じしˍ,)ノ",
        "  ╱|、\n (⌒‿⌒)\n  |、˜〵\n  じしˍ,)ノ",
        "  ╱|、\n (°∀°) 7\n  |、˜〵\n  じしˍ,)ノ",
    ],
    "normal": [
        "  ╱|、\n (˚ˎ 。7\n  |、˜〵\n  じしˍ,)ノ",
        "  ╱|、\n (·_·) 7\n  |、˜〵\n  じしˍ,)ノ",
    ],
    "sad": [
        "  ╱|、\n (˃̣̣̥﹏˂̣̣̥。7\n  |、˜〵\n  じしˍ,)ノ",
        "  ╱|、\n (×_×) 7\n  |、˜〵\n  じしˍ,)ノ       💧",
    ],
    "hungry": [
        "  ╱|、\n (˃_˂。7\n  |、˜〵\n  じしˍ,)ノ  🍽",
    ],
    "sleeping": [
        "  ╱|、\n (˘ω˘) z\n  |、˜〵\n  じしˍ,)ノ    Zzz",
        "  ╱|、\n (=‿=)  Z\n  |、˜〵\n  じしˍ,)ノ      zzz",
    ],
    "playing": [
        "  ╱|、\n (≧▽≦)7\n  |、˜〵\n  じしˍ,)ノ ✨",
        r"  ╱|、  " "\n" r" (≧▽≦)7 🌟" "\n" "  |、˜〵" "\n" "  じしˍ,)ノ",
    ],
    "eating": [
        "  ╱|、\n (˵˚ᗜ˚)7\n  |、˜〵\n  じしˍ,)ノ  🍕",
        "  ╱|、\n (=^‥^=)7\n  |、˜〵\n  じしˍ,)ノ  🍗",
    ],
}


class Pet:
    """An ASCII pet that lives in your terminal."""

    SAVE_PATH = os.path.expanduser("~/.terminal_pet.json")

    def __init__(self, name="Nyako"):
        self.name = name
        self.happiness = 80
        self.hunger = 30       # 0 = full, 100 = starving
        self.energy = 80
        self.mood = "happy"
        self.alive = True
        self.age = 0  # in ticks

    @classmethod
    def load(cls):
        if os.path.exists(cls.SAVE_PATH):
            with open(cls.SAVE_PATH) as f:
                data = json.load(f)
            pet = cls(data["name"])
            pet.happiness = data["happiness"]
            pet.hunger = data["hunger"]
            pet.energy = data["energy"]
            pet.alive = data.get("alive", True)
            # Calculate hunger increase while away
            if "last_save" in data:
                seconds_ago = time.time() - data["last_save"]
                elapsed_minutes = seconds_ago / 60
                # Time passes: hunger grows, energy drops
                hunger_growth = min(int(elapsed_minutes / 5), 50)
                energy_drop = min(int(elapsed_minutes / 8), 40)
                pet.hunger = min(100, pet.hunger + hunger_growth)
                pet.energy = max(0, pet.energy - energy_drop)
            pet._update_mood()
            return pet
        return cls()

    def save(self):
        data = {
            "name": self.name,
            "happiness": self.happiness,
            "hunger": self.hunger,
            "energy": self.energy,
            "alive": self.alive,
            "last_save": time.time(),
        }
        with open(self.SAVE_PATH, "w") as f:
            json.dump(data, f)

    def _update_mood(self):
        if not self.alive:
            self.mood = "dead"
        elif self.energy <= 10:
            self.mood = "sleeping"
        elif self.hunger >= 80:
            self.mood = "hungry"
        elif self.hunger >= 50 or self.happiness <= 30:
            self.mood = "sad"
        elif self.happiness >= 80 and self.hunger <= 30:
            self.mood = "happy"
        else:
            self.mood = "normal"

    def tick(self):
        """Advance one time tick. Decay stats naturally."""
        if not self.alive:
            return

        self.age += 1
        self.hunger = min(100, self.hunger + random.randint(1, 3))
        self.energy = max(0, self.energy - random.randint(0, 2))

        if self.hunger >= 90:
            self.happiness = max(0, self.happiness - random.randint(3, 6))
        elif self.happiness < 70:
            self.happiness = min(100, self.happiness + random.randint(0, 1))

        if self.energy <= 0:
            self.energy = min(100, self.energy + random.randint(2, 4))  # Resting
            self.mood = "sleeping"

        self._update_mood()

    def feed(self):
        """Feed the pet. Reduces hunger, boosts happiness slightly."""
        if not self.alive:
            return "Your pet has crossed the rainbow bridge... 🌈"

        self.hunger = max(0, self.hunger - random.randint(15, 25))
        self.happiness += random.randint(3, 8)
        self.energy += random.randint(0, 5)
        self._update_mood()
        foods = ["🍕", "🍗", "🍜", "🐟", "🍰", "🍩"]
        return f"Yummy! {self.name} ate some {random.choice(foods)}!"

    def play(self):
        """Play with the pet. Boosts happiness, costs energy."""
        if not self.alive:
            return "Your pet is no longer with us... 🌈"

        if self.energy < 15:
            return f"{self.name} is too tired to play. Try feeding or resting!"

        self.hunger += random.randint(5, 10)
        self.energy -= random.randint(8, 15)
        self.happiness += random.randint(8, 15)
        self._update_mood()
        activities = ["chased a laser pointer", "played fetch", "did a zoomie",
                      "caught a butterfly", "knocked something off a shelf"]
        return f"{self.name} {random.choice(activities)}! So fun!"

    def sleep(self):
        """Let the pet rest. Restores energy."""
        if not self.alive:
            return "Your pet sleeps eternally... 🌈"

        self.energy = min(100, self.energy + random.randint(20, 35))
        self.hunger += random.randint(3, 8)
        self._update_mood()
        return f"Zzz... {self.name} is recharging! Energy: {self.energy}%"

    def get_frame(self):
        """Get a random ASCII frame for the current mood."""
        if not self.alive:
            return "  ╱|、\n (x _ x)\n  |、˜〵\n  ﾚし  )ノ   🌈"
        frames = FRAMES.get(self.mood, FRAMES["normal"])
        return random.choice(frames)

    def status(self):
        """Return a formatted status string."""
        alive_str = "💖 ALIVE" if self.alive else "💀 CROSSED OVER"

        def bar(value, max_len=20):
            filled = int(value / 100 * max_len)
            full = filled * "█"
            empty = (max_len - filled) * "░"
            return f"[{full}{empty}] {value}%"

        lines = [
            f"🐾 {self.name} (Age: {self.age} ticks)",
            f"Status: {alive_str}",
            "",
            f"😄 Happiness  {bar(self.happiness)}",
            f"🍖 Hunger     {bar(self.hunger)}",
            f"⚡ Energy     {bar(self.energy)}",
            f"Current mood: {self.mood.upper()}",
        ]
        return "\n".join(lines)


# ─── Main Loop ───

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def get_action():
    print(f"\n  [1] Feed  [2] Play  [3] Sleep  [4] Status  [5] Status  [q] Quit")
    try:
        return input(f"\n  > ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        return "q"


def main():
    pet = Pet.load()
    clear_screen()
    print(f"  🐾 {pet.name} says hello!")
    if pet.age > 0:
        print(f"  (Welcome back! {pet.age} ticks have passed)")
    time.sleep(1)

    while True:
        clear_screen()

        # Display pet frame
        frame = pet.get_frame()
        print(f"\n  {pet.status()}\n")

        # Center the ASCII art roughly
        for line in frame.split("\n"):
            print(f"       {line}")
        print()

        print(f"  {pet.name} is feeling {pet.mood}...")

        # Tick
        pet.tick()
        pet.save()

        # Menu loop - do NOT auto-tick during idle, only after action
        action = get_action()
        if action == "q":
            pet.save()
            print(f"\n  {pet.name} says bye! See you later! 👋")
            break
        elif action == "1":
            msg = pet.feed()
        elif action == "2":
            msg = pet.play()
        elif action == "3":
            msg = pet.sleep()
        elif action == "4":
            msg = pet.status()
        else:
            msg = f"Unknown action. Pick 1-5 or q."

        # Show result with a brief animation
        print(f"\n  {msg}")
        print("  " + "─" * 36)
        time.sleep(1.5)
        pet.tick()  # one tick after every action


if __name__ == "__main__":
    main()

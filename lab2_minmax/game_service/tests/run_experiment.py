import httpx
import asyncio
import time

API_URL = "http://localhost:8001/api/v1"

heuristics = ["aggressive", "defensive", "piece_count", "weighted"]
num_games_per_matchup = 5
depth = 3 # Głębokość 3, aby eksperyment nie trwał wieki

async def play_game(w_heuristic, b_heuristic):
    payload = {
        "player_w": {
            "heuristic_type": w_heuristic,
            "max_depth": depth
        },
        "player_b": {
            "heuristic_type": b_heuristic,
            "max_depth": depth
        },
        "rows": 10,
        "cols": 10
    }
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        # Startujemy nową grę
        res = await client.post(f"{API_URL}/start", json=payload)
        res.raise_for_status()
        
        # Czekamy na koniec gry odpytując serwer
        while True:
            await asyncio.sleep(0.5) 
            state_res = await client.get(f"{API_URL}/board")
            state_res.raise_for_status()
            state = state_res.json()
            
            if state.get("game_over"):
                return state.get("winner")

async def main():
    wins = {h: 0 for h in heuristics}
    
    print(f"Rozpoczynam turniej (Głębokość: {depth}, Gier na pare: {num_games_per_matchup})...")
    print("Zwróć uwagę, że obliczenia po stronie serwera mogą chwilę zająć.")
    
    for w_h in heuristics:
        for b_h in heuristics:
            if w_h == b_h:
                continue # Zazwyczaj pomija się mecze "same ze sobą", bo wygrywa zawsze ten kto zaczyna
                
            print(f"\nMecz: {w_h} (Białe) vs {b_h} (Czarne)")
            for i in range(num_games_per_matchup):
                try:
                    winner_color = await play_game(w_h, b_h)
                    winner_h = w_h if winner_color == 'W' else b_h
                    wins[winner_h] += 1
                    print(f"  Gra {i+1}: Wygrywa {winner_color} ({winner_h})")
                except Exception as e:
                    print(f"  Gra {i+1}: Błąd podczas gry - {e}")
                
    print("\n" + "="*30)
    print("--- WYNIKI KOŃCOWE ---")
    print("="*30)
    print(f"Aggresive\t\t{wins['aggressive']}")
    print(f"Defensive\t\t{wins['defensive']}")
    print(f"Piece Count (simple)\t{wins['piece_count']}")
    print(f"Weighted\t\t{wins['weighted']}")

if __name__ == "__main__":
    asyncio.run(main())

import argparse
import httpx
import asyncio
import sys
import os

API_URL = "http://localhost:8001/api/v1"

def print_board(state):
    os.system('cls' if os.name == 'nt' else 'clear')
    print("=" * 30)
    print(f"Turn: {state.get('turn')} | To Move: {state.get('current_player')}")
    print("=" * 30)
    
    board = state.get("board", [])
    for row in board:
        # Format the row for better CLI display
        row_str = " ".join([f"[{c}]" if c != '_' else "[ ]" for c in row])
        # Add basic coloring if on a supported terminal (ANSI)
        row_str = row_str.replace("[W]", "[\033[97mW\033[0m]")
        row_str = row_str.replace("[B]", "[\033[90mB\033[0m]")
        print(row_str)
    
    print("=" * 30)
    
    if state.get("game_over"):
        winner = state.get("winner")
        print(f"\nGAME OVER! Winner: {winner}")

async def main():
    parser = argparse.ArgumentParser(description="Breakthrough CLI")
    parser.add_argument("--rows", type=int, default=8, help="Number of board rows")
    parser.add_argument("--cols", type=int, default=8, help="Number of board columns")
    parser.add_argument("--w-heuristic", type=str, default="adaptive", choices=["aggressive", "defensive", "weighted", "piece_count", "adaptive"], help="White heuristic")
    parser.add_argument("--w-depth", type=int, default=4, help="White max depth")
    parser.add_argument("--b-heuristic", type=str, default="aggressive", choices=["aggressive", "defensive", "weighted", "piece_count", "adaptive"], help="Black heuristic")
    parser.add_argument("--b-depth", type=int, default=4, help="Black max depth")
    
    args = parser.parse_args()

    payload = {
        "player_w": {
            "heuristic_type": args.w_heuristic,
            "max_depth": args.w_depth
        },
        "player_b": {
            "heuristic_type": args.b_heuristic,
            "max_depth": args.b_depth
        },
        "rows": args.rows,
        "cols": args.cols
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            print(f"Starting {args.rows}x{args.cols} game: {args.w_heuristic} (W) vs {args.b_heuristic} (B)...")
            res = await client.post(f"{API_URL}/start", json=payload)
            res.raise_for_status()
            
            last_turn = 0
            while True:
                await asyncio.sleep(0.2) 
                state_res = await client.get(f"{API_URL}/board")
                state_res.raise_for_status()
                state = state_res.json()
                
                # Only re-render if turn advanced or game is over
                if state.get("turn") != last_turn or state.get("game_over"):
                    print_board(state)
                    last_turn = state.get("turn")
                
                if state.get("game_over"):
                    break
                    
    except httpx.ConnectError:
        print(f"Connection Error: Could not connect to API at {API_URL}.")
        print("Please ensure the game_service is running via docker-compose up.")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nExiting CLI...")
        sys.exit(0)

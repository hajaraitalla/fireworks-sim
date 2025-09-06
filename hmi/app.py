"""
Minimal HMI prototype (simulation). No hardware control.
Shows channel continuity and allows simulated "fire" events (no effect).
"""
import argparse, time, csv, sys, random

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--simulate", action="store_true", help="Run with simulated channels")
    ap.add_argument("--channels", type=int, default=8)
    ap.add_argument("--csv", help="Optional log CSV file")
    args = ap.parse_args()

    writer = None
    if args.csv:
        f = open(args.csv, "w", newline="")
        writer = csv.writer(f)
        writer.writerow(["t_s","event","ch","detail"])

    chans = [{"id": i+1, "continuity": True, "last": None} for i in range(args.channels)]

    print("HMI (simulation). Type: 'status', 'arm', 'fire <ch>', 'fault', 'safe', 'quit'")
    armed = False

    while True:
        try:
            cmd = input("> ").strip()
        except EOFError:
            break

        ts = round(time.time(), 2)

        if cmd == "status":
            for c in chans:
                print(f"CH{c['id']:02d} continuity={'OK' if c['continuity'] else 'OPEN'} last={c['last']}")
        elif cmd == "arm":
            armed = True
            print("System ARMED (simulated two-step/key/E-stop checks assumed OK).")
            if writer: writer.writerow([ts, "ARM", "", ""])
        elif cmd.startswith("fire "):
            if not armed:
                print("Not ARMED.")
                continue
            try:
                ch = int(cmd.split()[1])
            except Exception:
                print("Usage: fire <channel>")
                continue
            if ch < 1 or ch > len(chans):
                print("Invalid channel")
                continue
            c = chans[ch-1]
            if not c["continuity"]:
                print(f"CH{ch:02d} OPEN; cannot fire.")
            else:
                c["last"] = "FIRE"
                print(f"Fired CH{ch:02d} (simulation).")
                if writer: writer.writerow([ts, "FIRE", ch, "sim"])
                # Randomly drop continuity after fire (simulated igniter).
                if random.random() < 0.3:
                    c["continuity"] = False
        elif cmd == "fault":
            print("FAULT state (simulated).")
            if writer: writer.writerow([ts, "FAULT", "", ""])
            armed = False
        elif cmd == "safe":
            armed = False
            print("SAFE state.")
            if writer: writer.writerow([ts, "SAFE", "", ""])
        elif cmd == "quit":
            break
        else:
            print("Commands: status | arm | fire <ch> | fault | safe | quit")

if __name__ == "__main__":
    main()

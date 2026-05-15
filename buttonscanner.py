import asyncio, json
from bleak import BleakScanner, BleakClient
import argparse

parser = argparse.ArgumentParser()

parser.add_argument(
    "--retryDelay",
    type=float,
    default=3
)

parser.add_argument(
    "--pollInterval",
    type=float,
    default=1
)

parser.add_argument(
    "--scanTimeout",
    type=float,
    default=10
)

args = parser.parse_args()

SCAN_TIMEOUT = args.scanTimeout
RETRY_DELAY = args.retryDelay
CONNECTION_POLL_INTERVAL = args.pollInterval

UART_TX = "6e400003-b5a3-f393-e0a9-e50e24dcca9e"

def emit(obj):
    print(json.dumps(obj), flush=True)

async def main():
    while True:
        try:
            emit({"type": "status", "message": "scanning"})

            device = await BleakScanner.find_device_by_filter(
                lambda d, ad: d.name and d.name.startswith("Puck.js"),
                timeout=SCAN_TIMEOUT
            )

            if not device:
                emit({"type": "error", "message": "No Puck.js found"})
                await asyncio.sleep(RETRY_DELAY)
                continue

            emit({"type": "status", "message": f"connecting {device.name}"})

            async with BleakClient(device) as client:
                buffer = ""

                def on_data(_, data):
                    nonlocal buffer
                    buffer += data.decode("utf-8", errors="ignore")

                    lines = buffer.split("\n")
                    buffer = lines.pop()

                    for line in lines:
                        line = line.strip()
                        if not line:
                            continue

                        try:
                            msg = json.loads(line)

                            if msg.get("type") == "button":
                                emit({
                                    "type": "button",
                                    "pressed": bool(msg.get("pressed"))
                                })
                            elif msg.get("pressed") is not None:
                                emit({
                                    "type": "button",
                                    "pressed": bool(msg.get("pressed"))
                                })
                            elif msg.get("state") == "down":
                                emit({
                                    "type": "button",
                                    "pressed": True
                                })
                            elif msg.get("state") == "up":
                                emit({
                                    "type": "button",
                                    "pressed": False
                                })
                            else:
                                emit(msg)

                        except Exception:
                            if line.lower() in ["down", "button down", "pressed"]:
                                emit({"type": "button", "pressed": True})
                            elif line.lower() in ["up", "button up", "released"]:
                                emit({"type": "button", "pressed": False})
                            else:
                                emit({"type": "raw", "message": line})

                await client.start_notify(UART_TX, on_data)

                emit({"type": "status", "message": "listening"})

                while client.is_connected:
                    await asyncio.sleep(CONNECTION_POLL_INTERVAL)

                emit({"type": "status", "message": "disconnected"})

        except Exception as e:
            emit({"type": "error", "message": str(e)})

        await asyncio.sleep(RETRY_DELAY)

asyncio.run(main())
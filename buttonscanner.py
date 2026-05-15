import asyncio, json
from bleak import BleakScanner, BleakClient

UART_TX = "6e400003-b5a3-f393-e0a9-e50e24dcca9e"

def emit(obj):
    print(json.dumps(obj), flush=True)

async def main():
    while True:
        try:
            emit({"type": "status", "message": "scanning"})

            device = await BleakScanner.find_device_by_filter(
                lambda d, ad: d.name and d.name.startswith("Puck.js"),
                timeout=10
            )

            if not device:
                emit({"type": "error", "message": "No Puck.js found"})
                await asyncio.sleep(3)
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
                    await asyncio.sleep(1)

                emit({"type": "status", "message": "disconnected"})

        except Exception as e:
            emit({"type": "error", "message": str(e)})

        await asyncio.sleep(3)

asyncio.run(main())
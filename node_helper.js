const NodeHelper = require("node_helper");
const { spawn } = require("child_process");
const path = require("path");

module.exports = NodeHelper.create({
  start() {
    this.py = null;
    this.buffer = "";
    this.config = null;
  },

  socketNotificationReceived(notification, payload) {
    if (notification === "START_PUCK_LISTENER") {
      this.config = payload;
      this.startPython();
    }
  },

  startPython() {
    if (this.py) return;

    const venvPython =
      process.platform === "win32"
        ? path.join(__dirname, "puckenv", "Scripts", "python.exe")
        : path.join(__dirname, "puckenv", "bin", "python");

    this.py = spawn(
      venvPython,
      [path.join(__dirname, "buttonscanner.py"), 
        "--retryDelay", this.config.retryDelay,
        "--scanTimeout", this.config.scanTimeout,
        "--pollInterval", this.config.pollInterval,
      ],
      {
        stdio: ["ignore", "pipe", "pipe"]
      }
    );

    this.py.stdout.on("data", (data) => {
      this.buffer += data.toString();

      const lines = this.buffer.split("\n");
      this.buffer = lines.pop();

      for (const line of lines) {
        if (!line.trim()) continue;

        try {
          const msg = JSON.parse(line);

          if (msg.type === "button") {
            console.log(
              msg.pressed ? "BUTTON DOWN" : "BUTTON UP"
            );

            if (msg.pressed) {
              this.sendSocketNotification(
                "PUCK_BUTTON_DOWN",
                msg
              );
            }
          } else if (msg.type === "status") {
            console.log("PUCK STATUS:", msg.message);

            this.sendSocketNotification(
              "PUCK_STATUS",
              msg
            );
          }
        } catch (err) {
          console.error("JSON parse error:", err);
        }
      }
    });

    this.py.stderr.on("data", (data) => {
      console.error(data.toString());
    });

    this.py.on("exit", (code) => {
      console.log("Python BLE process exited:", code);

      this.py = null;

      setTimeout(() => {
        this.startPython();
      }, 3000);
    });
  }
});
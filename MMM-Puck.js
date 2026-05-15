Module.register("MMM-Puck", {
  start() {
    this.sendSocketNotification("START_PUCK_LISTENER");
  },

  socketNotificationReceived(notification, payload) {
    if (notification === "PUCK_BUTTON_DOWN") {
      console.log("Puck button pressed");

      this.sendNotification("PAGE_INCREMENT", payload);
    }

    if (notification === "PUCK_STATUS") {
      console.log("Puck status:", payload.message);
    }
  }
});
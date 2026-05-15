Module.register("MMM-Puck", {
  //@todo push more configuration options through to the python code
  defaults: {
    reconnectDelay: 5000,
    buttonMsg: "",
  },

  start() {
    this.sendSocketNotification("START_PUCK_LISTENER", this.config);
  },

  socketNotificationReceived(notification, payload) {
    var self = this;

    if (notification === "PUCK_BUTTON_DOWN") {
      console.log("Puck button pressed");

      self.sendNotification(self.config.buttonMsg, payload);
      //self.sendNotification("PAGE_INCREMENT", payload);
      console.log(self.config.buttonMsg);
    }

    if (notification === "PUCK_STATUS") {
      console.log("Puck status:", payload.message);
    }
  }
});
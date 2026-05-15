Module.register("MMM-Puck", {
  
  // Right now these are in seconds //@todo - convert to ms?
  defaults: {
    retryDelay: 3,
    scanTimeout: 10,
    pollInterval: 1,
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
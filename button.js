NRF.on("connect", function() {
  digitalPulse(LED2, 1, 100);
});

setWatch(function(e) {
  Bluetooth.println(JSON.stringify({
    type: "button",
    pressed: e.state,
    time: Date.now()
  }));
}, BTN, { repeat: true, edge: "both", debounce: 50 });
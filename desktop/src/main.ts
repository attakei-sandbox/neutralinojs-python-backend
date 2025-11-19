import Neutralino from "@neutralinojs/lib";
import "bulma/css/bulma.min.css";

declare global {
  interface Window {
    openDocs: () => void;
    openTutorial: () => void;
  }
}

function showInfo() {
  // biome-ignore lint/style/noNonNullAssertion: Clean up with demo implementation
  document.getElementById("info")!.innerHTML = `
        ${window.NL_APPID} is running on port ${window.NL_PORT} inside ${window.NL_OS}
        <br/><br/>
        <span>server: v${window.NL_VERSION} . client: v${window.NL_CVERSION}</span>
        `;
}

/*
    Function to open the official Neutralino documentation in the default web browser.
*/
function openDocs() {
  Neutralino.os.open("https://neutralino.js.org/docs");
}
window.openDocs = openDocs;

/*
    Function to open a tutorial video on Neutralino's official YouTube channel in the default web browser.
*/
function openTutorial() {
  Neutralino.os.open("https://www.youtube.com/c/CodeZri");
}
window.openTutorial = openTutorial;

/*
    Function to set up a system tray menu with options specific to the window mode.
    This function checks if the application is running in window mode, and if so,
    it defines the tray menu items and sets up the tray accordingly.
*/
function setTray() {
  // Tray menu is only available in window mode
  if (window.NL_MODE !== "window") {
    console.log("INFO: Tray menu is only available in the window mode.");
    return;
  }

  // Define tray menu items
  const tray = {
    icon: "/resources/icons/trayIcon.png",
    menuItems: [
      { id: "VERSION", text: "Get version" },
      { id: "SEP", text: "-" },
      { id: "QUIT", text: "Quit" },
    ],
  };

  // Set the tray menu
  Neutralino.os.setTray(tray);
}

/*
    Function to handle click events on the tray menu items.
    This function performs different actions based on the clicked item's ID,
    such as displaying version information or exiting the application.
*/
function onTrayMenuItemClicked(event: CustomEvent) {
  switch (event.detail.id) {
    case "VERSION":
      // Display version information
      Neutralino.os.showMessageBox(
        "Version information",
        `Neutralinojs server: v${window.NL_VERSION} | Neutralinojs client: v${window.NL_CVERSION}`,
      );
      break;
    case "QUIT":
      // Exit the application
      Neutralino.app.exit();
      break;
  }
}

/*
    Function to handle the window close event by gracefully exiting the Neutralino application.
*/
function onWindowClose() {
  Neutralino.app.exit();
}

// Initialize Neutralino
Neutralino.init();

// Register event listeners
Neutralino.events.on("trayMenuItemClicked", onTrayMenuItemClicked);
Neutralino.events.on("windowClose", onWindowClose);
Neutralino.events.on("showMessage", (e: CustomEvent) => {
  console.log("Received message:", e.detail);
  Neutralino.os.showMessageBox("Message from backend", e.detail);
});

// Conditional initialization: Set up system tray if not running on macOS
if (window.NL_OS !== "Darwin") {
  // TODO: Fix https://github.com/neutralinojs/neutralinojs/issues/615
  setTray();
}

// Display app information
showInfo();

// Demo to send message to extension
const extensionId = "dev.attakei.demo.neutralinojs.python.backend";
const eventName = "helloExtension";
const eventData = {
  testValue: 10,
};
console.log("Sending message to extension");
await Neutralino.extensions.dispatch(extensionId, eventName, eventData);
